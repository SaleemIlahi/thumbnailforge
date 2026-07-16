from sqlmodel import SQLModel, create_engine, Session
from core.config import SUPERBASE_DATABASE_URL

# Create SQL MODEL engine
# Engine manages the database connection
engine = create_engine(
    SUPERBASE_DATABASE_URL,
    echo=False,  # Set True to log SQL queries
)


# FastAPI database session dependency
# Opens a session for each request
# Automatically closes session after request finishes
def get_session():
    with Session(engine) as session:
        yield session
