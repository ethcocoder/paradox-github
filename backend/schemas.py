"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class SyncStatusEnum(str, Enum):
    """Sync status enum."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"

# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    github_username: str
    email: Optional[str] = None
    name: Optional[str] = None

class UserResponse(BaseModel):
    """User response schema."""
    id: int
    github_id: int
    github_username: str
    email: Optional[str]
    name: Optional[str]
    avatar_url: Optional[str]
    created_at: datetime
    updated_at: datetime
    last_synced_at: Optional[datetime]
    is_active: bool

    class Config:
        from_attributes = True

# Token Schemas
class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """Token data schema."""
    user_id: int
    exp: datetime

# Repository Schemas
class RepositoryBase(BaseModel):
    """Base repository schema."""
    name: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: int = 0
    is_private: bool = False

class RepositoryCreate(RepositoryBase):
    """Repository creation schema."""
    github_id: int
    full_name: str
    url: str
    clone_url: str

class RepositoryUpdate(BaseModel):
    """Repository update schema."""
    description: Optional[str] = None
    stars: Optional[int] = None
    language: Optional[str] = None
    synced_at: Optional[datetime] = None
    sync_status: Optional[SyncStatusEnum] = None

class RepositoryResponse(RepositoryBase):
    """Repository response schema."""
    id: int
    github_id: int
    full_name: str
    url: str
    clone_url: str
    forks: int
    watchers: int
    is_fork: bool
    created_at: datetime
    updated_at: datetime
    pushed_at: Optional[datetime]
    synced_at: Optional[datetime]
    sync_status: SyncStatusEnum
    local_path: Optional[str]
    raw_data: Dict[str, Any] = {}

    class Config:
        from_attributes = True

# Issue Schemas
class IssueBase(BaseModel):
    """Base issue schema."""
    title: str
    body: Optional[str] = None
    state: str = "open"
    author: Optional[str] = None

class IssueCreate(IssueBase):
    """Issue creation schema."""
    github_id: int
    number: int
    author_id: Optional[int] = None

class IssueResponse(IssueBase):
    """Issue response schema."""
    id: int
    repository_id: int
    github_id: int
    number: int
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]
    raw_data: Dict[str, Any] = {}

    class Config:
        from_attributes = True

# Pull Request Schemas
class PullRequestBase(BaseModel):
    """Base pull request schema."""
    title: str
    body: Optional[str] = None
    state: str = "open"
    author: Optional[str] = None
    source_branch: Optional[str] = None
    target_branch: Optional[str] = None

class PullRequestCreate(PullRequestBase):
    """Pull request creation schema."""
    github_id: int
    number: int
    author_id: Optional[int] = None

class PullRequestResponse(PullRequestBase):
    """Pull request response schema."""
    id: int
    repository_id: int
    github_id: int
    number: int
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]
    merged_at: Optional[datetime]
    raw_data: Dict[str, Any] = {}

    class Config:
        from_attributes = True

# Comment Schemas
class CommentBase(BaseModel):
    """Base comment schema."""
    body: str
    author: Optional[str] = None

class CommentCreate(CommentBase):
    """Comment creation schema."""
    github_id: int
    author_id: Optional[int] = None

class CommentResponse(CommentBase):
    """Comment response schema."""
    id: int
    issue_id: Optional[int]
    pr_id: Optional[int]
    github_id: int
    created_at: datetime
    updated_at: datetime
    raw_data: Dict[str, Any] = {}

    class Config:
        from_attributes = True

# Sync Log Schemas
class SyncLogBase(BaseModel):
    """Base sync log schema."""
    sync_type: str
    status: SyncStatusEnum = SyncStatusEnum.PENDING
    message: Optional[str] = None

class SyncLogCreate(SyncLogBase):
    """Sync log creation schema."""
    repository_id: int

class SyncLogResponse(SyncLogBase):
    """Sync log response schema."""
    id: int
    user_id: int
    repository_id: int
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: Optional[int]
    items_processed: int = 0
    items_failed: int = 0
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True

# List Response Schemas
class ListResponse(BaseModel):
    """Generic list response schema."""
    total: int
    limit: int
    offset: int
    items: List[Any]

class RepositoryListResponse(ListResponse):
    """Repository list response schema."""
    items: List[RepositoryResponse]

class IssueListResponse(ListResponse):
    """Issue list response schema."""
    items: List[IssueResponse]

class PullRequestListResponse(ListResponse):
    """Pull request list response schema."""
    items: List[PullRequestResponse]

class SyncLogListResponse(ListResponse):
    """Sync log list response schema."""
    items: List[SyncLogResponse]
