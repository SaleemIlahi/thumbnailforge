from sqlmodel import SQLModel, create_engine, Session
from core.config import DATABASE_URL

# Create SQL MODEL engine
# Engine manages the database connection
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set True to log SQL queries
    connect_args={"check_same_thread": False},  # Needed for SQLite multithreading
)


# Create all database tables from SQLModel models
def create_table():
    SQLModel.metadata.create_all(engine)


# FastAPI database session dependency
# Opens a session for each request
# Automatically closes session after request finishes
def get_session():
    with Session(engine) as session:
        yield session
