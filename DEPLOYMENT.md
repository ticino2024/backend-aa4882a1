# Deployment Guide

This guide covers different deployment strategies for the Task Management API.

## Table of Contents

1. [Environment Setup](#environment-setup)
2. [Docker Deployment](#docker-deployment)
3. [Production Best Practices](#production-best-practices)
4. [Monitoring and Logging](#monitoring-and-logging)
5. [Backup and Recovery](#backup-and-recovery)

## Environment Setup

### Required Environment Variables

```bash
# Application
APP_NAME="Task Management API"
DEBUG=False

# Database (Production)
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# Security
SECRET_KEY=<generate-strong-random-key>
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://redis-host:6379/0

# CORS
ALLOWED_ORIGINS=https://yourdomain.com,https://app.yourdomain.com

# Logging
LOG_LEVEL=INFO
```

### Generate Secret Key

```python
import secrets
print(secrets.token_urlsafe(32))
```

## Docker Deployment

### Build and Run

```bash
# Build image
docker build -t task-management-api:latest .

# Run container
docker run -d \
  --name task-api \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://... \
  -e SECRET_KEY=your-secret-key \
  -e REDIS_URL=redis://redis:6379/0 \
  task-management-api:latest
```

### Docker Compose Production

```yaml
version: '3.8'

services:
  api:
    image: task-management-api:latest
    restart: always
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - SECRET_KEY=${SECRET_KEY}
      - REDIS_URL=${REDIS_URL}
    depends_on:
      - db
      - redis
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  db:
    image: postgres:15-alpine
    restart: always
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    restart: always
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

## Production Best Practices

### 1. Security

- **HTTPS Only**: Always use HTTPS in production
- **Secret Management**: Use environment variables or secrets management service
- **Database Security**: Use strong passwords and restrict access
- **Rate Limiting**: Enable rate limiting with Redis
- **Input Validation**: Already implemented with Pydantic

### 2. Performance

```python
# Gunicorn with Uvicorn workers (recommended)
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

### 3. Database

- Use connection pooling (already configured)
- Run migrations before deployment
- Regular backups
- Monitor database performance

### 4. Nginx Reverse Proxy

```nginx
upstream api {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/v1/ws/ {
        proxy_pass http://api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

## Monitoring and Logging

### Application Logging

```python
# Already configured in app/main.py
# Logs are output to stdout/stderr
```

### Health Checks

```bash
# Application health
curl http://localhost:8000/api/v1/health

# Database health
curl http://localhost:8000/api/v1/health/db
```

### Metrics (Optional)

Consider adding:
- Prometheus metrics
- Application Performance Monitoring (APM)
- Error tracking (Sentry)

## Backup and Recovery

### Database Backup

```bash
# Backup
docker exec taskmanager_db pg_dump -U taskmanager taskmanager > backup.sql

# Restore
docker exec -i taskmanager_db psql -U taskmanager taskmanager < backup.sql
```

### Automated Backups

```bash
# Cron job for daily backups
0 2 * * * /path/to/backup-script.sh
```

### Backup Script Example

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
BACKUP_FILE="$BACKUP_DIR/db_backup_$DATE.sql"

docker exec taskmanager_db pg_dump -U taskmanager taskmanager > $BACKUP_FILE
gzip $BACKUP_FILE

# Keep only last 7 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete
```

## Scaling

### Horizontal Scaling

1. Run multiple API instances
2. Use load balancer (Nginx, HAProxy, AWS ALB)
3. Use Redis for shared cache
4. Database connection pooling

### Vertical Scaling

- Increase container resources
- Optimize database queries
- Enable caching

## Troubleshooting

### Check Logs

```bash
# Docker logs
docker logs taskmanager_api

# Follow logs
docker logs -f taskmanager_api
```

### Database Connection Issues

```bash
# Check database connectivity
docker exec taskmanager_api python -c "from app.db.session import engine; import asyncio; asyncio.run(engine.connect())"
```

### Performance Issues

- Check database query performance
- Monitor memory usage
- Enable caching
- Review logs for errors

## Zero-Downtime Deployment

```bash
# 1. Pull new image
docker pull task-management-api:latest

# 2. Run new container
docker run -d --name task-api-new ...

# 3. Wait for health check
sleep 10

# 4. Update load balancer

# 5. Stop old container
docker stop task-api

# 6. Rename containers
docker rename task-api task-api-old
docker rename task-api-new task-api
```
