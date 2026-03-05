# CONVENTIONS.md — Coding Style & Conventions Guide
> **AI AGENT INSTRUCTION:** Apply every rule in this file to 100% of code you write.
> These rules are enforced by ESLint (frontend) and flake8/pylint (backend).
> When in doubt, prefer explicitness over brevity.

---

## 🏷️ Naming Conventions

### Python (Backend)

| Construct | Convention | Example |
|---|---|---|
| Files & modules | `snake_case` | `newton_raphson.py`, `profit_models.py` |
| Classes | `PascalCase` | `class ProfitModel`, `class SolveView` |
| Functions & methods | `snake_case` | `def build_profit_function()` |
| Variables | `snake_case` | `iteration_log`, `root_value` |
| Constants | `SCREAMING_SNAKE_CASE` | `MAX_ITERATIONS = 100` |
| Django model fields | `snake_case` | `profit_model`, `created_at`, `max_iter` |
| URL names | `kebab-case` | `name='api-solve'`, `name='scenario-detail'` |
| Test functions | `test_` prefix | `def test_bisection_known_root()` |
| Private helpers | `_` prefix | `def _validate_interval(a, b)` |

### JavaScript / React (Frontend)

| Construct | Convention | Example |
|---|---|---|
| Files (components) | `PascalCase.jsx` | `ProfitChart.jsx`, `IterationTable.jsx` |
| Files (non-components) | `camelCase.js` | `client.js`, `formatters.js`, `uiStore.js` |
| React components | `PascalCase` | `function ProfitChart()` |
| Custom hooks | `use` prefix + `camelCase` | `useSolve`, `useScenarios` |
| Variables & functions | `camelCase` | `const iterationLog`, `function formatNumber()` |
| Constants | `SCREAMING_SNAKE_CASE` | `const MAX_ITERATIONS = 100` |
| Zustand store slices | `camelCase` | `uiStore`, `activeMethod` |
| CSS classes | Tailwind utilities only | `className="flex items-center gap-4"` |
| Event handlers | `handle` prefix | `handleSubmit`, `handleMethodChange` |
| Boolean variables | `is/has/can` prefix | `isLoading`, `hasError`, `canCompare` |

---

## 📐 Code Structure Patterns

### Python: Early Return Pattern
Always validate and return early. Never nest success logic inside an `if` block.

```python
# ✅ CORRECT — early return on failure
def bisection(f, a, b, tol=1e-6, max_iter=100):
    if f(a) * f(b) >= 0:
        raise ValueError("f(a) and f(b) must have opposite signs.")
    if a >= b:
        raise ValueError("Interval must satisfy a < b.")
    if tol <= 0:
        raise ValueError("Tolerance must be positive.")

    log = []
    for i in range(max_iter):
        c = (a + b) / 2
        # ... rest of logic
    return c, log

# ❌ WRONG — nested success logic
def bisection(f, a, b, tol=1e-6, max_iter=100):
    if f(a) * f(b) < 0:
        if a < b:
            # actual logic buried here
```

### React: Early Return Pattern
Return loading/error states early. Keep the happy path at the bottom.

```jsx
// ✅ CORRECT
function Results({ scenarioId }) {
  const { data, isLoading, isError } = useScenario(scenarioId);

  if (isLoading) return <Spinner />;
  if (isError) return <ErrorMessage message="Failed to load scenario." />;

  return (
    <div className="...">
      <RootDisplay root={data.root} />
      <ProfitChart data={data} />
    </div>
  );
}
```

---

## 🚨 Error Handling

### Python — Typed Custom Exceptions

Define custom exceptions in `numerical/utils.py`. Never use bare `Exception`.

```python
# numerical/utils.py
class NumericalError(Exception):
    """Base exception for all numerical computation failures."""
    pass

class ConvergenceError(NumericalError):
    """Raised when a root-finding method fails to converge."""
    pass

class InvalidIntervalError(NumericalError):
    """Raised when f(a)*f(b) >= 0 (no guaranteed root in interval)."""
    pass

class ZeroDerivativeError(NumericalError):
    """Raised when Newton-Raphson encounters f'(x) ≈ 0."""
    pass
```

