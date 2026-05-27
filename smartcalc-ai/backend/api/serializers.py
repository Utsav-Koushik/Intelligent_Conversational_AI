from rest_framework import serializers
from django.contrib.auth.models import User
from api.models import UserPreference, CalculationHistory, SavedFormula, UserActivity

class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = ('theme', 'language', 'angle_unit', 'decimal_places')

class UserSerializer(serializers.ModelSerializer):
    preference = UserPreferenceSerializer(read_only=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'preference')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user

class CalculationHistorySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = CalculationHistory
        fields = ('id', 'username', 'expression', 'result', 'mode', 'raw_input', 'sentiment', 'created_at')
        read_only_fields = ('id', 'username', 'created_at')

class SavedFormulaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedFormula
        fields = ('id', 'name', 'formula_expression', 'description', 'created_at')
        read_only_fields = ('id', 'created_at')

class UserActivitySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserActivity
        fields = ('id', 'username', 'activity_type', 'details', 'created_at')
        read_only_fields = ('id', 'username', 'created_at')
