from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.schemas.auth import RegisterRequest, UserResponse, TokenResponse
router = APIRouter()
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where(or_(User.email == payload.email, User.username == payload.username)))
    if exists: raise HTTPException(status_code=409, detail="Email or username already registered")
    user = User(full_name=payload.full_name, email=payload.email, username=payload.username,
                password_hash=hash_password(payload.password), account_type=payload.account_type,
                organisation=payload.organisation)
    db.add(user); db.commit(); db.refresh(user)
    return user
@router.post("/login", response_model=TokenResponse)
def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == username))
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return TokenResponse(access_token=create_access_token(str(user.id)))
