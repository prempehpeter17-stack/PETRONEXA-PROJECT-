from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
from app.models import User  # registers SQLAlchemy models with Base metadata

app = FastAPI(title=settings.APP_NAME, version="1.0.0",
              description="Petroleum engineering and intelligent design platform API.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                   allow_credentials=True, allow_methods=["GET","POST","PUT","PATCH","DELETE"],
                   allow_headers=["Authorization","Content-Type"])

@app.on_event("startup")
def initialise_development_schema():
    # Convenience for local development. Production deployments must use Alembic migrations.
    if settings.APP_ENV == "development":
        Base.metadata.create_all(bind=engine)

@app.get("/health", tags=["System"])
def health_check():
    return {"status":"healthy","application":settings.APP_NAME,"version":"1.0.0"}

app.include_router(api_router, prefix=settings.API_V1_PREFIX)
