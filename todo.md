# GitHub Clone & Backup System - Project TODO

## Phase 1: Database Schema & ORM Setup
- [x] Design and implement SQLAlchemy models for users, repositories, issues, pull_requests, and sync_logs
- [x] Add JSONB fields to store full GitHub API payloads (issues, PRs, comments)
- [ ] Create database migrations using Alembic
- [x] Set up PostgreSQL connection with SQLAlchemy engine
- [ ] Write unit tests for database models and queries

## Phase 2: GitHub OAuth Integration
- [x] Implement GitHub OAuth 2.0 authentication flow
- [x] Store GitHub access tokens securely in database
- [x] Create user profile endpoints (fetch GitHub user info)
- [x] Build OAuth callback handler and session management
- [ ] Write tests for OAuth flow and token refresh

## Phase 3: Repository Listing Dashboard
- [ ] Fetch user's repositories from GitHub API
- [ ] Store repository metadata in PostgreSQL
- [x] Build React dashboard component matching GitHub's home page layout
- [x] Implement dark header with GitHub logo and navigation
- [x] Create repository cards with stars, language, and description
- [ ] Add contribution graph visualization (green squares)
- [ ] Implement search and filter functionality for repositories
- [ ] Write component tests for dashboard UI

## Phase 4: Repository Detail Page
- [x] Create file tree browser component (match GitHub's file explorer)
- [x] Implement README rendering with markdown support
- [x] Build branches and tags listing
- [x] Create commit history view with pagination
- [ ] Add code syntax highlighting
- [ ] Write tests for repository detail components

## Phase 5: Issues & Pull Requests Pages
- [x] Build issues listing page with GitHub UI styling
- [x] Implement PR listing page
- [x] Add filtering by state (open/closed), labels, assignees
- [ ] Create issue/PR detail view with comments
- [ ] Implement pagination for large lists
- [ ] Write tests for issues/PR components

## Phase 6: Background Sync Worker (Celery + Redis)
- [x] Set up Redis connection and Celery configuration
- [x] Implement git clone --mirror task using GitPython
- [x] Create metadata sync task (fetch issues, PRs, comments via GitHub API)
- [x] Build error handling and retry logic
- [x] Implement task status tracking and logging
- [ ] Write tests for worker tasks

## Phase 7: Sync Status Dashboard
- [ ] Create sync status monitoring UI
- [ ] Display last sync time per repository
- [ ] Show sync logs with success/failure history
- [ ] Implement manual sync trigger button
- [ ] Add real-time sync status updates (WebSocket or polling)
- [ ] Write tests for status dashboard

## Phase 8: Recurring Sync Schedule
- [ ] Configure Celery Beat for recurring tasks
- [ ] Set up 6-hour sync schedule for all repositories
- [ ] Implement schedule management UI (enable/disable/adjust frequency)
- [ ] Add sync history tracking
- [ ] Write tests for scheduler

## Phase 9: Render Deployment
- [ ] Create Dockerfile for FastAPI backend
- [ ] Configure persistent disk for Git object storage
- [ ] Set up environment variables for Render
- [ ] Create render.yaml deployment configuration
- [ ] Test deployment pipeline locally

## Phase 10: Final Testing & Optimization
- [ ] End-to-end testing of complete workflow
- [ ] Performance optimization for large repositories
- [ ] Security audit (token handling, API rate limiting)
- [ ] UI/UX refinement and polish
- [ ] Documentation and deployment guide

## UI Components to Build (GitHub UI Replication)
- [ ] Dark header with GitHub logo and user menu
- [ ] Sidebar navigation (Repositories, Issues, Pull Requests, Settings)
- [ ] Repository cards with metadata
- [ ] Contribution graph widget
- [ ] File tree explorer
- [ ] Code viewer with syntax highlighting
- [ ] Issue/PR list with filters
- [ ] Sync status indicator
- [ ] Loading skeletons and empty states

## Backend API Endpoints
- [ ] POST /api/auth/github - GitHub OAuth callback
- [ ] GET /api/auth/me - Current user info
- [ ] GET /api/repositories - List user's repositories
- [ ] GET /api/repositories/:id - Repository details
- [ ] GET /api/repositories/:id/files - File tree
- [ ] GET /api/repositories/:id/commits - Commit history
- [ ] GET /api/repositories/:id/issues - Issues list
- [ ] GET /api/repositories/:id/prs - Pull requests list
- [ ] GET /api/sync-status - Sync status for all repos
- [ ] POST /api/sync/:id - Trigger manual sync
- [ ] GET /api/sync-logs - Sync history

## Database Tables (SQLAlchemy Models)
- [ ] users (id, github_id, github_username, email, access_token, refresh_token, created_at, updated_at)
- [ ] repositories (id, user_id, github_id, name, description, url, language, stars, synced_at, sync_status, raw_data JSONB)
- [ ] issues (id, repo_id, github_id, title, body, state, author, created_at, updated_at, raw_data JSONB)
- [ ] pull_requests (id, repo_id, github_id, title, body, state, author, created_at, updated_at, raw_data JSONB)
- [ ] comments (id, issue_id, pr_id, author, body, created_at, raw_data JSONB)
- [ ] sync_logs (id, repo_id, sync_type, status, message, started_at, completed_at)

## Known Constraints
- Use SQLAlchemy ORM exclusively (no raw PostgreSQL)
- Use SQLAlchemy JSON column type for flexible payloads
- Git clone --mirror for full history preservation
- Celery + Redis for background jobs
- FastAPI for REST API
- React + Tailwind + Lucide for frontend
- Render deployment with persistent disk
- 6-hour recurring sync schedule
