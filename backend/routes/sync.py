"""
Sync management routes.
Handles sync status, logs, and manual sync triggering.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, and_
from typing import Optional
from datetime import datetime

from database import get_db
from models import User, Repository, SyncLog, SyncStatus
from schemas import SyncLogResponse, SyncLogListResponse
from routes.auth import get_current_user_from_token, get_token_from_header

router = APIRouter()

@router.get("/status", response_model=dict)
async def get_sync_status(
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    Get overall sync status for all user repositories.
    Returns counts of repositories by sync status.
    """
    repo_query = select(Repository).where(Repository.user_id == current_user.id)
    repositories = db.execute(repo_query).scalars().all()
    
    status_counts = {
        "pending": 0,
        "in_progress": 0,
        "success": 0,
        "failed": 0
    }
    
    for repo in repositories:
        status_counts[repo.sync_status.value] += 1
    
    # Get last sync time
    last_sync_query = select(SyncLog).where(
        SyncLog.user_id == current_user.id
    ).order_by(desc(SyncLog.completed_at))
    
    last_sync = db.execute(last_sync_query).scalars().first()
    
    return {
        "total_repositories": len(repositories),
        "status_counts": status_counts,
        "last_sync_at": last_sync.completed_at if last_sync else None,
        "user_id": current_user.id
    }

@router.get("/logs", response_model=SyncLogListResponse)
async def list_sync_logs(
    repo_id: Optional[int] = None,
    status: Optional[str] = Query(None, regex="^(pending|in_progress|success|failed)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List sync logs with pagination and filtering.
    Can filter by repository and sync status.
    """
    query = select(SyncLog).where(SyncLog.user_id == current_user.id)
    
    if repo_id:
        query = query.where(SyncLog.repository_id == repo_id)
    
    if status:
        query = query.where(SyncLog.status == status)
    
    # Get total count
    total_query = select(SyncLog).where(SyncLog.user_id == current_user.id)
    if repo_id:
        total_query = total_query.where(SyncLog.repository_id == repo_id)
    if status:
        total_query = total_query.where(SyncLog.status == status)
    total = len(db.execute(total_query).scalars().all())
    
    # Get paginated results
    logs = db.execute(
        query.order_by(desc(SyncLog.started_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return SyncLogListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[SyncLogResponse.from_orm(log) for log in logs]
    )

@router.get("/logs/{log_id}", response_model=SyncLogResponse)
async def get_sync_log(
    log_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """Get sync log details by ID."""
    stmt = select(SyncLog).where(
        and_(SyncLog.id == log_id, SyncLog.user_id == current_user.id)
    )
    log = db.execute(stmt).scalars().first()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sync log not found"
        )
    
    return SyncLogResponse.from_orm(log)

@router.post("/repository/{repo_id}/trigger")
async def trigger_sync(
    repo_id: int,
    sync_type: str = Query("full", regex="^(clone|metadata|full)$"),
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    Trigger a manual sync for a specific repository.
    sync_type can be: clone (git mirror), metadata (issues/PRs), or full (both)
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
    
    # Create sync log entry
    sync_log = SyncLog(
        user_id=current_user.id,
        repository_id=repo_id,
        sync_type=sync_type,
        status=SyncStatus.PENDING,
        started_at=datetime.utcnow()
    )
    db.add(sync_log)
    
    # Update repository sync status
    repository.sync_status = SyncStatus.IN_PROGRESS
    db.commit()
    
    # TODO: Queue Celery task based on sync_type
    # from tasks import sync_repository_clone, sync_repository_metadata
    # if sync_type in ["clone", "full"]:
    #     sync_repository_clone.delay(repo_id, current_user.id, sync_log.id)
    # if sync_type in ["metadata", "full"]:
    #     sync_repository_metadata.delay(repo_id, current_user.id, sync_log.id)
    
    return {
        "message": "Sync job queued",
        "repository_id": repo_id,
        "sync_type": sync_type,
        "sync_log_id": sync_log.id,
        "status": "in_progress"
    }

@router.get("/repository/{repo_id}/last-sync")
async def get_last_sync(
    repo_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """Get the last sync log for a repository."""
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
    
    # Get last sync log
    log_query = select(SyncLog).where(
        SyncLog.repository_id == repo_id
    ).order_by(desc(SyncLog.started_at)).limit(1)
    
    log = db.execute(log_query).scalars().first()
    
    if not log:
        return {"message": "No sync history"}
    
    return SyncLogResponse.from_orm(log)
