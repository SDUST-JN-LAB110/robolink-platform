from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import User

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload.get("sub"))
    except (PyJWTError, TypeError, ValueError) as exc:
        raise AppError("登录已失效，请重新登录", 40021, 401) from exc
    user = db.get(User, user_id)
    if not user:
        raise AppError("登录用户不存在", 40022, 401)
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "ADMIN":
        raise AppError("无权限访问管理员接口", 40023, 403)
    return user

