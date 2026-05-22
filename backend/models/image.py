from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from enum import Enum

# ONLY for type hints
if TYPE_CHECKING:
    from models.job import Job
    from models.user import User


class ImageStatus(str, Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


# SQL Schema Image
class Image(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    job_id: str = Field(foreign_key="job.id", index=True)
    style_name: str = Field(default="")
    image_url: Optional[str] = Field(default="")
    status: ImageStatus = Field(default=ImageStatus.PENDING, index=True)
    error_messsage: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    user: Optional["User"] = Relationship(back_populates="images")
    job: Optional["Job"] = Relationship(back_populates="images")
