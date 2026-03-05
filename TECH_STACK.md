# TECH_STACK.md — Definitive Technology Stack
> **AI AGENT INSTRUCTION:** This file is the single approved list of technologies.
> If a library is not listed here, it is **not approved**. Do not import it. Do not suggest it. Ask the developer first.

---

## 🐍 Backend (Python / Django)

| Technology | Version | Purpose | Import As |
|---|---|---|---|
| Python | 3.11+ | Runtime language | — |
| Django | 5.x | Web framework, ORM, auth, admin | `import django` |
| Django REST Framework | 3.15+ | REST API, serializers, viewsets | `from rest_framework import ...` |
| SymPy | 1.12+ | Symbolic math, equation parsing, auto-differentiation | `import sympy as sp` |
| NumPy | 1.26+ | Numerical arrays, fast math operations | `import numpy as np` |
| SciPy | 1.12+ | Optional: validation of root-finding results only | `from scipy import optimize` |
| python-decouple | 3.8+ | `.env` secrets management | `from decouple import config` |
| django-cors-headers | 4.3+ | Allow React frontend to call API across origins | MIDDLEWARE config only |
| dj-database-url | 2.1+ | Parse `DATABASE_URL` env var for PostgreSQL | `import dj_database_url` |
| gunicorn | 21.2+ | Production WSGI server | CLI only |
| Whitenoise | 6.7+ | Serve Django static files in production | MIDDLEWARE config only |
| psycopg2-binary | 2.9+ | PostgreSQL driver | settings.py only |
| pytest-django | 4.8+ | Django unit and integration testing | `import pytest` |

### ⛔ Explicitly Banned Backend Libraries
- `Flask`, `FastAPI`, `Tornado` — wrong framework
- `pandas` — use NumPy arrays instead for performance
- `math` (standard lib) for root-finding — use `numpy` or `sympy`
- Raw `eval()` anywhere outside `numerical/profit_models.py`

---

## ⚛️ Frontend (React / Vite / Tailwind)

| Technology | Version | Purpose | Import As |
|---|---|---|---|
| Node.js | 20+ LTS | JS runtime for tooling | — |
| React | 18.x | UI component library | `import React from 'react'` |
| Vite | 5.x | Build tool, dev server, HMR | `vite.config.js` only |
| Tailwind CSS | **3.x** | Utility-first CSS framework | className strings only |
| React Router DOM | 6.x | Client-side routing | `from 'react-router-dom'` |
| Axios | 1.6+ | HTTP client for API calls | `from '../api/client'` (via wrapper) |
| Plotly.js | 2.x | Interactive profit curve charts | `import Plotly from 'plotly.js-dist'` |
| React Query (TanStack) | 5.x | Server state, caching, async data | `from '@tanstack/react-query'` |
| Zustand | 4.x | Lightweight client-side global state | `from 'zustand'` |
| React Hook Form | 7.x | Form state & validation | `from 'react-hook-form'` |
| Zod | 3.x | Schema validation (pairs with React Hook Form) | `from 'zod'` |
| ESLint | 8.x | Code linting | config only |
| Prettier | 3.x | Code formatting | config only |

### ⛔ Explicitly Banned Frontend Libraries
- `Bootstrap`, `Material UI`, `Ant Design`, `Chakra UI` — Tailwind CSS 3 handles all styling
- `Redux`, `MobX`, `Context API for server state` — use React Query + Zustand pattern
- `Create React App (CRA)` — Vite is the build tool
- `Next.js` — this is a client-side SPA talking to a Django API; SSR not needed
- `Moment.js` — use native `Intl.DateTimeFormat` or `date-fns` if date formatting is needed
- `jQuery` — never

---

## 🗄️ Database

| Environment | Technology | Version | Notes |
|---|---|---|---|
| Development | SQLite | 3.x | Zero config, auto-created by Django |
| Production | PostgreSQL | 15+ | Hosted on Render or Supabase |

**ORM:** Django ORM exclusively. No raw SQL without written approval.

---

## 🌍 Deployment

| Service | Purpose | Config File |
|---|---|---|
| Render.com | Backend hosting (Web Service) | `render.yaml` |
| Render.com | Frontend hosting (Static Site) | `render.yaml` |
| GitHub | Version control, CI trigger | `.github/` |

---

## 🔧 Dev Tooling

| Tool | Purpose |
|---|---|
| `python -m venv` | Python virtual environment |
| `.env` (root + frontend/) | Environment variable files |
| `requirements.txt` | Python dependency lockfile |
| `package.json` | Node dependency lockfile |
| `vite.config.js` | Vite + dev proxy config (`/api` → Django) |
| `tailwind.config.js` | Tailwind content paths + theme extension |
| `postcss.config.js` | Required for Tailwind 3 to work with Vite |
