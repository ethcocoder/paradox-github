"""
Database configuration and connection management.
Uses SQLAlchemy ORM with PostgreSQL backend.
"""

import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv

load_dotenv()

# Database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/github_backup"
)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool if os.getenv("ENV") == "production" else None,
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
    future=True
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

# Base class for all models
Base = declarative_base()

def init_db():
    """Initialize database by creating all tables."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Get database session for dependency injection."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Enable UUID support for PostgreSQL
@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Enable UUID extension on PostgreSQL connection."""
    if "postgresql" in DATABASE_URL:
        cursor = dbapi_conn.cursor()
        try:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";")
            cursor.close()
        except Exception as e:
            print(f"Warning: Could not enable UUID extension: {e}")
