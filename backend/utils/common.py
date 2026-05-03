from uuid import uuid4
from datetime import datetime, timezone


# Generate unique id
def _uuid() -> str:
    return str(uuid4())


# Current UTC datetime
def _now() -> datetime:
    return datetime.now(timezone.utc)
