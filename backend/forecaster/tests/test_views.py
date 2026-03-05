import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from forecaster.models import Scenario, ProfitModel, IterationResult

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user():
    return User.objects.create_user(username='testuser', password='password123')

@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client

@pytest.mark.django_db
class TestSolveView:
    
    def test_solve_view_success_newton(self, authenticated_client):
        """The Happy Path: Valid formula solving correctly via Newton-Raphson."""
        url = '/api/solve/'
        payload = {
            "revenue_eq": "100*x",
            "cost_eq": "10000", # Profit(x) = 100*x - 10000. Root = 100
            "method": "newton",
            "x0": 0.0,
            "tolerance": 1e-6,
            "max_iter": 100
        }
        
        response = authenticated_client.post(url, payload, format='json')
        
        # 1. Assert HTTP Status
        assert response.status_code == status.HTTP_201_CREATED
        
        # 2. Assert Data Shape & Math Correctness
        data = response.json()
        assert 'root' in data
        assert abs(data['root'] - 100.0) < 1e-6
        assert data['converged'] is True
        
        assert 'iterations' in data
        assert len(data['iterations']) > 0
        assert 'step' in data['iterations'][0]
        assert 'fx' in data['iterations'][0]
        assert 'error' in data['iterations'][0]
        
        # 3. Assert Database Persistence
        assert Scenario.objects.count() == 1
        scenario = Scenario.objects.first()
        assert scenario.method == 'newton'
        assert scenario.root == data['root']
        
        assert IterationResult.objects.filter(scenario=scenario).count() == len(data['iterations'])
        assert ProfitModel.objects.count() == 1

    def test_solve_view_invalid_interval_bisection(self, authenticated_client):
        """Validation Error (400): Bisection with bounds that do not bracket a root."""
        url = '/api/solve/'
        payload = {
            "revenue_eq": "100*x",
            "cost_eq": "10000", # Profit(x) = 100*x - 10000. Root = 100
            "method": "bisection",
            "x0": 0.0,   # f(0) = -10000
            "x1": 50.0,  # f(50) = -5000 (No sign change)
        }
        
        response = authenticated_client.post(url, payload, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert data['code'] == 'INVALID_INTERVAL'
        assert "opposite signs" in data['error']
        
        # Ensure database is unpolluted
        assert Scenario.objects.count() == 0

    def test_solve_view_zero_derivative_newton(self, authenticated_client):
        """Math Error (422): Newton-Raphson hits a flat slope making derivative 0."""
        url = '/api/solve/'
        payload = {
            "revenue_eq": "x**2",
            "cost_eq": "-10", # Profit(x) = x^2 + 10. No real roots. Derivative=2x
            "method": "newton",
            "x0": 0.0, # at x=0, f'(x) = 0 forcing direct ZeroDerivativeError
        }
        
        response = authenticated_client.post(url, payload, format='json')
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert data['code'] == 'ZERO_DERIVATIVE'
        
        # Ensure database is unpolluted
        assert Scenario.objects.count() == 0

    def test_solve_view_unauthenticated(self, api_client):
        """Security: Endpoint rejects unauthenticated clients."""
        url = '/api/solve/'
        payload = {
            "revenue_eq": "100*x",
            "cost_eq": "10000",
            "method": "newton",
            "x0": 0.0,
        }
        
        response = api_client.post(url, payload, format='json')
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
