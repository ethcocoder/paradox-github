"""
Repository management routes.
Handles repository listing, details, and sync triggering.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from typing import Optional
import httpx

from database import get_db
from models import User, Repository, SyncStatus
from schemas import RepositoryResponse, RepositoryListResponse
from routes.auth import get_current_user_from_token, get_token_from_header

router = APIRouter()

@router.get("/", response_model=RepositoryListResponse)
async def list_repositories(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sync_status: Optional[str] = None,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    List user's repositories with pagination and filtering.
    """
    query = select(Repository).where(Repository.user_id == current_user.id)
    
    if sync_status:
        query = query.where(Repository.sync_status == sync_status)
    
    # Get total count
    total = db.execute(select(Repository).where(Repository.user_id == current_user.id)).scalars().all().__len__()
    
    # Get paginated results
    repositories = db.execute(
        query.order_by(desc(Repository.updated_at)).limit(limit).offset(offset)
    ).scalars().all()
    
    return RepositoryListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[RepositoryResponse.from_orm(repo) for repo in repositories]
    )

@router.get("/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """Get repository details by ID."""
    stmt = select(Repository).where(
        (Repository.id == repo_id) & (Repository.user_id == current_user.id)
    )
    repository = db.execute(stmt).scalars().first()
    
    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    return RepositoryResponse.from_orm(repository)

@router.post("/sync-from-github")
async def sync_repositories_from_github(
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    Fetch repositories from GitHub and sync with local database.
    This endpoint fetches all repositories from the authenticated GitHub account.
    """
    try:
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {current_user.access_token}"}
            page = 1
            per_page = 100
            synced_count = 0
            
            while True:
                response = await client.get(
                    f"https://api.github.com/user/repos?page={page}&per_page={per_page}",
                    headers=headers
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Failed to fetch repositories from GitHub"
                    )
                
                repos = response.json()
                if not repos:
                    break
                
                for repo_data in repos:
                    # Check if repository already exists
                    stmt = select(Repository).where(
                        (Repository.github_id == repo_data["id"]) & 
                        (Repository.user_id == current_user.id)
                    )
                    existing_repo = db.execute(stmt).scalars().first()
                    
                    if existing_repo:
                        # Update existing repository
                        existing_repo.name = repo_data["name"]
                        existing_repo.full_name = repo_data["full_name"]
                        existing_repo.description = repo_data.get("description")
                        existing_repo.url = repo_data["html_url"]
                        existing_repo.clone_url = repo_data["clone_url"]
                        existing_repo.language = repo_data.get("language")
                        existing_repo.stars = repo_data["stargazers_count"]
                        existing_repo.forks = repo_data["forks_count"]
                        existing_repo.watchers = repo_data["watchers_count"]
                        existing_repo.is_private = repo_data["private"]
                        existing_repo.is_fork = repo_data["fork"]
                        existing_repo.raw_data = repo_data
                    else:
                        # Create new repository
                        new_repo = Repository(
                            user_id=current_user.id,
                            github_id=repo_data["id"],
                            name=repo_data["name"],
                            full_name=repo_data["full_name"],
                            description=repo_data.get("description"),
                            url=repo_data["html_url"],
                            clone_url=repo_data["clone_url"],
                            language=repo_data.get("language"),
                            stars=repo_data["stargazers_count"],
                            forks=repo_data["forks_count"],
                            watchers=repo_data["watchers_count"],
                            is_private=repo_data["private"],
                            is_fork=repo_data["fork"],
                            created_at=repo_data["created_at"],
                            updated_at=repo_data["updated_at"],
                            pushed_at=repo_data.get("pushed_at"),
                            sync_status=SyncStatus.PENDING,
                            raw_data=repo_data
                        )
                        db.add(new_repo)
                    
                    synced_count += 1
                
                page += 1
            
            db.commit()
            
            return {
                "message": "Repositories synced successfully",
                "synced_count": synced_count
            }
    
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"GitHub API error: {str(e)}"
        )

@router.post("/{repo_id}/trigger-sync")
async def trigger_repository_sync(
    repo_id: int,
    current_user: User = Depends(lambda token=Depends(get_token_from_header), db=Depends(get_db): get_current_user_from_token(token, db)),
    db: Session = Depends(get_db)
):
    """
    Trigger manual sync for a specific repository.
    This will queue a background job to clone and sync the repository.
    """
    stmt = select(Repository).where(
        (Repository.id == repo_id) & (Repository.user_id == current_user.id)
    )
    repository = db.execute(stmt).scalars().first()
    
    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    # Update sync status to in_progress
    repository.sync_status = SyncStatus.IN_PROGRESS
    db.commit()
    
    # TODO: Queue Celery task for repository sync
    # from tasks import sync_repository
    # sync_repository.delay(repository.id, current_user.id)
    
    return {
        "message": "Sync job queued",
        "repository_id": repo_id,
        "status": "in_progress"
    }
