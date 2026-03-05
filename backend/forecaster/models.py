from django.db import models
from django.contrib.auth.models import User

class ProfitModel(models.Model):
    """Stores user-defined baseline financial formulas."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='profit_models')
    
    name = models.CharField(max_length=150)
    revenue_eq = models.CharField(max_length=500)
    cost_eq = models.CharField(max_length=500)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', '-created_at'])]

    def __str__(self) -> str:
        return f"ProfitModel({self.name}, user={self.user_id})"

class Scenario(models.Model):
    """Represents an individual root-finding run against a given ProfitModel."""
    METHOD_CHOICES = [
        ('bisection', 'Bisection'),
        ('newton', 'Newton-Raphson'),
        ('secant', 'Secant'),
        ('fixed_point', 'Fixed-Point Iteration'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scenarios')
    profit_model = models.ForeignKey(ProfitModel, on_delete=models.CASCADE, related_name='scenarios')
    
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    
    tolerance = models.FloatField(default=1e-6)
    max_iter = models.IntegerField(default=100)
    root = models.FloatField(null=True, blank=True)
    converged = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', '-created_at'])]

    def __str__(self) -> str:
        return f"Scenario({self.get_method_display()}, root={self.root}, user={self.user_id})"

class IterationResult(models.Model):
    """Represents a single iteration step of a root-finding algorithm."""
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='iterations')
    
    step = models.IntegerField()
    x = models.FloatField()
    fx = models.FloatField()
    error = models.FloatField()

    class Meta:
        ordering = ['scenario', 'step']
        indexes = [models.Index(fields=['scenario', 'step'])]

    def __str__(self) -> str:
        return f"Iteration({self.step}, x={self.x}, error={self.error})"
