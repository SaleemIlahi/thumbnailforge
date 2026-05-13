from datetime import datetime
from typing import List, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now

# ONLY for type hints
if TYPE_CHECKING:
    from models.image import Image


# SQL Schema Image
class Job(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    prompt: str = Field(default="")
    num_images: int = Field(default=1, ge=1, le=3)
    headshot_url: str = Field(default="")
    status: str = Field(default="pending")
    created_at: datetime = Field(default_factory=_now)

    images: List["Image"] = Relationship(back_populates="job")
