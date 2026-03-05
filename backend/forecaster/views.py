"""
forecaster/views.py
DRF views orchestrating the numerical engine and data persistence.
"""
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated

from django.db import transaction

from .models import ProfitModel, Scenario, IterationResult
from .serializers import (
    SolveRequestSerializer, 
    ScenarioSerializer, 
    ProfitModelSerializer
)

from numerical.profit_models import build_profit_function
from numerical.bisection import bisection
from numerical.newton_raphson import newton_raphson
from numerical.secant import secant
from numerical.fixed_point import fixed_point
from numerical.utils import (
    NumericalError, 
    EquationParseError,
    InvalidIntervalError,
    ZeroDerivativeError,
    ConvergenceError
)

class SolveView(APIView):
    """
    Main orchestrator endpoint to parse equations, run roots, and save results.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, format=None):
        # 1. Validate Input
        req_serializer = SolveRequestSerializer(data=request.data)
        if not req_serializer.is_valid():
            return Response(req_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = req_serializer.validated_data
        rev_eq = data['revenue_eq']
        cost_eq = data['cost_eq']
        method = data['method']
        x0 = data['x0']
        x1 = data.get('x1')
        tol = data['tolerance']
        max_iter = data['max_iter']

        # 2. Mathematical Compilation
        try:
            f, df = build_profit_function(rev_eq, cost_eq)
        except EquationParseError as e:
            return Response({"error": str(e), "code": "PARSE_ERROR"}, status=status.HTTP_400_BAD_REQUEST)

        # 3. Algorithm Execution
        try:
            if method == 'bisection':
                root, log = bisection(f, a=x0, b=x1, tol=tol, max_iter=max_iter)
            elif method == 'newton':
                root, log = newton_raphson(f, df, x0=x0, tol=tol, max_iter=max_iter)
            elif method == 'secant':
                root, log = secant(f, x0=x0, x1=x1, tol=tol, max_iter=max_iter)
            elif method == 'fixed_point':
                # Fixed point expects g(x), where g(x) = x - f(x) or similar.
                # In our domain, we want break even: Profit(x) = 0
                # A simple g(x) transformation for finding Profit(x)=0 is: g(x) = x + f(x)
                # However, this doesn't universally converge. For MVP, we pass f directly but conceptually it's risky.
                # Let's define inner g(x) = x + f(x) for Fixed Point iteration on Profit=0.
                def g(x_val: float) -> float:
                    return x_val + f(x_val)
                    
                root, log = fixed_point(g, x0=x0, tol=tol, max_iter=max_iter)
            else:
                return Response({"error": "Unknown method"}, status=status.HTTP_400_BAD_REQUEST)
            
            converged = True
            
        # 4. Graceful Numerical Error Handling
        except InvalidIntervalError as e:
            # 400 Bad Request — User picked a bad bounds [a,b]
            return Response({"error": str(e), "code": "INVALID_INTERVAL"}, status=status.HTTP_400_BAD_REQUEST)
        except ZeroDerivativeError as e:
            # 422 Unprocessable Entity — The math fundamentally broke because slope hit 0
            return Response({"error": str(e), "code": "ZERO_DERIVATIVE"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except ConvergenceError as e:
            # 422 Unprocessable Entity — Hit max iterations or diverge
            return Response({"error": str(e), "code": "CONVERGENCE_ERROR"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except NumericalError as e:
            return Response({"error": str(e), "code": "NUMERICAL_ERROR"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # 5. Data Persistence
        with transaction.atomic():
            # Get or create the profit model for this exact formula pair
            profit_model, _ = ProfitModel.objects.get_or_create(
                user=request.user,
                revenue_eq=rev_eq,
                cost_eq=cost_eq,
                defaults={'name': f"Model: {rev_eq} - ({cost_eq})"}
            )
            
            # Create Scenario
            scenario = Scenario.objects.create(
                user=request.user,
                profit_model=profit_model,
                method=method,
                tolerance=tol,
                max_iter=max_iter,
                root=root,
                converged=converged
            )
            
            # Massive bulk insert of IterationResults
            iteration_records = [
                IterationResult(
                    scenario=scenario,
                    step=entry['step'],
                    x=entry['x'],
                    fx=entry['fx'],
                    error=entry['error']
                ) for entry in log
            ]
            IterationResult.objects.bulk_create(iteration_records)

        # 6. Serialization Out
        res_serializer = ScenarioSerializer(scenario)
        return Response(res_serializer.data, status=status.HTTP_201_CREATED)


class ScenarioViewSet(viewsets.ModelViewSet):
    """
    Standard CRUD for a user's historical root-finding runs.
    """
    serializer_class = ScenarioSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Users can only see their own data
        return Scenario.objects.filter(user=self.request.user)

class ProfitModelViewSet(viewsets.ModelViewSet):
    """
    Standard CRUD for a user's defined base profit equations.
    """
    serializer_class = ProfitModelSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProfitModel.objects.filter(user=self.request.user)
