# ARCHITECTURE.md — System Design & Architecture
> **AI AGENT INSTRUCTION:** This file defines how all system layers interact.
> Never collapse these layers. Never add a new communication path not described here.

---

## 🏛️ Architectural Pattern

**Decoupled SPA + REST API**

The system is split into two completely independent deployments:

1. **Frontend** — React SPA served as static files. Has zero knowledge of Django internals.
2. **Backend** — Django REST API. Has zero knowledge of React. Serves only JSON.

They communicate exclusively over HTTP via REST API calls. Django never renders React templates. React never imports Django code.

---

## 🗺️ High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    BROWSER (React SPA)                           │
│                                                                   │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────────────────┐  │
│  │  Pages   │  │  Components  │  │  State Management         │  │
│  │ Dashboard│  │ ProfitChart  │  │  React Query (server)     │  │
│  │Calculator│  │MethodSelector│  │  Zustand (client UI)      │  │
│  │ Results  │  │IterationTable│  │                           │  │
│  └────┬─────┘  └──────────────┘  └──────────────────────────┘  │
│       │  Axios via /frontend/src/api/client.js                   │
└───────┼─────────────────────────────────────────────────────────┘
        │ HTTPS / REST (JSON only)
        │ Dev: Vite proxy  →  http://127.0.0.1:8000
        │ Prod: direct URL →  https://api.yourapp.com
        │
┌───────▼─────────────────────────────────────────────────────────┐
│                    DJANGO BACKEND                                 │
│                                                                   │
│  ┌──────────────────┐    ┌───────────────────────────────────┐  │
│  │   URL Router     │    │    DRF API Layer                  │  │
│  │  config/urls.py  │───▶│  forecaster/views.py              │  │
│  │  forecaster/     │    │  forecaster/serializers.py        │  │
│  │  api_urls.py     │    └────────────────┬──────────────────┘  │
│  └──────────────────┘                     │                      │
│                                            │ calls                │
│  ┌─────────────────────────────────────────▼──────────────────┐ │
│  │                  Numerical Engine                            │ │
│  │                /backend/numerical/                           │ │
│  │                                                              │ │
│  │  bisection.py  │  newton_raphson.py  │  secant.py           │ │
│  │  fixed_point.py │  profit_models.py  │  utils.py            │ │
│  │                                                              │ │
│  │  All functions return: (root: float, log: list[dict])        │ │
│  └───────────────────────────────┬──────────────────────────── ┘ │
│                                  │                                │
│  ┌───────────────────────────────▼──────────────────────────┐   │
│  │              Django ORM / Models                           │   │
│  │   ProfitModel | Scenario | IterationResult | User          │   │
│  └───────────────────────────────┬───────────────────────────┘   │
└──────────────────────────────────┼────────────────────────────────┘
                                   │ Django ORM queries
                          ┌────────▼──────────┐
                          │   PostgreSQL DB    │
                          │  (SQLite in dev)   │
                          └────────────────────┘
```

---

## 🔄 Request Lifecycle — "Solve a Profit Model"

Step-by-step trace of the most critical user action:

```
1. User fills form in <Calculator /> React page
   └─ Equation: "100*x - 5000", Method: "newton", x0: 0, tolerance: 1e-6

2. React Hook Form validates input with Zod schema

3. Axios POST → /api/solve/  (JSON body)
   └─ { equation, method, a, b, tolerance, max_iter }

4. Django URL router → forecaster/api_urls.py → SolveView.post()

5. SolveView calls:
   a. build_profit_function(equation) → returns (f, df) using SymPy
   b. newton_raphson(f, df, x0=a, tol=tolerance) → returns (root, iteration_log)

6. SolveView creates DB records:
   a. Scenario.objects.create(method, root, converged, iterations, ...)
   b. IterationResult.objects.bulk_create([...log entries...])

7. SolveView returns JSON:
   { scenario_id, root, converged, iterations, log: [{step, x, fx, error}, ...] }

8. React Query caches the response

9. React Router navigates to <Results /> page with scenario_id

10. <Results /> fetches scenario from /api/scenarios/{id}/
    └─ Renders <ProfitChart /> (Plotly) + <IterationTable /> (table)
```

---

## 📦 Module Responsibilities

### Backend Modules

| Module | Location | Responsibility | May Import |
|---|---|---|---|
| URL Router | `config/urls.py` | Route HTTP requests | Django only |
| API Views | `forecaster/views.py` | Validate input, orchestrate, return JSON | Serializers, Numerical Engine |
| Serializers | `forecaster/serializers.py` | Validate & transform data | DRF, Models |
| Models | `forecaster/models.py` | DB schema, ORM queries | Django ORM only |
| Numerical Engine | `numerical/` | Pure math computation | NumPy, SymPy only |
| Admin | `forecaster/admin.py` | Django admin registration | Django, Models |

**Critical Rule:** The Numerical Engine (`numerical/`) must never import from `forecaster/`. It is a pure computation library with zero Django dependency.

### Frontend Modules

| Module | Location | Responsibility | May Import |
|---|---|---|---|
| Pages | `src/pages/` | Route-level components, compose layout | Components, Hooks, API |
| Components | `src/components/` | Reusable UI elements, no data fetching | Tailwind classes, other Components |
| Hooks | `src/hooks/` | React Query hooks, data fetching logic | API client, React Query |
| API Client | `src/api/` | Axios instance, all endpoint functions | Axios only |
| Store | `src/store/` | Zustand slices for client UI state | Zustand only |
| Utils | `src/utils/` | Pure helper functions | No React, no Axios |

---

## 🌐 API Design Principles

- All endpoints are prefixed with `/api/`
- All request/response bodies are `application/json`
- Authentication uses Django session auth (future: JWT via `djangorestframework-simplejwt`)
- HTTP status codes are used semantically:
  - `200` — Success with data
  - `201` — Resource created
  - `400` — Validation error (bad equation, wrong bounds)
  - `422` — Numerical failure (no convergence, zero derivative)
  - `401` — Not authenticated
  - `500` — Unexpected server error

### Core Endpoints

```
POST   /api/solve/                  → Run root-finding, save scenario
GET    /api/scenarios/              → List user's saved scenarios
GET    /api/scenarios/{id}/         → Get single scenario with iteration log
DELETE /api/scenarios/{id}/         → Delete a scenario
GET    /api/profit-models/          → List user's saved profit equations
POST   /api/profit-models/          → Save a new profit equation
```

---

## 🔐 Authentication Architecture

- Django's built-in `User` model is used (no custom user model unless specified)
- Session-based auth for browser clients
- All API endpoints require `IsAuthenticated` permission class
- CORS is configured via `django-cors-headers` to allow only the React app's origin
- Frontend stores no auth tokens in `localStorage` — relies on HttpOnly session cookies

---

## 📊 Data Model Relationships

```
User (Django built-in)
 ├── ProfitModel (many)    — user-defined equations
 │    └── Scenario (many)  — a solver run against that equation
 │         └── IterationResult (many) — one row per iteration step
```
