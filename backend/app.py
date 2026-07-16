"""
GitHub Clone & Backup - FastAPI Backend
Main application entry point with database initialization and route registration.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import database and models
from database import init_db, engine
from models import Base

# Import routers
from routes import auth, repositories, issues, prs, sync

# Create FastAPI app
app = FastAPI(
    title="GitHub Clone & Backup API",
    description="Backend API for GitHub repository backup and mirroring",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
)

# Initialize database
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    print("✓ Database initialized")

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(repositories.router, prefix="/api/repositories", tags=["repositories"])
app.include_router(issues.router, prefix="/api/issues", tags=["issues"])
app.include_router(prs.router, prefix="/api/pull-requests", tags=["pull-requests"])
app.include_router(sync.router, prefix="/api/sync", tags=["sync"])

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "github-clone-backup-api"}

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "GitHub Clone & Backup API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("ENV", "development") == "development"
    )
