# PetroNexa 2.0

A React + TypeScript + Vite frontend and FastAPI backend for petroleum engineering calculations. PostgreSQL is the persistence layer; Supabase PostgreSQL is supported.

## What is implemented
- Repaired frontend/backend package structure and build entry points.
- Username/password registration and login, Argon2 password hashing and signed expiring bearer tokens.
- Student/professional account types and organisation field.
- Six deterministic calculation workspaces: drilling, reservoir, production, cementing, petrophysics and engineering utilities.
- Per-user calculation history.
- PDF, Excel and PowerPoint export for saved calculations.
- Health endpoint, CORS configuration and Docker deployment configuration.

## Local development
### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
# Set DATABASE_URL and SECRET_KEY in .env
uvicorn app.main:app --reload --port 8000
```
### Frontend
```bash
cd frontend
npm install
# Create .env.local with VITE_API_URL=http://localhost:8000
npm run dev
```

## Supabase database setup
1. Create a Supabase project.
2. Open **Connect** and copy the **Session pooler** connection string for a persistent backend on an IPv4-only host such as Render. Use the exact host, port and username shown by Supabase; do not construct the pooler hostname yourself.
3. Replace the password placeholder, URL-encode reserved characters in the password, and ensure `sslmode=require` is present.
4. Set the complete value as `DATABASE_URL` in the backend hosting service. Never put this password in frontend variables or commit it to Git.
5. The API creates the initial tables at startup. For future schema changes, introduce and run Alembic migrations before deploying.

Supabase is the managed database here; it does not host the React frontend or this FastAPI service. Deploy the frontend as a static site (for example Vercel or Render) and the backend as a web service (for example Render). Set `VITE_API_URL` to the deployed API URL and `CORS_ORIGINS` to the exact deployed frontend origin.

## Render deployment
- Backend: create a Docker web service from the repository root, Dockerfile path `backend/Dockerfile`, Docker context `.`, health check `/health`.
- Backend environment: `APP_ENV=production`, `SECRET_KEY` (a unique long random value), `DATABASE_URL` (Supabase Session pooler URI), `CORS_ORIGINS` (frontend URL).
- Frontend: create a static site with root directory `frontend`, build command `npm install && npm run build`, publish directory `dist`; set `VITE_API_URL` to the backend URL.

## Calculation scope and engineering limitations
These are transparent educational/preliminary calculators, not a complete commercial engineering suite. The radial reservoir model is a simplified steady-state oil-flow equation; cementing assumes a concentric annulus; density porosity is a simple clean-formation estimate; Archie is optional and un-clipped. No calculator accounts for every field condition, uncertainty, complex fluid behaviour, trajectory, temperature, compressibility or company-specific design standard. Validate all equations, units, inputs and outputs with authoritative references and qualified engineers before operational use.

## Security and production notes
- Use HTTPS, a strong generated `SECRET_KEY`, restrictive CORS and managed database credentials.
- This initial version uses custom API authentication. It does not yet include email verification, password reset, MFA enforcement, refresh-token rotation, rate limiting, account lockout or full audit logging.
- Database table creation on startup is suitable only for this first MVP schema. Use Alembic migrations for subsequent changes.
- Free hosting/database tiers can sleep, pause, have limited storage/egress and do not provide production-grade backup guarantees. Review current provider limits before relying on the app for real users.
