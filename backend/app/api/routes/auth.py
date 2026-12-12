from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    LogoutRequest,
    TokenResponse
)

from app.schemas.user import UserResponse
from app.services import auth_service

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],

)

@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    return auth_service.login(db, data.email, data.password)

@router.post("/refresh", response_model=TokenResponse)
def refresh (
    data: RefreshRequest,
    db: Session =  Depends(get_db)
):
    return auth_service.refresh(db, data.refresh_token)

@router.post("/logout", status_code=204)
def logout (
    data: LogoutRequest,
    db: Session = Depends(get_db)
):
    auth_service.logout(db, data.refresh_token)
    return Response(status_code=204)

@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user
