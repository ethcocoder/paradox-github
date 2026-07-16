"""
Pull Requests management routes.
Handles PR listing, filtering, and details.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, and_
from typing import Optional

from database import get_db
from models import User, Repository, PullRequest
from schemas import PullRequestResponse, PullRequestListResponse
from routes.auth import get_current_user_from_token, get_token_from_header

router = APIRouter()

@router.get("/", response_model=PullRequestListResponse)
async def list_pull_requests(
    repo_id: Optional[int] = None,
    state: Optional[str] = Query(None, regex="^(open|closed|merged)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List pull requests with pagination and filtering.
    Can filter by repository, state (open/closed/merged).
    """
    query = select(PullRequest).join(Repository).where(Repository.user_id == current_user.id)
    
    if repo_id:
        query = query.where(PullRequest.repository_id == repo_id)
    
    if state:
        query = query.where(PullRequest.state == state)
    
    # Get total count
    total_query = select(PullRequest).join(Repository).where(Repository.user_id == current_user.id)
    if repo_id:
        total_query = total_query.where(PullRequest.repository_id == repo_id)
    if state:
        total_query = total_query.where(PullRequest.state == state)
    total = len(db.execute(total_query).scalars().all())
    
    # Get paginated results
    prs = db.execute(
        query.order_by(desc(PullRequest.created_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return PullRequestListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[PullRequestResponse.from_orm(pr) for pr in prs]
    )

@router.get("/{pr_id}", response_model=PullRequestResponse)
async def get_pull_request(
    pr_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """Get pull request details by ID."""
    stmt = select(PullRequest).join(Repository).where(
        and_(PullRequest.id == pr_id, Repository.user_id == current_user.id)
    )
    pr = db.execute(stmt).scalars().first()
    
    if not pr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pull request not found"
        )
    
    return PullRequestResponse.from_orm(pr)

@router.get("/repository/{repo_id}", response_model=PullRequestListResponse)
async def list_repository_pull_requests(
    repo_id: int,
    state: Optional[str] = Query(None, regex="^(open|closed|merged)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List pull requests for a specific repository.
    """
    # Verify repository belongs to current user
    repo_stmt = select(Repository).where(
        and_(Repository.id == repo_id, Repository.user_id == current_user.id)
    )
    repository = db.execute(repo_stmt).scalars().first()
    
    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    query = select(PullRequest).where(PullRequest.repository_id == repo_id)
    
    if state:
        query = query.where(PullRequest.state == state)
    
    # Get total count
    total_query = select(PullRequest).where(PullRequest.repository_id == repo_id)
    if state:
        total_query = total_query.where(PullRequest.state == state)
    total = len(db.execute(total_query).scalars().all())
    
    # Get paginated results
    prs = db.execute(
        query.order_by(desc(PullRequest.created_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return PullRequestListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[PullRequestResponse.from_orm(pr) for pr in prs]
    )
