from pydantic import BaseModel

from app.schemas.common import ApiModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(ApiModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str


class UserOut(ApiModel):
    id: int
    username: str
    role: str

