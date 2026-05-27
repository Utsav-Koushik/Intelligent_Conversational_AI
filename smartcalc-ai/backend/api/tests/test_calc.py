import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from api.models import CalculationHistory, SavedFormula
from api.ai_parser import local_rule_parser

@pytest.mark.django_db
class TestSmartCalcBackend:
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        self.client = APIClient()
        # Create test operator
        self.user = User.objects.create_user(username='testops', password='secure-password-123')
        
    def get_auth_client(self):
        """Helper to get authenticated APIClient."""
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'testops',
            'password': 'secure-password-123'
        })
        token = response.data['access']
        auth_client = APIClient()
        auth_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return auth_client

    def test_user_registration(self):
        url = reverse('register')
        data = {
            'username': 'newuser',
            'password': 'secure-password-456',
            'email': 'new@example.com'
        }
        response = self.client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['username'] == 'newuser'
        assert User.objects.filter(username='newuser').exists()

    def test_math_basic_evaluation(self):
        auth_client = self.get_auth_client()
        url = reverse('calculate')
        data = {
            'mode': 'basic',
            'expression': '5 * 25 + 50'
        }
        response = auth_client.post(url, data)
        assert response.status_code == status.HTTP_200_CODE if hasattr(status, 'HTTP_200_CODE') else status.HTTP_200_OK
        assert response.data['result'] == '175'

    def test_math_scientific_evaluation(self):
        auth_client = self.get_auth_client()
        url = reverse('calculate')
        data = {
            'mode': 'scientific',
            'expression': 'sqrt(144) + sin(0)'
        }
        response = auth_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert float(response.data['result']) == 12.0

    def test_bmi_evaluation(self):
        auth_client = self.get_auth_client()
        url = reverse('calculate')
        data = {
            'mode': 'bmi',
            'expression': 'BMI computation',
            'weight': 70,
            'height': 1.75
        }
        response = auth_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['result'] == '22.86'

    def test_local_parser_percentage(self):
        res = local_rule_parser("what is 15% of 200")
        assert res["success"] is True
        assert res["expression"] == "(15.0 / 100) * 200.0"
        assert float(res["result"]) == 30.0
        assert res["mode"] == "percentage"

    def test_local_parser_split(self):
        res = local_rule_parser("split 9000 among 3 people")
        assert res["success"] is True
        assert res["expression"] == "9000.0 / 3"
        assert res["result"] == "3000.00"
        assert res["mode"] == "financial"
