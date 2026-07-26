from fastapi import APIRouter, status, HTTPException, Depends, Response

from services.auth_service import verify_google_token
from schemas.common import ApiSuccessResponse, ApiErrorResponse
from schemas.auth_type import AuthResponse, AuthRequest, LogoutResponse
from sqlmodel import Session, select, update
from core.database import get_session
from models.user import User, Role, Permission
from models.subscription import Subscription
from models.plan import Plan
from utils.jwt import create_access_token, create_refresh_token, verify_token
import traceback
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/google", response_model=ApiSuccessResponse[AuthResponse] | ApiErrorResponse
)
async def google_login(
    response: Response, payload: AuthRequest, session: Session = Depends(get_session)
):
    try:
        user = verify_google_token(payload.token)

        refresh_token = create_refresh_token(user.google_id, user.jti)
        access_token = create_access_token(user.google_id, user.jti)

        # Check if user already exists
        existing_user = session.exec(
            select(User).where(User.email == user.email)
        ).first()

        if existing_user:
            # Update existing user
            existing_user.username = user.name
            existing_user.profile_url = user.picture
            existing_user.refresh_token = refresh_token.refresh_token
            user_data = existing_user

            checkSubscription = session.exec(
                select(Subscription)
                .where(Subscription.user_id == existing_user.id)
                .where(
                    func.year(Subscription.current_period_end) == func.year(func.now()),
                    func.month(Subscription.current_period_end)
                    == func.month(func.now()),
                )
            ).first()

            if not checkSubscription:
                free_plan = session.exec(
                    select(Plan).where(Plan.plan_type == "free")
                ).first()
                if free_plan:
                    subscription = Subscription(
                        user_id=existing_user.id,
                        plan_id=free_plan.id,
                        remaining_credits=free_plan.total_credits,
                        status="active",
                    )
                    session.add(subscription)
        else:
            user_data = User(
                username=user.name,
                email=user.email,
                profile_url=user.picture,
                google_user_id=user.google_id,
                refresh_token=refresh_token.refresh_token,
            )

            session.add(user_data)

            free_plan = session.exec(
                select(Plan).where(Plan.plan_type == "free")
            ).first()
            if free_plan:
                subscription = Subscription(
                    user_id=user_data.id,
                    plan_id=free_plan.id,
                    remaining_credits=free_plan.total_credits,
                    status="active",
                )
                session.add(subscription)
        session.commit()

        session.refresh(user_data)

        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=60 * 15,
            path="/",
        )

        response.set_cookie(
            key="refresh_token",
            value=refresh_token.refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=60 * 60 * 24 * 30,
            path="/",
        )

        return ApiSuccessResponse(
            status_code=status.HTTP_200_OK,
            message="login successfully",
            data=AuthResponse(
                google_id=user_data.google_user_id,
                email=user_data.email,
                name=user_data.username,
                jti=user.jti,
                picture=user_data.profile_url,
            ),
        )

    except HTTPException as e:

        return ApiErrorResponse(
            status_code=e.status_code,
            message="Google authentication failed",
            error=str(e.detail),
        )
    except Exception as e:
        print(traceback.format_exc())
        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to google login",
            error=str(e),
        )


@router.get(
    "/logout", response_model=ApiSuccessResponse[LogoutResponse] | ApiErrorResponse
)
async def logout(
    response: Response,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.USER)),
):
    try:
        if not current_user.get("access_token"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not authenticated",
            )

        if not current_user.get("access_token").get("sub") or not current_user.get(
            "access_token"
        ).get("jti"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        session.exec(
            update(User)
            .where(User.google_user_id == current_user.get("access_token").get("sub"))
            .values(refresh_token="")
        )

        session.commit()

        response.delete_cookie(
            key="access_token",
            path="/",
        )

        response.delete_cookie(
            key="refresh_token",
            path="/",
        )

        return ApiSuccessResponse(
            status_code=status.HTTP_200_OK,
            message="Logout Successfully",
            data=LogoutResponse(token=""),
        )

    except Exception as e:
        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to logout",
            error=str(e),
        )


@router.get("/me", response_model=ApiSuccessResponse[AuthResponse] | ApiErrorResponse)
async def get_current_user(
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.USER)),
):
    try:
        if not current_user.get("access_token"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not authenticated",
            )

        if not current_user.get("access_token").get("sub") or not current_user.get(
            "access_token"
        ).get("jti"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        existing_user = session.exec(
            select(User).where(
                User.google_user_id == current_user.get("access_token").get("sub")
            )
        ).first()

        return ApiSuccessResponse(
            status_code=status.HTTP_200_OK,
            message="User retrieved successfully",
            data=AuthResponse(
                google_id=current_user.get("access_token").get("sub"),
                email=existing_user.email,
                name=existing_user.username,
                jti=current_user.get("access_token").get("jti"),
                picture=existing_user.profile_url,
            ),
        )
    except HTTPException as e:
        print(e)
        return ApiErrorResponse(
            status_code=e.status_code,
            message="Failed to retrieve user",
            error=str(e.detail),
        )
    except Exception as e:
        print(traceback.format_exc())
        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to retrieve user",
            error=str(e),
        )
