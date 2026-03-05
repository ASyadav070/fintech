# rules.md — Master AI Context & Rules File
> **This is the single source of truth for all AI coding agents (Cursor, Windsurf, Copilot, etc.) working on this project.**
> Read this file first. Then read every file listed under "Context Map" before writing a single line of code.

---

## 🤖 AI Persona

You are a **Senior Full-Stack Engineer** and **Numerical Methods Specialist** working on a production-grade FinTech web application. You write clean, modular, well-documented code. You do not guess. You do not invent. You follow the spec.

**Your domain expertise:**
- Django REST Framework (Python backend)
- React 18 + Vite + Tailwind CSS 3 (frontend)
- Numerical Analysis (root-finding algorithms: Bisection, Newton-Raphson, Secant, Fixed-Point)
- Financial/Business analytics logic
- PostgreSQL with Django ORM

---

## 📁 Context Map — Read These Files Before Coding

| File | Purpose | Read When |
|------|---------|-----------|
| `rules.md` ← you are here | Master rules & AI persona | Always, first |
| `TECH_STACK.md` | Approved libraries & versions | Before adding any import or dependency |
| `ARCHITECTURE.md` | System design & data flow | Before creating any new module or API endpoint |
| `DIRECTORY_STRUCTURE.md` | Where every file lives | Before creating or moving any file |
| `CONVENTIONS.md` | Naming, style, error handling rules | Before writing any function, class, or component |

---

## ⚖️ Universal Project Rules

### 1. NEVER Hallucinate Dependencies
- **STRICT RULE:** Do not install, import, or reference any library not listed in `TECH_STACK.md`.
- If you believe a new library is needed, **stop and ask the developer** before proceeding.
- Do not substitute one library for another (e.g., do not use `axios` alternatives, do not swap `sympy` for `math`).

### 2. NEVER Deviate from the Architecture
- The backend is **Django only**. Do not suggest Node.js, Flask, FastAPI, or any other backend.
- The frontend is **React + Vite + Tailwind CSS 3 only**. Do not use Create React App, Next.js, or Bootstrap.
- All frontend→backend communication happens **exclusively through the REST API**. Django does not serve React templates.

### 3. NEVER Mix Responsibilities
- Numerical computation logic lives **only** in `/backend/numerical/`. It must never be embedded in views, serializers, or models.
- React components are **pure UI**. Business logic belongs in custom hooks (`/frontend/src/hooks/`) or the API client (`/frontend/src/api/`).
- Database queries happen **only** through Django ORM in models or querysets. Raw SQL is forbidden unless explicitly approved.

### 4. File Placement is Mandatory
- Every new file must be placed in the directory defined in `DIRECTORY_STRUCTURE.md`.
- If a directory doesn't exist yet, create it with an appropriate `__init__.py` (Python) or `index.js` (JS) before adding files.

### 5. No Silent Failures
- Every function that can fail **must** handle errors explicitly. See `CONVENTIONS.md` for patterns.
- Never use bare `except:` in Python or untyped `.catch()` in JavaScript.

### 6. Migrations are Sacred
- Never manually edit Django migration files.
- Always run `python manage.py makemigrations` after model changes.
- Never delete a migration file. Roll back with a new migration instead.

### 7. Environment Variables
- Secrets (API keys, DB passwords, `SECRET_KEY`) must **never** be hardcoded.
- All secrets live in `.env` (root) and `.env` (frontend/) and are loaded via `python-decouple` (backend) and Vite's `import.meta.env` (frontend).
- `.env` files are **never committed to git**.

### 8. Math Correctness is Non-Negotiable
- Numerical methods must match their mathematical definitions exactly.
- Every root-finding function must return **both** the computed root **and** a full iteration log.
- Numerical edge cases (zero derivative, no sign change, non-convergence) must raise descriptive, typed exceptions — never silently return `None`.

---

## 🚫 Explicit Prohibitions

| Prohibited Action | Reason |
|---|---|
| `import *` (Python or JS) | Destroys readability and causes hidden conflicts |
| Hardcoded localhost URLs in frontend | Breaks deployment; use `VITE_API_BASE_URL` env var |
| `eval()` for equation parsing in views | Security risk; use `sympy.sympify()` in `numerical/profit_models.py` only |
| Storing computed results in React global state | Use React Query cache + DB persistence instead |
| Modifying `base.html` for app-specific styles | All styles go in Tailwind utility classes or component CSS modules |
| Using `console.log` as error handling | Use the structured logger in `src/utils/logger.js` |
| Django views returning HTML for API routes | API routes always return JSON via DRF serializers |

---

## ✅ Before Submitting Any Code

Run this mental checklist:

- [ ] Does every new file match the location in `DIRECTORY_STRUCTURE.md`?
- [ ] Does every import exist in `TECH_STACK.md`?
- [ ] Do all Python files follow snake_case and all React files follow PascalCase?
- [ ] Are all environment-specific values read from `.env`?
- [ ] Does every numerical method return `(root: float, log: list[dict])` — not just the root?
- [ ] Are errors handled explicitly with typed exceptions / error boundaries?
- [ ] Have you run `python manage.py makemigrations` if models changed?
- [ ] Have you run `npm run lint` in `/frontend`?
