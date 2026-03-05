"""
forecaster/serializers.py
DRF serializers for all models.
"""
from rest_framework import serializers
from .models import ProfitModel, Scenario, IterationResult

class IterationResultSerializer(serializers.ModelSerializer):
    """Serializes the exact dictionary contract from the numerical engine."""
    class Meta:
        model = IterationResult
        fields = ['step', 'x', 'fx', 'error']
        read_only_fields = ['step', 'x', 'fx', 'error']

class ScenarioSerializer(serializers.ModelSerializer):
    """Serializes a root-finding run, embedding its iteration log."""
    # Nesting the iteration results to output identical JSON format to what the React frontend expects
    iterations = IterationResultSerializer(many=True, read_only=True)

    class Meta:
        model = Scenario
        fields = [
            'id', 'method', 'tolerance', 'max_iter', 
            'root', 'converged', 'created_at', 'iterations'
        ]
        read_only_fields = ['id', 'root', 'converged', 'created_at']

class ProfitModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfitModel
        fields = ['id', 'name', 'revenue_eq', 'cost_eq', 'created_at']
        read_only_fields = ['id', 'created_at']

class SolveRequestSerializer(serializers.Serializer):
    """
    Validates incoming JSON from the frontend calculator before invoking the Numerical Engine.
    Does not map to a database model directly.
    """
    revenue_eq = serializers.CharField(max_length=500, required=True)
    cost_eq = serializers.CharField(max_length=500, required=True)
    
    method = serializers.ChoiceField(choices=Scenario.METHOD_CHOICES, required=True)
    
    tolerance = serializers.FloatField(default=1e-6)
    max_iter = serializers.IntegerField(default=100)
    
    x0 = serializers.FloatField(required=True)
    x1 = serializers.FloatField(required=False, allow_null=True)

    def validate(self, data):
        """Object-level validation."""
        method = data.get('method')
        x0 = data.get('x0')
        x1 = data.get('x1')

        # Two-point methods (Bisection, Secant) require both bounds/guesses
        if method in ['bisection', 'secant']:
            if x1 is None:
                raise serializers.ValidationError({
                    "x1": f"method '{method}' requires an explicit x1 (or b) parameter."
                })
        
        # Specific rule for bisection: bounds must be ordered x0 < x1
        if method == 'bisection':
            if x0 >= x1:
                raise serializers.ValidationError({
                    "x0": "For bisection, interval must satisfy x0 < x1."
                })
                
        return data
