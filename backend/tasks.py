"""
Celery tasks for background processing.
Handles repository cloning, metadata sync, and scheduled jobs.
"""

import os
import shutil
from datetime import datetime, timedelta
from celery import shared_task
from celery.utils.log import get_task_logger
from sqlalchemy.orm import Session
from sqlalchemy import select
import git
import httpx

from celery_config import celery_app
from database import SessionLocal
from models import User, Repository, Issue, PullRequest, Comment, SyncLog, SyncStatus
from config import settings

logger = get_task_logger(__name__)

@shared_task(bind=True, max_retries=3)
def sync_repository_clone(self, repo_id: int, user_id: int, sync_log_id: int):
    """
    Clone or update a repository using git clone --mirror.
    Preserves all branches, tags, and commit history.
    """
    db = SessionLocal()
    try:
        # Get repository and sync log
        repo = db.execute(
            select(Repository).where(Repository.id == repo_id)
        ).scalars().first()
        
        sync_log = db.execute(
            select(SyncLog).where(SyncLog.id == sync_log_id)
        ).scalars().first()
        
        if not repo or not sync_log:
            logger.error(f"Repository {repo_id} or sync log {sync_log_id} not found")
            return
        
        # Update sync log status
        sync_log.status = SyncStatus.IN_PROGRESS
        sync_log.started_at = datetime.utcnow()
        db.commit()
        
        # Create local mirror path
        mirror_path = os.path.join(settings.git_mirror_path, f"{repo.github_id}")
        
        logger.info(f"Starting clone of {repo.full_name} to {mirror_path}")
        
        try:
            if os.path.exists(mirror_path):
                # Update existing mirror
                logger.info(f"Updating existing mirror at {mirror_path}")
                git_repo = git.Repo(mirror_path)
                git_repo.remotes.origin.fetch()
            else:
                # Create new mirror
                logger.info(f"Creating new mirror at {mirror_path}")
                os.makedirs(settings.git_mirror_path, exist_ok=True)
                git.Repo.clone_from(
                    repo.clone_url,
                    mirror_path,
                    mirror=True,
                    bare=True
                )
            
            # Update repository with local path
            repo.local_path = mirror_path
            repo.sync_status = SyncStatus.SUCCESS
            repo.synced_at = datetime.utcnow()
            
            # Update sync log
            sync_log.status = SyncStatus.SUCCESS
            sync_log.completed_at = datetime.utcnow()
            sync_log.duration_seconds = int(
                (sync_log.completed_at - sync_log.started_at).total_seconds()
            )
            sync_log.message = f"Successfully cloned {repo.full_name}"
            
            db.commit()
            logger.info(f"Successfully cloned {repo.full_name}")
            
        except git.GitCommandError as e:
            logger.error(f"Git error while cloning {repo.full_name}: {str(e)}")
            repo.sync_status = SyncStatus.FAILED
            sync_log.status = SyncStatus.FAILED
            sync_log.message = f"Git error: {str(e)}"
            sync_log.completed_at = datetime.utcnow()
            db.commit()
            
            # Retry with exponential backoff
            raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))
        
    except Exception as e:
        logger.error(f"Error in sync_repository_clone: {str(e)}")
        if sync_log:
            sync_log.status = SyncStatus.FAILED
            sync_log.message = str(e)
            sync_log.completed_at = datetime.utcnow()
            db.commit()
        raise
    
    finally:
        db.close()

