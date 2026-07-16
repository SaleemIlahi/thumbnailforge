from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from enum import Enum
from typing import List, TYPE_CHECKING

# ONLY for type hints
if TYPE_CHECKING:
    from models.subscription import Subscription


# Enums PlanType
class PlanType(str, Enum):
    FREE = "free"
    PREMIUM = "premium"
    ULTRA = "ultra"


class CreditInterval(str, Enum):
    DAILY = "daily"
    MONTHLY = "monthly"
    YEARLY = "yearly"


# SQL Schema Plans
class Plan(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(default="")
    price: float = Field(default=0.0)
    plan_type: PlanType = Field(default=PlanType.FREE)
    description: str = Field(default="")
    total_credits: int = Field(default=2)
    credit_interval: CreditInterval = Field(default=CreditInterval.MONTHLY)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    subscriptions: List["Subscription"] = Relationship(back_populates="plan")
