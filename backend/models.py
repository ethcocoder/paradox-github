"""
SQLAlchemy ORM models for GitHub Clone & Backup application.
All models use JSONB fields for flexible GitHub API payload storage.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from database import Base
import enum

class SyncStatus(str, enum.Enum):
    """Enum for sync status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"

class User(Base):
    """User model - stores GitHub user information and authentication tokens."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(Integer, unique=True, index=True, nullable=False)
    github_username = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), index=True)
    name = Column(String(255))
    avatar_url = Column(String(500))
    access_token = Column(String(500), nullable=False)
    refresh_token = Column(String(500))
    token_expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_synced_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    repositories = relationship("Repository", back_populates="user", cascade="all, delete-orphan")
    sync_logs = relationship("SyncLog", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_user_github_id', 'github_id'),
        Index('idx_user_github_username', 'github_username'),
    )

class Repository(Base):
    """Repository model - stores GitHub repository metadata with JSONB raw data."""
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    github_id = Column(Integer, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    full_name = Column(String(512), nullable=False)
    description = Column(Text)
    url = Column(String(500), nullable=False)
    clone_url = Column(String(500), nullable=False)
    language = Column(String(50))
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    watchers = Column(Integer, default=0)
    is_private = Column(Boolean, default=False)
    is_fork = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    pushed_at = Column(DateTime)
    synced_at = Column(DateTime)
    sync_status = Column(Enum(SyncStatus), default=SyncStatus.PENDING)
    local_path = Column(String(500))  # Path to local mirror on disk
    
    # JSONB field for full GitHub API payload
    raw_data = Column(JSONB, default={})
    
    # Relationships
    user = relationship("User", back_populates="repositories")
    issues = relationship("Issue", back_populates="repository", cascade="all, delete-orphan")
    pull_requests = relationship("PullRequest", back_populates="repository", cascade="all, delete-orphan")
    sync_logs = relationship("SyncLog", back_populates="repository", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_repo_user_id', 'user_id'),
        Index('idx_repo_github_id', 'github_id'),
        Index('idx_repo_sync_status', 'sync_status'),
    )

class Issue(Base):
    """Issue model - stores GitHub issues with JSONB raw API data."""
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"), nullable=False, index=True)
    github_id = Column(Integer, nullable=False)
    number = Column(Integer, nullable=False)
    title = Column(String(500), nullable=False)
    body = Column(Text)
    state = Column(String(50), nullable=False)  # open, closed
    author = Column(String(255))
    author_id = Column(Integer)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    closed_at = Column(DateTime)
    
    # JSONB field for full GitHub API payload
    raw_data = Column(JSONB, default={})
    
    # Relationships
    repository = relationship("Repository", back_populates="issues")
    comments = relationship("Comment", back_populates="issue", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_issue_repo_id', 'repository_id'),
        Index('idx_issue_number', ('repository_id', 'number')),
        Index('idx_issue_state', 'state'),
    )

class PullRequest(Base):
    """PullRequest model - stores GitHub PRs with JSONB raw API data."""
    __tablename__ = "pull_requests"

    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"), nullable=False, index=True)
    github_id = Column(Integer, nullable=False)
    number = Column(Integer, nullable=False)
    title = Column(String(500), nullable=False)
    body = Column(Text)
    state = Column(String(50), nullable=False)  # open, closed, merged
    author = Column(String(255))
    author_id = Column(Integer)
    source_branch = Column(String(255))
    target_branch = Column(String(255))
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    closed_at = Column(DateTime)
    merged_at = Column(DateTime)
    
    # JSONB field for full GitHub API payload
    raw_data = Column(JSONB, default={})
    
    # Relationships
    repository = relationship("Repository", back_populates="pull_requests")
    comments = relationship("Comment", back_populates="pr", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_pr_repo_id', 'repository_id'),
        Index('idx_pr_number', ('repository_id', 'number')),
        Index('idx_pr_state', 'state'),
    )

class Comment(Base):
    """Comment model - stores issue and PR comments with JSONB raw data."""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"), nullable=True, index=True)
    pr_id = Column(Integer, ForeignKey("pull_requests.id"), nullable=True, index=True)
    github_id = Column(Integer, nullable=False)
    author = Column(String(255))
    author_id = Column(Integer)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    
    # JSONB field for full GitHub API payload
    raw_data = Column(JSONB, default={})
    
    # Relationships
    issue = relationship("Issue", back_populates="comments")
    pr = relationship("PullRequest", back_populates="comments")

    __table_args__ = (
        Index('idx_comment_issue_id', 'issue_id'),
        Index('idx_comment_pr_id', 'pr_id'),
    )

class SyncLog(Base):
    """SyncLog model - tracks sync history and status for repositories."""
    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"), nullable=False, index=True)
    sync_type = Column(String(50), nullable=False)  # clone, metadata, full
    status = Column(Enum(SyncStatus), default=SyncStatus.PENDING)
    message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    items_processed = Column(Integer, default=0)
    items_failed = Column(Integer, default=0)
    
    # JSONB field for detailed sync metadata
    metadata = Column(JSONB, default={})
    
    # Relationships
    user = relationship("User", back_populates="sync_logs")
    repository = relationship("Repository", back_populates="sync_logs")

    __table_args__ = (
        Index('idx_sync_log_user_id', 'user_id'),
        Index('idx_sync_log_repo_id', 'repository_id'),
        Index('idx_sync_log_status', 'status'),
        Index('idx_sync_log_started_at', 'started_at'),
    )
