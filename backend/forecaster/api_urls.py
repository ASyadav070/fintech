"""
forecaster/api_urls.py
REST API routes prefixed with /api/
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SolveView, ScenarioViewSet, ProfitModelViewSet

router = DefaultRouter()
router.register(r'scenarios', ScenarioViewSet, basename='scenario')
router.register(r'profit-models', ProfitModelViewSet, basename='profitmodel')

urlpatterns = [
    path('solve/', SolveView.as_view(), name='api-solve'),
    path('', include(router.urls)),
]
