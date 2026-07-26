import logging
import json
from fastapi import APIRouter, Depends, status, HTTPException
from sqlmodel import Session, select

from core.database import get_session
from models.plan import Plan
from models.user import User, Role

from schemas.plan_type import CreatePlanRequest, PlanResponse, UpdatePlanRequest
from schemas.common import ApiSuccessResponse, ApiErrorResponse

from utils.jwt import verify_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/plan")


@router.post(
    "/create-plan", response_model=ApiSuccessResponse[PlanResponse] | ApiErrorResponse
)
async def create_plan(
    request: CreatePlanRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.ADMIN)),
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

        plan = Plan(
            name=request.name,
            price=request.price,
            plan_type=request.plan_type,
            description=request.description,
            total_credits=request.total_credits,
            credit_interval=request.credit_interval,
        )

        session.add(plan)
        session.commit()

        session.refresh(plan)

        return ApiSuccessResponse(
            status_code=status.HTTP_201_CREATED,
            message="Plan created successfully",
            data=PlanResponse(
                id=plan.id,
                name=plan.name,
                plan_type=plan.plan_type,
                price=plan.price,
                total_credits=plan.total_credits,
                credit_interval=plan.credit_interval,
                description=plan.description,
            ),
        )
    except Exception as e:
        session.rollback()

        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to create plan",
            error=str(e),
        )


@router.post(
    "/get-all-plans",
    response_model=ApiSuccessResponse[list[PlanResponse]] | ApiErrorResponse,
)
async def get_all_plans(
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

        plans = session.exec(select(Plan)).all()

        return ApiSuccessResponse(
            status_code=status.HTTP_200_OK,
            message="Plans retrieved successfully",
            data=[
                PlanResponse(
                    id=plan.id,
                    name=plan.name,
                    plan_type=plan.plan_type,
                    price=plan.price,
                    total_credits=plan.total_credits,
                    credit_interval=plan.credit_interval,
                    description=plan.description,
                )
                for plan in plans
            ],
        )
    except Exception as e:
        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to retrieve plans",
            error=str(e),
        )


@router.post(
    "/update-plan-by-id",
    response_model=ApiSuccessResponse[PlanResponse] | ApiErrorResponse,
)
async def update_plan_by_id(
    request: UpdatePlanRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.ADMIN)),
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

        plan = session.exec(select(Plan).where(Plan.id == request.id)).first()

        if not plan:
            return ApiErrorResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                message="Plan not found",
            )

        if plan.name:
            plan.name = request.name
        if plan.plan_type:
            plan.plan_type = request.plan_type
        if plan.price:
            plan.price = request.price
        if plan.total_credits:
            plan.total_credits = request.total_credits
        if plan.credit_interval:
            plan.credit_interval = request.credit_interval
        if plan.description:
            plan.description = request.description

        session.add(plan)
        session.commit()

        session.refresh(plan)

        return ApiSuccessResponse(
            status_code=status.HTTP_200_OK,
            message="Plan updated successfully",
            data=PlanResponse(
                id=plan.id,
                name=plan.name,
                plan_type=plan.plan_type,
                price=plan.price,
                total_credits=plan.total_credits,
                credit_interval=plan.credit_interval,
                description=plan.description,
            ),
        )
    except Exception as e:
        return ApiErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to retrieve plan",
            error=str(e),
        )
