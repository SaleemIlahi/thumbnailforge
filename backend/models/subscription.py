from datetime import datetime, timedelta
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from enum import Enum

# ONLY for type hints
if TYPE_CHECKING:
    from models.plan import Plan
    from models.user import User


# Enums Status
class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


# SQL Schema Subscription
class Subscription(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    plan_id: str = Field(foreign_key="plan.id", index=True)
    status: SubscriptionStatus = Field(default=SubscriptionStatus.ACTIVE, index=True)
    remaining_credits: int = Field(default=0)
    current_period_start: datetime = Field(default_factory=_now)
    current_period_end: datetime = Field(
        default_factory=lambda: _now() + timedelta(days=30)
    )
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    user: Optional["User"] = Relationship(back_populates="subscriptions")
    plan: Optional["Plan"] = Relationship(back_populates="subscriptions")
