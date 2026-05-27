from rest_framework import generics, status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import action
from django.contrib.auth.models import User
from django.db.models import Count
from django.core.cache import cache
from rest_framework_simplejwt.views import TokenObtainPairView

from api.models import UserPreference, CalculationHistory, SavedFormula, UserActivity
from api.serializers import (
    UserSerializer, UserPreferenceSerializer, CalculationHistorySerializer,
    SavedFormulaSerializer, UserActivitySerializer
)
from api.tasks import log_calculation_task, log_activity_task
from api.ai_parser import ai_parse_calculation

import math
import logging

logger = logging.getLogger(__name__)

class UserRegisterView(generics.CreateAPIView):
    """API view to register new platform users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Async log user activity
        log_activity_task.delay(user.id, "register", "Account successfully created.")
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class UserProfileView(APIView):
    """Retrieve and configure logged-in operator preferences."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        pref, created = UserPreference.objects.get_or_create(user=request.user)
        serializer = UserPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Invalidate cached user profile if exists
        cache.delete(f"user_pref_{request.user.id}")
        
        return Response(serializer.data)

class CalculationHistoryViewSet(viewsets.ModelViewSet):
    """Viewset to list and manage calculation histories."""
    serializer_class = CalculationHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CalculationHistory.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # We perform logging synchronously here or offload it
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['delete'], url_path='clear')
    def clear_all(self, request):
        """Wipe all calculation history logs for the user."""
        self.get_queryset().delete()
        cache.delete(f"user_analytics_{request.user.id}")
        return Response({"message": "All history deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

class SavedFormulaViewSet(viewsets.ModelViewSet):
    """Viewset for managing user-saved custom formulas."""
    serializer_class = SavedFormulaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedFormula.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        log_activity_task.delay(self.request.user.id, "save_formula", f"Saved custom formula: {serializer.validated_data.get('name')}")

class CalculateAPIView(APIView):
    """Core calculation engine. Supports basic, scientific, loan, emi, and conversions."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        mode = request.data.get('mode', 'basic')
        expression = request.data.get('expression', '').strip()
        sentiment = request.data.get('sentiment', 'neutral')

        if not expression:
            return Response({"error": "Expression is required."}, status=status.HTTP_400_BAD_REQUEST)

        result = "Error"
        explanation = ""

        try:
            # 1. basic and scientific modes
            if mode in ('basic', 'scientific'):
                # Safe evaluation helper
                # Disallow double underscores for system exploits
                if '__' in expression:
                    raise ValueError("Blocked system command exploit.")
                
                # Math library symbols
                safe_dict = {
                    'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                    'pi': math.pi, 'e': math.e, 'sqrt': math.sqrt,
                    'log': math.log, 'log10': math.log10, 'exp': math.exp,
                    'pow': math.pow, 'abs': abs
                }
                
                # Simple evaluation
                result = str(eval(expression, {"__builtins__": None}, safe_dict))
                explanation = f"Evaluated mathematical expression: {expression}"

            # 2. Loan EMI Mode
            elif mode == 'loan':
                principal = float(request.data.get('principal', 0))
                rate = float(request.data.get('rate', 0))
                months = int(request.data.get('months', 0))
                
                if principal <= 0 or rate <= 0 or months <= 0:
                    return Response({"error": "Invalid principal, rate or months value."}, status=status.HTTP_400_BAD_REQUEST)
                
                # Monthly rate
                r = (rate / 12.0) / 100.0
                emi = (principal * r * ((1 + r) ** months)) / (((1 + r) ** months) - 1)
                result = f"{emi:.2f}"
                explanation = f"Loan Monthly EMI for principal {principal} at {rate}% for {months} months."

            # 3. BMI Mode
            elif mode == 'bmi':
                weight = float(request.data.get('weight', 0)) # in kg
                height = float(request.data.get('height', 0)) # in meters
                
                if weight <= 0 or height <= 0:
                    return Response({"error": "Weight and height must be positive numbers."}, status=status.HTTP_400_BAD_REQUEST)
                
                bmi_val = weight / (height ** 2)
                result = f"{bmi_val:.2f}"
                
                if bmi_val < 18.5:
                    status_str = "Underweight"
                elif bmi_val < 24.9:
                    status_str = "Normal weight"
                elif bmi_val < 29.9:
                    status_str = "Overweight"
                else:
                    status_str = "Obese"
                explanation = f"BMI result: {result} ({status_str})"

            # 4. Conversion Mode
            elif mode == 'converter':
                value = float(request.data.get('value', 0))
                from_unit = request.data.get('from_unit', '').lower().strip()
                to_unit = request.data.get('to_unit', '').lower().strip()
                
                # Temperature conversion
                if from_unit == 'f' and to_unit == 'c':
                    result = f"{(value - 32) * 5/9:.2f}"
                elif from_unit == 'c' and to_unit == 'f':
                    result = f"{(value * 9/5) + 32:.2f}"
                # Length conversion
                elif from_unit == 'km' and to_unit == 'miles':
                    result = f"{value * 0.621371:.4f}"
                elif from_unit == 'miles' and to_unit == 'km':
                    result = f"{value / 0.621371:.4f}"
                # Weight conversion
                elif from_unit == 'kg' and to_unit == 'lbs':
                    result = f"{value * 2.20462:.4f}"
                elif from_unit == 'lbs' and to_unit == 'kg':
                    result = f"{value / 2.20462:.4f}"
                else:
                    return Response({"error": f"Conversion from {from_unit} to {to_unit} not supported."}, status=status.HTTP_400_BAD_REQUEST)
                
                explanation = f"Converted {value} {from_unit} to {result} {to_unit}."
            else:
                return Response({"error": f"Unknown calculation mode: {mode}"}, status=status.HTTP_400_BAD_REQUEST)

            # Log calculation asynchronously using Celery
            log_calculation_task.delay(user.id, expression, result, mode, sentiment=sentiment)

            # Invalidate cached analytics for the user
            cache.delete(f"user_analytics_{user.id}")

            return Response({
                "expression": expression,
                "result": result,
                "mode": mode,
                "explanation": explanation
            })

        except Exception as e:
            logger.error(f"Calculation Error: {e}")
            return Response({"error": f"Calculation failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

class AIParseAPIView(APIView):
    """AI natural text parser API endpoint."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get('query', '').strip()
        sentiment = request.data.get('sentiment', 'neutral')
        
        if not query:
            return Response({"error": "Query string is required."}, status=status.HTTP_400_BAD_REQUEST)

        result_dict = ai_parse_calculation(query)
        if result_dict.get("success"):
            # Log calculation asynchronously using Celery
            log_calculation_task.delay(
                request.user.id, 
                result_dict["expression"], 
                result_dict["result"], 
                result_dict["mode"],
                raw_input=query,
                sentiment=sentiment
            )
            # Invalidate cached analytics
            cache.delete(f"user_analytics_{request.user.id}")
            return Response(result_dict)
        else:
            return Response({"error": result_dict.get("error")}, status=status.HTTP_400_BAD_REQUEST)

class AnalyticsDashboardView(APIView):
    """Analytics dashboard aggregator. Implements Redis caching for performance."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        cache_key = f"user_analytics_{user.id}"
        cached_data = cache.get(cache_key)

        if cached_data:
            logger.info(f"Returning cached analytics dashboard payload for {user.username}")
            return Response(cached_data)

        # Build Analytics payload
        history = CalculationHistory.objects.filter(user=user)
        total_calculations = history.count()
        
        # Most used modes aggregation
        modes_chart = list(
            history.values('mode')
            .annotate(count=Count('mode'))
            .order_by('-count')
        )
        
        # Recent operations logs
        recent_logs = CalculationHistorySerializer(history[:10], many=True).data

        # Sentiment statistics
        sentiment_chart = list(
            history.values('sentiment')
            .annotate(count=Count('sentiment'))
        )

        analytics_payload = {
            "total_calculations": total_calculations,
            "modes_distribution": modes_chart,
            "sentiment_distribution": sentiment_chart,
            "recent_activity": recent_logs,
        }

        # Cache payload for 5 minutes (300 seconds)
        cache.set(cache_key, analytics_payload, timeout=300)
        logger.info(f"Generated and cached analytics dashboard payload for {user.username}")

        return Response(analytics_payload)
