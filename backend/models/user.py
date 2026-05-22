from datetime import datetime
from typing import List, TYPE_CHECKING, Annotated
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from pydantic import StringConstraints, EmailStr

# ONLY for type hints
if TYPE_CHECKING:
    from models.usage import Usage
    from models.subscription import Subscription
    from models.job import Job
    from models.image import Image

Username = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)
]


# SQL Schema User
class User(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    username: Username = Field(nullable=False)
    email: EmailStr = Field(nullable=False, index=True, unique=True)
    profile_url: str | None = Field(default=None)
    google_token_id: str | None = Field(default=None)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    usages: List["Usage"] = Relationship(back_populates="user")
    subscriptions: List["Subscription"] = Relationship(back_populates="user")
    jobs: List["Job"] = Relationship(back_populates="user")
    images: List["Image"] = Relationship(back_populates="user")