@shared_task(bind=True, max_retries=3)
def sync_repository_metadata(self, repo_id: int, user_id: int, sync_log_id: int):
    """
    Sync repository metadata (issues, PRs, comments) from GitHub API.
    Stores full API responses in JSONB fields.
    """
    db = SessionLocal()
    try:
        # Get user, repository, and sync log
        user = db.execute(
            select(User).where(User.id == user_id)
        ).scalars().first()
        
        repo = db.execute(
            select(Repository).where(Repository.id == repo_id)
        ).scalars().first()
        
        sync_log = db.execute(
            select(SyncLog).where(SyncLog.id == sync_log_id)
        ).scalars().first()
        
        if not user or not repo or not sync_log:
            logger.error(f"User {user_id}, repo {repo_id}, or sync log {sync_log_id} not found")
            return
        
        # Update sync log status
        sync_log.status = SyncStatus.IN_PROGRESS
        sync_log.started_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Starting metadata sync for {repo.full_name}")
        
        try:
            items_processed = 0
            items_failed = 0
            
            async def fetch_and_sync():
                nonlocal items_processed, items_failed
                
                async with httpx.AsyncClient() as client:
                    headers = {"Authorization": f"Bearer {user.access_token}"}
                    
                    # Sync issues
                    logger.info(f"Fetching issues for {repo.full_name}")
                    issues_data = await fetch_paginated(
                        client,
                        f"https://api.github.com/repos/{repo.full_name}/issues?state=all",
                        headers
                    )
                    
                    for issue_data in issues_data:
                        try:
                            stmt = select(Issue).where(
                                (Issue.repository_id == repo_id) &
                                (Issue.github_id == issue_data["id"])
                            )
                            existing_issue = db.execute(stmt).scalars().first()
                            
                            if existing_issue:
                                existing_issue.raw_data = issue_data
                            else:
                                issue = Issue(
                                    repository_id=repo_id,
                                    github_id=issue_data["id"],
                                    number=issue_data["number"],
                                    title=issue_data["title"],
                                    body=issue_data.get("body"),
                                    state=issue_data["state"],
                                    author=issue_data["user"]["login"],
                                    author_id=issue_data["user"]["id"],
                                    created_at=issue_data["created_at"],
                                    updated_at=issue_data["updated_at"],
                                    closed_at=issue_data.get("closed_at"),
                                    raw_data=issue_data
                                )
                                db.add(issue)
                            
                            items_processed += 1
                        except Exception as e:
                            logger.error(f"Error syncing issue {issue_data.get('number')}: {str(e)}")
                            items_failed += 1
                    
                    # Sync pull requests
                    logger.info(f"Fetching pull requests for {repo.full_name}")
                    prs_data = await fetch_paginated(
                        client,
                        f"https://api.github.com/repos/{repo.full_name}/pulls?state=all",
                        headers
                    )
                    
                    for pr_data in prs_data:
                        try:
                            stmt = select(PullRequest).where(
                                (PullRequest.repository_id == repo_id) &
                                (PullRequest.github_id == pr_data["id"])
                            )
                            existing_pr = db.execute(stmt).scalars().first()
                            
                            if existing_pr:
                                existing_pr.raw_data = pr_data
                            else:
                                pr = PullRequest(
                                    repository_id=repo_id,
                                    github_id=pr_data["id"],
                                    number=pr_data["number"],
                                    title=pr_data["title"],
                                    body=pr_data.get("body"),
                                    state=pr_data["state"],
                                    author=pr_data["user"]["login"],
                                    author_id=pr_data["user"]["id"],
                                    source_branch=pr_data["head"]["ref"],
                                    target_branch=pr_data["base"]["ref"],
                                    created_at=pr_data["created_at"],
                                    updated_at=pr_data["updated_at"],
                                    closed_at=pr_data.get("closed_at"),
                                    merged_at=pr_data.get("merged_at"),
                                    raw_data=pr_data
                                )
                                db.add(pr)
                            
                            items_processed += 1
                        except Exception as e:
                            logger.error(f"Error syncing PR {pr_data.get('number')}: {str(e)}")
                            items_failed += 1
                    
                    db.commit()
            
            # Run async function
            import asyncio
            asyncio.run(fetch_and_sync())
            
            # Update sync log
            sync_log.status = SyncStatus.SUCCESS
            sync_log.completed_at = datetime.utcnow()
            sync_log.duration_seconds = int(
                (sync_log.completed_at - sync_log.started_at).total_seconds()
            )
            sync_log.items_processed = items_processed
            sync_log.items_failed = items_failed
            sync_log.message = f"Synced {items_processed} items"
            
            repo.sync_status = SyncStatus.SUCCESS
            repo.synced_at = datetime.utcnow()
            
            db.commit()
            logger.info(f"Successfully synced metadata for {repo.full_name}")
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error while syncing metadata for {repo.full_name}: {str(e)}")
            sync_log.status = SyncStatus.FAILED
            sync_log.message = f"HTTP error: {str(e)}"
            sync_log.completed_at = datetime.utcnow()
            repo.sync_status = SyncStatus.FAILED
            db.commit()
            
            # Retry with exponential backoff
            raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))
        
    except Exception as e:
        logger.error(f"Error in sync_repository_metadata: {str(e)}")
        if sync_log:
            sync_log.status = SyncStatus.FAILED
            sync_log.message = str(e)
            sync_log.completed_at = datetime.utcnow()
            db.commit()
        raise
    
    finally:
        db.close()

@shared_task
def sync_all_repositories():
    """
    Periodic task to sync all repositories for all users.
    Runs every 6 hours by default.
    """
    db = SessionLocal()
    try:
        logger.info("Starting periodic sync of all repositories")
        
        # Get all active repositories
        repos = db.execute(
            select(Repository).where(Repository.user_id.isnot(None))
        ).scalars().all()
        
        logger.info(f"Found {len(repos)} repositories to sync")
        
        for repo in repos:
            # Create sync logs for clone and metadata
            sync_log_clone = SyncLog(
                user_id=repo.user_id,
                repository_id=repo.id,
                sync_type="clone",
                status=SyncStatus.PENDING
            )
            db.add(sync_log_clone)
            
            sync_log_metadata = SyncLog(
                user_id=repo.user_id,
                repository_id=repo.id,
                sync_type="metadata",
                status=SyncStatus.PENDING
            )
            db.add(sync_log_metadata)
        
        db.commit()
        
        # Queue sync tasks
        for repo in repos:
            sync_repository_clone.delay(repo.id, repo.user_id, repo.id)
            sync_repository_metadata.delay(repo.id, repo.user_id, repo.id)
        
        logger.info(f"Queued sync tasks for {len(repos)} repositories")
        
    except Exception as e:
        logger.error(f"Error in sync_all_repositories: {str(e)}")
    
    finally:
        db.close()

@shared_task
def cleanup_old_sync_logs():
    """
    Periodic task to clean up old sync logs.
    Keeps logs from the last 30 days.
    """
    db = SessionLocal()
    try:
        logger.info("Cleaning up old sync logs")
        
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        # Delete old sync logs
        old_logs = db.execute(
            select(SyncLog).where(SyncLog.started_at < cutoff_date)
        ).scalars().all()
        
        for log in old_logs:
            db.delete(log)
        
        db.commit()
        logger.info(f"Deleted {len(old_logs)} old sync logs")
        
    except Exception as e:
        logger.error(f"Error in cleanup_old_sync_logs: {str(e)}")
    
    finally:
        db.close()

async def fetch_paginated(client, url: str, headers: dict, per_page: int = 100):
    """
    Fetch paginated GitHub API results.
    """
    results = []
    page = 1
    
    while True:
        response = await client.get(
            f"{url}{'&' if '?' in url else '?'}page={page}&per_page={per_page}",
            headers=headers
        )
        
        if response.status_code != 200:
            logger.error(f"Error fetching {url}: {response.status_code}")
            break
        
        data = response.json()
        if not data:
            break
        
        results.extend(data)
        page += 1
    
    return results
