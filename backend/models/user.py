from datetime import datetime
from typing import List, TYPE_CHECKING, Annotated
from sqlmodel import Field, SQLModel, Relationship
from utils.common import _uuid, _now
from pydantic import StringConstraints, EmailStr
from enum import Enum

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB

# ONLY for type hints
if TYPE_CHECKING:
    from models.usage import Usage
    from models.subscription import Subscription
    from models.job import Job
    from models.image import Image

Username = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)
]


class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"


class Permission(str, Enum):
    CREATE_PLAN = "create_plan"
    UPDATE_PLAN = "update_plan"
    DELETE_PLAN = "delete_plan"
    UPLOAD_HEADSHOT_IMAGE = "upload_headshot_image"
    PROMPT_TEXT = "prompt_text"
    VARIANTS = "variants"
    GENERATE_THUMBNAIL_IMAGE = "generate_thumbnail_image"


class UserStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    BANNED = "banned"


# SQL Schema User
class User(SQLModel, table=True):
    id: str = Field(default_factory=_uuid, primary_key=True)
    username: Username = Field(nullable=False)
    email: EmailStr = Field(nullable=False, index=True, unique=True)
    profile_url: str | None = Field(default=None)
    google_user_id: str | None = Field(default=None, unique=True)
    refresh_token: str = Field(default="")
    role: Role = Field(default=Role.USER)
    permission: List[Permission] = Field(
        sa_column=Column(JSONB),
        default=[
            Permission.UPLOAD_HEADSHOT_IMAGE,
            Permission.PROMPT_TEXT,
            Permission.VARIANTS,
            Permission.GENERATE_THUMBNAIL_IMAGE,
        ],
    )
    status: UserStatus = Field(default=UserStatus.ACTIVE)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(
        default_factory=_now, sa_column_kwargs={"onupdate": _now}
    )

    # Relationships
    usages: List["Usage"] = Relationship(back_populates="user")
    subscriptions: List["Subscription"] = Relationship(back_populates="user")
    jobs: List["Job"] = Relationship(back_populates="user")
    images: List["Image"] = Relationship(back_populates="user")
