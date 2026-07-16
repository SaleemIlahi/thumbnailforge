from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now

# ONLY for type hints
if TYPE_CHECKING:
    from models.user import User


# SQL Schema Usage
class Usage(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    credits_used: int = Field(default=1, index=True)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    user: Optional["User"] = Relationship(back_populates="usages")
