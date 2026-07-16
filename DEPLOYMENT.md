# Deployment Guide - GitHub Backup System on Render

This guide walks you through deploying the GitHub Backup System to Render.

## Prerequisites

1. **Render Account** - Sign up at [render.com](https://render.com)
2. **GitHub Account** - For OAuth integration
3. **GitHub Repository** - Push the code to GitHub
4. **GitHub OAuth App** - Create one for authentication

## Step 1: Create GitHub OAuth Application

1. Go to GitHub Settings → Developer settings → OAuth Apps
2. Click "New OAuth App"
3. Fill in the details:
   - **Application name**: GitHub Backup
   - **Homepage URL**: `https://github-backup-frontend.onrender.com` (update with your Render domain)
   - **Authorization callback URL**: `https://github-backup-backend.onrender.com/api/auth/callback`
4. Copy the **Client ID** and **Client Secret**

## Step 2: Push Code to GitHub

```bash
cd /home/ubuntu/github-clone-backup
git init
git add .
git commit -m "Initial commit: GitHub backup system"
git branch -M main
git remote add origin https://github.com/yourusername/github-clone-backup.git
git push -u origin main
```

## Step 3: Deploy on Render

### Option A: Using render.yaml (Recommended)

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New" → "Blueprint"
3. Connect your GitHub repository
4. Select the repository and branch
5. Render will automatically detect `render.yaml`
6. Set the required environment variables:
   - `GITHUB_CLIENT_ID` - From GitHub OAuth app
   - `GITHUB_CLIENT_SECRET` - From GitHub OAuth app
   - `JWT_SECRET` - Generate a random string (use `openssl rand -hex 32`)
7. Click "Deploy"

### Option B: Manual Deployment

#### 1. Create PostgreSQL Database

1. Go to Render Dashboard → Databases
2. Click "New" → "PostgreSQL"
3. Fill in details:
   - **Name**: `github-backup-db`
   - **Database**: `github_backup`
   - **User**: `github_backup`
   - **Region**: Choose closest to you
4. Click "Create Database"
5. Copy the connection string

#### 2. Create Redis Instance

1. Go to Render Dashboard → Redis
2. Click "New" → "Redis"
3. Fill in details:
   - **Name**: `github-backup-redis`
   - **Region**: Same as database
4. Click "Create Redis"
5. Copy the connection string

#### 3. Deploy Backend Service

1. Go to Render Dashboard → Web Services
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Fill in details:
   - **Name**: `github-backup-backend`
   - **Runtime**: `Docker`
   - **Build Command**: Leave empty (uses Dockerfile)
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port 8000`
5. Set Environment Variables:
   ```
   ENV=production
   DATABASE_URL=<postgres_connection_string>
   REDIS_URL=<redis_connection_string>
   GITHUB_CLIENT_ID=<your_client_id>
   GITHUB_CLIENT_SECRET=<your_client_secret>
   GITHUB_REDIRECT_URI=https://github-backup-backend.onrender.com/api/auth/callback
   JWT_SECRET=<generate_random_string>
   CORS_ORIGINS=https://github-backup-frontend.onrender.com
   GIT_MIRROR_PATH=/tmp/github_mirrors
   ```
6. Add Disk:
   - **Name**: `github-mirrors`
   - **Mount Path**: `/tmp/github_mirrors`
   - **Size**: 50 GB
7. Click "Create Web Service"

#### 4. Deploy Celery Worker

1. Go to Render Dashboard → Background Workers
2. Click "New" → "Background Worker"
3. Connect your GitHub repository
4. Fill in details:
   - **Name**: `github-backup-worker`
   - **Runtime**: `Docker`
   - **Start Command**: `celery -A celery_config worker --loglevel=info --concurrency=2`
5. Set same environment variables as backend
6. Add Disk (same as backend)
7. Click "Create Background Worker"

#### 5. Deploy Celery Beat

1. Go to Render Dashboard → Background Workers
2. Click "New" → "Background Worker"
3. Fill in details:
   - **Name**: `github-backup-beat`
   - **Runtime**: `Docker`
   - **Start Command**: `celery -A celery_config beat --loglevel=info`
4. Set same environment variables as backend
5. Click "Create Background Worker"

#### 6. Deploy Frontend Service

1. Go to Render Dashboard → Web Services
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Fill in details:
   - **Name**: `github-backup-frontend`
   - **Runtime**: `Docker`
   - **Build Command**: Leave empty (uses Dockerfile)
   - **Start Command**: `serve -s dist -l 3000`
5. Set Environment Variables:
   ```
   VITE_API_URL=https://github-backup-backend.onrender.com/api
   ```
6. Click "Create Web Service"

## Step 4: Verify Deployment

1. Wait for all services to deploy (green checkmarks)
2. Visit `https://github-backup-frontend.onrender.com`
3. Click "Sign in with GitHub"
4. Authorize the application
5. Check the dashboard for your repositories

## Step 5: Configure Recurring Syncs

The Celery Beat scheduler will automatically trigger syncs every 6 hours. To verify:

1. Go to the backend service logs
2. Look for messages like `Scheduled sync_all_repositories`
3. Check sync logs in the dashboard

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `ENV` | Environment mode | `production` |
| `DATABASE_URL` | PostgreSQL connection | `postgresql://user:pass@host:5432/db` |
| `REDIS_URL` | Redis connection | `redis://host:6379/0` |
| `GITHUB_CLIENT_ID` | GitHub OAuth Client ID | From GitHub app settings |
| `GITHUB_CLIENT_SECRET` | GitHub OAuth Client Secret | From GitHub app settings |
| `GITHUB_REDIRECT_URI` | OAuth callback URL | `https://backend.onrender.com/api/auth/callback` |
| `JWT_SECRET` | Secret for JWT signing | Random 32-char string |
| `CORS_ORIGINS` | Allowed frontend origins | `https://frontend.onrender.com` |
| `GIT_MIRROR_PATH` | Path for git mirrors | `/tmp/github_mirrors` |
| `DEFAULT_SYNC_INTERVAL_HOURS` | Sync interval | `6` |
| `MAX_CONCURRENT_SYNCS` | Max parallel syncs | `3` |

## Troubleshooting

### Backend not connecting to database
- Verify `DATABASE_URL` is correct
- Check database is in same region
- Ensure IP allowlist includes Render IPs

### Celery tasks not running
- Check Redis connection string
- Verify Celery worker is deployed
- Check worker logs for errors

### Frontend can't reach backend
- Verify `VITE_API_URL` is set correctly
- Check CORS_ORIGINS includes frontend domain
- Ensure backend service is running

### Git clone failing
- Verify disk has enough space
- Check GitHub token has `repo` scope
- Ensure network connectivity

## Monitoring

### View Logs

```bash
# Backend logs
render logs github-backup-backend

# Worker logs
render logs github-backup-worker

# Beat logs
render logs github-backup-beat

# Frontend logs
render logs github-backup-frontend
```

### Database Queries

Connect to PostgreSQL via Render dashboard to inspect data:

```sql
-- Check sync logs
SELECT * FROM sync_logs ORDER BY started_at DESC LIMIT 10;

-- Check repositories
SELECT id, name, sync_status, synced_at FROM repositories;

-- Check issues count
SELECT repository_id, COUNT(*) as issue_count FROM issues GROUP BY repository_id;
```

## Scaling

### Increase Worker Concurrency

1. Go to Celery Worker settings
2. Update start command: `celery -A celery_config worker --loglevel=info --concurrency=4`
3. Redeploy

### Add More Worker Instances

1. Create additional background workers with same configuration
2. They will automatically share the task queue via Redis

### Upgrade Database

1. Go to PostgreSQL database settings
2. Click "Upgrade Plan"
3. Choose new plan (data will be preserved)

## Backup & Recovery

### Backup Git Mirrors

The git mirrors are stored on Render's persistent disk. To backup:

1. Download from Render disk via SFTP (if available)
2. Or use Render's backup features

### Backup Database

1. Go to PostgreSQL database
2. Click "Backups"
3. Create manual backup
4. Download backup file

## Cost Optimization

- **Starter Plan**: ~$7/month per service
- **Database**: ~$15/month for starter PostgreSQL
- **Redis**: ~$7/month for starter Redis
- **Total**: ~$50-60/month for full stack

To reduce costs:
- Use free tier during development
- Pause services when not needed
- Use spot instances if available

## Support

For issues:
- Check Render documentation: https://render.com/docs
- Review service logs in dashboard
- Contact Render support: https://support.render.com
