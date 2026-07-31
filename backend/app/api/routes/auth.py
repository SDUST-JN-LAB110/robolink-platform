from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.exceptions import success
from app.db.session import get_db
from app.models import User
from app.schemas.auth import LoginRequest
from app.services.auth_service import login

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
def login_api(payload: LoginRequest, db: Session = Depends(get_db)):
    return success(login(db, payload.username, payload.password))


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return success({"id": user.id, "username": user.username, "role": user.role})

