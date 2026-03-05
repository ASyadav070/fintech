# Financial Forecaster

A full-stack application for evaluating financial profit models using numerical methods (Bisection, Newton-Raphson, Secant, Fixed-Point Iteration).

## Tech Stack
- **Backend**: Python 3.11+, Django 5.x, DRF, SymPy, NumPy
- **Frontend**: React 18.x, Vite, Tailwind CSS 3.x, Zustand, React Query
- **Database**: SQLite (Dev) / PostgreSQL (Prod)

## Getting Started

### Backend Setup
1. Navigate to the `backend/` directory: `cd backend`
2. Create and activate a virtual environment: `python -m venv venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Apply migrations: `python manage.py migrate`
5. Run the dev server: `python manage.py runserver`

### Frontend Setup
1. Navigate to the `frontend/` directory: `cd frontend`
2. Install dependencies: `npm install`
3. Run the dev server: `npm run dev`