```python
# ✅ CORRECT usage in views.py
try:
    root, log = bisection(f, a, b, tol)
except InvalidIntervalError as e:
    return Response({"error": str(e), "code": "INVALID_INTERVAL"}, status=400)
except ConvergenceError as e:
    return Response({"error": str(e), "code": "NO_CONVERGENCE"}, status=422)
except Exception as e:
    logger.error(f"Unexpected error in SolveView: {e}")
    return Response({"error": "Internal server error."}, status=500)

# ❌ WRONG
try:
    root, log = bisection(f, a, b, tol)
except:  # bare except — NEVER
    return Response({"error": "Something went wrong"}, status=500)
```

### JavaScript — Axios Interceptors + React Query

Never write `.catch()` directly in components. Errors are handled at the API layer and surfaced via React Query's `isError` state.

```js
// src/api/client.js — central error handling
import axios from 'axios';

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.error ?? 'An unexpected error occurred.';
    const code    = error.response?.data?.code  ?? 'UNKNOWN_ERROR';
    return Promise.reject({ message, code, status: error.response?.status });
  }
);

export default client;
```

```jsx
// ✅ CORRECT — component uses React Query state
const { mutate: solve, isLoading, isError, error } = useSolve();

if (isError) return <ErrorMessage message={error.message} />;
```

---

## 🗃️ State Management Rules

| Data Type | Tool | Rule |
|---|---|---|
| Server data (API responses) | React Query | `useQuery` / `useMutation` in `/hooks/`. Cache invalidated on mutation. |
| Client UI state (sidebar, tabs) | Zustand (`uiStore.js`) | Only non-persisted, transient UI state. |
| Form state | React Hook Form | All form inputs. Validated with Zod schema. |
| URL/navigation state | React Router params | `scenarioId`, active tab, pagination page. |
| Authentication state | `useAuth` hook (React Query) | Calls `/api/auth/me/`. No manual token storage. |

**Rule: Never store API response data in Zustand.** Zustand is for UI state (which modal is open, which tab is active). Server data lives in React Query's cache.

---

## 📝 File & Component Structure

### React Component Template

Every component follows this order:

```jsx
// 1. Imports (external libs first, then internal)
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useSolve } from '../hooks/useSolve';
import Button from '../components/ui/Button';

// 2. Constants (if any, SCREAMING_SNAKE_CASE)
const DEFAULT_TOLERANCE = 1e-6;

// 3. Component function (PascalCase, named — no arrow function default exports)
function Calculator() {
  // 4. Hooks (all hooks at the top)
  const navigate = useNavigate();
  const { mutate: solve, isLoading } = useSolve();

  // 5. Derived state / local variables

  // 6. Event handlers (handle prefix)
  function handleSubmit(formData) {
    solve(formData, {
      onSuccess: (data) => navigate(`/results/${data.scenario_id}`),
    });
  }

  // 7. Early returns (loading, error, empty states)
  if (isLoading) return <Spinner />;

  // 8. Main render
  return (
    <div className="...">
      {/* JSX */}
    </div>
  );
}

// 9. Default export at the bottom
export default Calculator;
```

### Python Module Template

