from datetime import datetime
from typing import List, TYPE_CHECKING, Optional
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from enum import Enum

# ONLY for type hints
if TYPE_CHECKING:
    from models.image import Image
    from models.user import User


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# SQL Schema Image
class Job(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    prompt: str = Field(default="")
    num_images: int = Field(default=1, ge=1, le=3)
    headshot_url: str = Field(default="")
    status: JobStatus = Field(default=JobStatus.PENDING)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    user: Optional["User"] = Relationship(back_populates="jobs")
    images: List["Image"] = Relationship(back_populates="job")
