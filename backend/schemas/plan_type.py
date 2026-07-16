from typing import Optional
from pydantic import BaseModel
from models.plan import PlanType


# Create Request
class CreatePlanRequest(BaseModel):
    name: str
    plan_type: PlanType
    price: int
    total_credits: int
    credit_interval: str
    description: str


# Response
class PlanResponse(CreatePlanRequest):
    id: str


# Update Request
class UpdatePlanRequest(BaseModel):
    id: str
    name: Optional[str]
    plan_type: Optional[PlanType]
    price: Optional[int]
    total_credits: Optional[int]
    credit_interval: Optional[str]
    description: Optional[str]


# Delete Request
class DeletePlanRequest(BaseModel):
    id: str
