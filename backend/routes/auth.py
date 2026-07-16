"""
Authentication routes for GitHub OAuth integration.
Handles login, token refresh, and user profile retrieval.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime, timedelta
import jwt
import httpx
import os

from database import get_db
from models import User
from config import settings
from schemas import UserResponse, TokenResponse

router = APIRouter()

@router.get("/github/login")
async def github_login():
    """
    Redirect user to GitHub OAuth authorization page.
    Returns the authorization URL for frontend redirect.
    """
    github_auth_url = (
        f"https://github.com/login/oauth/authorize?"
        f"client_id={settings.github_client_id}&"
        f"redirect_uri={settings.github_redirect_uri}&"
        f"scope=repo,user,gist&"
        f"allow_signup=true"
    )
    return {"url": github_auth_url}

@router.get("/github/callback")
async def github_callback(
    code: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    GitHub OAuth callback handler.
    Exchanges authorization code for access token and creates/updates user.
    """
    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Authorization code not provided"
        )
    
    try:
        # Exchange code for access token
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "code": code,
                    "redirect_uri": settings.github_redirect_uri,
                }
            )
            
            if token_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Failed to exchange authorization code"
                )
            
            token_data = token_response.json()
            access_token = token_data.get("access_token")
            
            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="No access token in response"
                )
            
            # Fetch user info from GitHub
            user_response = await client.get(
                "https://api.github.com/user",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if user_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Failed to fetch user info from GitHub"
                )
            
            github_user = user_response.json()
        
        # Create or update user in database
        stmt = select(User).where(User.github_id == github_user["id"])
        existing_user = db.execute(stmt).scalars().first()
        
        if existing_user:
            # Update existing user
            existing_user.access_token = access_token
            existing_user.updated_at = datetime.utcnow()
            existing_user.last_synced_at = datetime.utcnow()
            db.commit()
            user = existing_user
        else:
            # Create new user
            user = User(
                github_id=github_user["id"],
                github_username=github_user["login"],
                email=github_user.get("email"),
                name=github_user.get("name"),
                avatar_url=github_user.get("avatar_url"),
                access_token=access_token,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                last_synced_at=datetime.utcnow()
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        
        # Generate JWT token
        jwt_token = create_jwt_token(user.id)
        
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "user": UserResponse.from_orm(user)
        }
    
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"GitHub API error: {str(e)}"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Get current authenticated user profile."""
    return UserResponse.from_orm(current_user)

@router.post("/logout")
async def logout():
    """Logout endpoint (client-side token deletion)."""
    return {"message": "Logged out successfully"}

@router.post("/refresh-token", response_model=TokenResponse)
async def refresh_token(
    current_user: User = Depends(get_current_user_from_token)
):
    """Refresh JWT token."""
    new_token = create_jwt_token(current_user.id)
    return {
        "access_token": new_token,
        "token_type": "bearer"
    }

def create_jwt_token(user_id: int) -> str:
    """Create JWT token for user."""
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours),
        "iat": datetime.utcnow()
    }
    token = jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm
    )
    return token

def get_current_user_from_token(
    token: str = Depends(get_token_from_header),
    db: Session = Depends(get_db)
) -> User:
    """Extract and validate JWT token, return current user."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )
        user_id = int(payload.get("sub"))
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    stmt = select(User).where(User.id == user_id)
    user = db.execute(stmt).scalars().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user

def get_token_from_header(authorization: str = None) -> str:
    """Extract token from Authorization header."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    return parts[1]
