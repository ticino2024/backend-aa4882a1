# Quick Start Guide

Get up and running with the Task Management API in under 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- Or: Python 3.11+, PostgreSQL, and Redis

## Option 1: Docker (Recommended)

### 1. Clone and Start

```bash
git clone <repository-url>
cd task-management-api
cp .env.example .env
docker-compose up -d
```

### 2. Access the API

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/api/v1/health

### 3. Create Your First User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass123"
  }'
```

### 4. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123"
  }'
```

Save the `access_token` from the response!

### 5. Create a Project

```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "My First Project",
    "description": "Getting started with task management"
  }'
```

### 6. Create a Task

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "My First Task",
    "description": "Complete the quick start guide",
    "project_id": "PROJECT_ID_FROM_STEP_5",
    "priority": "high"
  }'
```

## Option 2: Local Development

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Services

```bash
# PostgreSQL
docker run -d -p 5432:5432 \
  -e POSTGRES_USER=taskmanager \
  -e POSTGRES_PASSWORD=taskmanager \
  -e POSTGRES_DB=taskmanager \
  postgres:15

# Redis
docker run -d -p 6379:6379 redis:7-alpine
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env if needed
```

### 4. Run Migrations

```bash
alembic upgrade head
```

### 5. Start API

```bash
uvicorn app.main:app --reload
```

### 6. Test the API

Visit http://localhost:8000/docs to explore the interactive API documentation!

## Next Steps

1. **Explore the API**: Use the Swagger UI at `/docs`
2. **Read the Docs**: Check out `API_DOCUMENTATION.md`
3. **Run Tests**: `pytest`
4. **Create Teams**: Add team members and collaborate
5. **Try WebSockets**: Connect to real-time updates

## Common Commands

```bash
# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Run tests
pytest

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## Troubleshooting

### Port Already in Use

```bash
# Change ports in docker-compose.yml
ports:
  - "8001:8000"  # Change 8000 to 8001
```

### Database Connection Error

```bash
# Check database is running
docker-compose ps

# Restart services
docker-compose restart db api
```

### Migration Issues

```bash
# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
alembic upgrade head
```

## Getting Help

- **API Docs**: http://localhost:8000/docs
- **GitHub Issues**: Report bugs or request features
- **Contributing**: See `CONTRIBUTING.md`

Happy coding! 🚀
