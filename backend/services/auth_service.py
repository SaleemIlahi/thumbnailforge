from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from fastapi import HTTPException, status
from core.config import GOOGLE_CLIENT_ID
from schemas.auth_type import AuthResponse
from enum import Enum

# Reuse request adapter globally
request_adapter = google_requests.Request()


def verify_google_token(token: str) -> AuthResponse:

    try:
        # Verify token
        idinfo = id_token.verify_oauth2_token(token, request_adapter, GOOGLE_CLIENT_ID)

        # Verify issuer
        if idinfo["iss"] not in ["accounts.google.com", "https://accounts.google.com"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token issuer",
            )

        # Verify email
        if not idinfo.get("email_verified"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email not verified",
            )
        return AuthResponse(
            google_id=idinfo["sub"],
            email=idinfo["email"],
            name=idinfo["name"],
            jti=idinfo["jti"],
            picture=idinfo["picture"],
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
