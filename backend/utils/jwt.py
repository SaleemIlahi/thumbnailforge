from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from jose.exceptions import ExpiredSignatureError
from fastapi import HTTPException, status, Request, Response, Depends
import hashlib
from schemas.auth_type import JWTRefreshTokenResponse, VerifyTokenResponse
from core.config import (
    REFRESH_TOKEN_SECRET_KEY,
    ACCESS_TOKEN_SECRET_KEY,
    REFRESH_TOKEN_EXPIRE_DAYS,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    HASH_ALGORITHM,
)
from sqlmodel import Session, select
from core.database import get_session
from models.user import User, Role


def create_access_token(user_id: str, jti: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": user_id,
        "type": "access",
        "jti": jti,
        "exp": expire,
    }

    return jwt.encode(payload, ACCESS_TOKEN_SECRET_KEY, algorithm=HASH_ALGORITHM)


def create_refresh_token(user_id: str, jti: str) -> JWTRefreshTokenResponse:
    expire = datetime.now(timezone.utc) + timedelta(days=int(REFRESH_TOKEN_EXPIRE_DAYS))

    payload = {
        "sub": user_id,
        "jti": jti,
        "type": "refresh",
        "exp": expire,
    }

    refresh_token = jwt.encode(
        payload, REFRESH_TOKEN_SECRET_KEY, algorithm=HASH_ALGORITHM
    )

    hashed_token = hashlib.sha256(refresh_token.encode()).hexdigest()

    return JWTRefreshTokenResponse(
        refresh_token=refresh_token,
        hashed_token=hashed_token,
        expires_at=expire,
    )


def role_based_token_verification(role: Role, session, access_token):
    if role == Role.ADMIN:
        user = session.exec(
            select(User).where(User.id == access_token.get("sub"))
        ).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User not found",
            )

        if user.role != Role.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to access this resource",
            )
        return {
            "access_token": {
                "sub": access_token.get("sub"),
                "jti": access_token.get("jti"),
            },
        }
    return {
        "access_token": {
            "sub": access_token.get("sub"),
            "jti": access_token.get("jti"),
        }
    }


def verify_token(role: Role = Role.USER) -> VerifyTokenResponse:
    def dependency(
        request: Request, response: Response, session: Session = Depends(get_session)
    ):
        access_token = request.cookies.get("access_token")
        refresh_token = request.cookies.get("refresh_token")

        try:

            if not access_token:
                if not refresh_token:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Token not found",
                    )
                refresh_token_payload = jwt.decode(
                    refresh_token,
                    REFRESH_TOKEN_SECRET_KEY,
                    algorithms=[HASH_ALGORITHM],
                )

                if refresh_token_payload.get("type") != "refresh":
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid token type",
                    )

                new_access_token = create_access_token(
                    user_id=refresh_token_payload["sub"],
                    jti=refresh_token_payload["jti"],
                )
                new_refresh_token = create_refresh_token(
                    user_id=refresh_token_payload["sub"],
                    jti=refresh_token_payload["jti"],
                )

                access_token_payload = jwt.decode(
                    new_access_token,
                    ACCESS_TOKEN_SECRET_KEY,
                    algorithms=[HASH_ALGORITHM],
                )

                response.set_cookie("access_token", new_access_token, httponly=True)
                response.set_cookie("refresh_token", new_refresh_token, httponly=True)

            else:
                access_token_payload = jwt.decode(
                    access_token,
                    ACCESS_TOKEN_SECRET_KEY,
                    algorithms=[HASH_ALGORITHM],
                )

                if access_token_payload.get("type") != "access":
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid token type",
                    )
            return role_based_token_verification(role, session, access_token_payload)

        except ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
            )

        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            )

    return dependency
