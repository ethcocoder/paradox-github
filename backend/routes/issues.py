"""
Issues management routes.
Handles issue listing, filtering, and details.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, and_
from typing import Optional

from database import get_db
from models import User, Repository, Issue
from schemas import IssueResponse, IssueListResponse
from routes.auth import get_current_user_from_token, get_token_from_header

router = APIRouter()

@router.get("/", response_model=IssueListResponse)
async def list_issues(
    repo_id: Optional[int] = None,
    state: Optional[str] = Query(None, regex="^(open|closed)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List issues with pagination and filtering.
    Can filter by repository, state (open/closed).
    """
    query = select(Issue).join(Repository).where(Repository.user_id == current_user.id)
    
    if repo_id:
        query = query.where(Issue.repository_id == repo_id)
    
    if state:
        query = query.where(Issue.state == state)
    
    # Get total count
    total_query = select(Issue).join(Repository).where(Repository.user_id == current_user.id)
    if repo_id:
        total_query = total_query.where(Issue.repository_id == repo_id)
    if state:
        total_query = total_query.where(Issue.state == state)
    total = len(db.execute(total_query).scalars().all())
    
    # Get paginated results
    issues = db.execute(
        query.order_by(desc(Issue.created_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return IssueListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[IssueResponse.from_orm(issue) for issue in issues]
    )

@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """Get issue details by ID."""
    stmt = select(Issue).join(Repository).where(
        and_(Issue.id == issue_id, Repository.user_id == current_user.id)
    )
    issue = db.execute(stmt).scalars().first()
    
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    return IssueResponse.from_orm(issue)

@router.get("/repository/{repo_id}", response_model=IssueListResponse)
async def list_repository_issues(
    repo_id: int,
    state: Optional[str] = Query(None, regex="^(open|closed)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List issues for a specific repository.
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
    
    query = select(Issue).where(Issue.repository_id == repo_id)
    
    if state:
        query = query.where(Issue.state == state)
    
    # Get total count
    total_query = select(Issue).where(Issue.repository_id == repo_id)
    if state:
        total_query = total_query.where(Issue.state == state)
    total = len(db.execute(total_query).scalars().all())
    
    # Get paginated results
    issues = db.execute(
        query.order_by(desc(Issue.created_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return IssueListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[IssueResponse.from_orm(issue) for issue in issues]
    )
