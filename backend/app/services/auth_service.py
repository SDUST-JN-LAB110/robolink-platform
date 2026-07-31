from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import create_access_token, verify_password
from app.repositories import users as user_repo


def login(db: Session, username: str, password: str) -> dict:
    user = user_repo.get_by_username(db, username)
    if not user or not verify_password(password, user.password_hash):
        raise AppError("用户名或密码错误", 40020, 401)
    token = create_access_token(str(user.id), user.role)
    return {"access_token": token, "token_type": "bearer", "role": user.role, "username": user.username}

