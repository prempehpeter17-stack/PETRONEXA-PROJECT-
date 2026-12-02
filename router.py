from fastapi import APIRouter
from app.api.routes import auth, modules
api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(modules.router, prefix="/modules", tags=["Engineering Modules"])
