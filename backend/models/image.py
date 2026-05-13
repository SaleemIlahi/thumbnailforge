from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now

# ONLY for type hints
if TYPE_CHECKING:
    from models.job import Job


# SQL Schema Image
class Image(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    job_id: str = Field(foreign_key="job.id")
    style_name: str = Field(default="")
    image_url: Optional[str] = Field(default="")
    status: str = Field(default="pending")
    error_messsage: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=_now)

    job: Optional["Job"] = Relationship(back_populates="images")
