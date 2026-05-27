from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from api.views import (
    UserRegisterView, UserProfileView, CalculationHistoryViewSet,
    SavedFormulaViewSet, CalculateAPIView, AIParseAPIView, AnalyticsDashboardView
)

router = DefaultRouter()
router.register(r'history', CalculationHistoryViewSet, basename='history')
router.register(r'formulas', SavedFormulaViewSet, basename='formulas')

urlpatterns = [
    # Router endpoints (history, saved formulas)
    path('', include(router.urls)),
    
    # User authentication endpoints
    path('auth/register/', UserRegisterView.as_view(), name='register'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User Profile settings
    path('profile/', UserProfileView.as_view(), name='profile'),
    
    # Core Operations endpoints
    path('calculate/', CalculateAPIView.as_view(), name='calculate'),
    path('ai-parse/', AIParseAPIView.as_view(), name='ai-parse'),
    
    # Analytics telemetry
    path('analytics/', AnalyticsDashboardView.as_view(), name='analytics'),
]
