import logging
import json
from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select

from core.database import get_session
from models.plan import Plan
from models.user import User, Role

from schemas.plan_type import CreatePlanRequest, PlanResponse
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
    user: User = Depends(verify_token(Role.ADMIN))
):
    try:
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