```python
"""
Module: numerical/bisection.py
Purpose: Bisection root-finding method.
Author: [Your Name]
"""

# 1. Standard library imports
from typing import Callable

# 2. Third-party imports
import numpy as np

# 3. Internal imports
from .utils import InvalidIntervalError, ConvergenceError, IterationStep

# 4. Constants
DEFAULT_TOLERANCE = 1e-6
DEFAULT_MAX_ITER  = 100

# 5. Public function(s)
def bisection(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float = DEFAULT_TOLERANCE,
    max_iter: int = DEFAULT_MAX_ITER,
) -> tuple[float, list[dict]]:
    """
    Find a root of f in [a, b] using the Bisection method.

    Args:
        f:        Profit function f(x)
        a:        Left endpoint of interval
        b:        Right endpoint of interval
        tol:      Convergence tolerance (default 1e-6)
        max_iter: Maximum allowed iterations (default 100)

    Returns:
        Tuple of (root, iteration_log)
        root:          The approximate root x where f(x) ≈ 0
        iteration_log: List of dicts [{step, x, fx, error}, ...]

    Raises:
        InvalidIntervalError: If f(a) * f(b) >= 0
        ConvergenceError:     If max_iter reached without convergence
    """
    # Validation block first
    if f(a) * f(b) >= 0:
        raise InvalidIntervalError(
            f"f({a}) and f({b}) must have opposite signs. "
            f"Got f(a)={f(a):.4f}, f(b)={f(b):.4f}."
        )

    log: list[dict] = []
    c = a  # ensure c is always defined

    for i in range(max_iter):
        c   = (a + b) / 2
        fc  = f(c)
        err = abs(b - a) / 2

        log.append({"step": i + 1, "x": c, "fx": fc, "error": err})

        if err < tol or fc == 0.0:
            return c, log

        if f(a) * fc < 0:
            b = c
        else:
            a = c

    raise ConvergenceError(
        f"Bisection did not converge after {max_iter} iterations. "
        f"Last estimate: x={c:.8f}"
    )
```

---

## 🗄️ Django Model Conventions

```python
class Scenario(models.Model):
    # ✅ Field order: ForeignKeys → required fields → optional fields → timestamps
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scenarios')
    profit_model = models.ForeignKey(ProfitModel, on_delete=models.CASCADE)
    method       = models.CharField(max_length=20, choices=METHOD_CHOICES)
    tolerance    = models.FloatField(default=1e-6)
    max_iter     = models.IntegerField(default=100)
    root         = models.FloatField(null=True, blank=True)       # null until solved
    converged    = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)        # set on create, never update
    updated_at   = models.DateTimeField(auto_now=True)            # always auto-updated

    class Meta:
        ordering  = ['-created_at']                               # newest first
        indexes   = [models.Index(fields=['user', '-created_at'])]

    def __str__(self) -> str:
        return f"Scenario({self.method}, root={self.root}, user={self.user_id})"
```

---

## 🎨 Tailwind CSS 3 Conventions

```jsx
// ✅ CORRECT — utility classes, consistent ordering
// Order: layout → spacing → sizing → colors → typography → effects
<div className="flex flex-col gap-4 p-6 max-w-2xl bg-white rounded-xl shadow-md border border-slate-200">

// ✅ CORRECT — use cn() helper for conditional classes (install 'clsx' + 'tailwind-merge')
import { cn } from '../utils/cn';
<button className={cn(
  "px-4 py-2 rounded-lg font-medium transition-colors",
  isLoading ? "bg-slate-300 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-700 text-white"
)}>

// ❌ WRONG — inline styles
<div style={{ display: 'flex', padding: '24px' }}>

// ❌ WRONG — arbitrary Tailwind values for things covered by default scale
<div className="p-[23px] text-[13.5px]">  // avoid unless truly necessary
```

---

## 📊 Numerical Method Return Contract

**Every root-finding function in `/numerical/` MUST return this exact signature:**

```python
# Return type is always: tuple[float, list[dict]]
# The dict inside the list always has these 4 keys:
{
    "step":  int,    # 1-indexed iteration number
    "x":     float,  # current x estimate
    "fx":    float,  # f(x) at this estimate
    "error": float,  # absolute error / convergence metric
}
```

This contract is consumed by `IterationResult.objects.bulk_create()` in views and by the `<IterationTable />` component in React. Breaking this contract breaks the entire pipeline.

---

## 🔍 Docstrings & Comments

- **Every** public Python function needs a Google-style docstring (Args, Returns, Raises).
- **Every** React component needs a 1-line JSDoc comment above it describing its purpose.
- Comments explain **why**, not **what**. Code explains what.
- Remove all `TODO`, `FIXME`, and `console.log` statements before committing.

```python
# ✅ Explains WHY, not WHAT
# Newton-Raphson requires f'(x) ≠ 0. We use 1e-12 instead of 0
# to handle floating-point precision near zero.
if abs(dfx) < 1e-12:
    raise ZeroDerivativeError(...)

# ❌ Explains what — the code already says this
# Check if derivative is less than threshold
if abs(dfx) < 1e-12:
```
