# PetroNexa architecture
- `frontend/`: React + TypeScript + Vite user interface.
- `backend/app/api/`: API routes and authentication dependencies.
- `backend/app/core/`: settings, database and security.
- `backend/app/models/`: SQLAlchemy persistence models.
- `backend/app/services/engineering.py`: deterministic calculation functions.
- Supabase PostgreSQL: persistent database; credentials remain backend-only.

Calculation API contract: typed module key, numeric input object, deterministic result object including equations and assumptions. AI is not used to generate or modify numeric outputs.
