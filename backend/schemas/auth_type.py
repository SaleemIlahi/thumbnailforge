from pydantic import BaseModel, EmailStr
from datetime import datetime


# Create Request
class AuthResponse(BaseModel):
    google_id: str
    email: EmailStr
    name: str
    jti: str
    picture: str


class LogoutResponse(BaseModel):
    token: str


class AuthRequest(BaseModel):
    token: str


class JWTRefreshTokenResponse(BaseModel):
    refresh_token: str
    hashed_token: str
    expires_at: datetime


class VerifyTokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    new_access_token_generated: bool = False
    new_refresh_token_generated: bool = False
