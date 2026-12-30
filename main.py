from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.core.config import settings
from app.core.database import Base, engine
from app.models import User, Calculation
from app.api.routes import router

app = FastAPI(title=settings.app_name, version="2.0.0", description="Petroleum engineering calculation workspace")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True,
                   allow_methods=["GET","POST","OPTIONS"], allow_headers=["Authorization","Content-Type"])

@app.on_event("startup")
def create_initial_tables():
    # Creates the initial MVP tables. Use Alembic migrations for subsequent schema changes.
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    try:
        with engine.connect() as connection: connection.execute(text("SELECT 1"))
        return {"status":"healthy","database":"connected","application":settings.app_name,"version":"2.0.0"}
    except Exception:
        return {"status":"degraded","database":"unavailable","application":settings.app_name}

app.include_router(router, prefix=settings.api_v1_prefix)
