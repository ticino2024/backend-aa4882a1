# Task Management API

A comprehensive FastAPI backend application for task management with real-time collaboration features.

## Features

- **User Authentication & Authorization**: JWT-based authentication with secure password hashing
- **Project Management**: Create and manage projects with team collaboration
- **Task Management**: Full CRUD operations for tasks with assignments, deadlines, and priorities
- **Kanban Boards**: Visual task organization with customizable columns
- **Team Collaboration**: Team creation, member management, and role-based access control
- **Real-time Updates**: WebSocket support for live collaboration
- **Notifications**: User notifications for task updates and assignments
- **Activity Tracking**: Comprehensive task activity logging
- **RESTful API**: Well-designed REST endpoints following best practices
- **Comprehensive Documentation**: Auto-generated OpenAPI/Swagger documentation

## Tech Stack

- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL with AsyncPG
- **ORM**: SQLAlchemy 2.0 (async)
- **Authentication**: JWT (PyJWT)
- **Password Hashing**: Bcrypt
- **Validation**: Pydantic v2
- **Migrations**: Alembic
- **Caching**: Redis (optional)
- **Testing**: Pytest with asyncio support
- **Containerization**: Docker & Docker Compose

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+ (optional, for caching)
- Docker & Docker Compose (for containerized deployment)

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd task-management-api
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Local Development

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start PostgreSQL and Redis**
   ```bash
   # Using Docker
   docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=taskmanager postgres:15
   docker run -d -p 6379:6379 redis:7-alpine
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

### Interactive Documentation

Once the application is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### API Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh access token

#### Users
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update current user
- `GET /api/v1/users/{user_id}` - Get user by ID

#### Projects
- `POST /api/v1/projects` - Create project
- `GET /api/v1/projects` - List projects
- `GET /api/v1/projects/{project_id}` - Get project
- `PUT /api/v1/projects/{project_id}` - Update project
- `DELETE /api/v1/projects/{project_id}` - Delete project

#### Tasks
- `POST /api/v1/tasks` - Create task
- `GET /api/v1/tasks` - List tasks
- `GET /api/v1/tasks/{task_id}` - Get task
- `PUT /api/v1/tasks/{task_id}` - Update task
- `DELETE /api/v1/tasks/{task_id}` - Delete task
- `POST /api/v1/tasks/{task_id}/comments` - Add comment
- `GET /api/v1/tasks/{task_id}/comments` - Get comments
- `POST /api/v1/tasks/{task_id}/move` - Move task

#### Teams
- `POST /api/v1/teams` - Create team
- `GET /api/v1/teams` - List teams
- `GET /api/v1/teams/{team_id}` - Get team
- `PUT /api/v1/teams/{team_id}` - Update team
- `DELETE /api/v1/teams/{team_id}` - Delete team
- `POST /api/v1/teams/{team_id}/members` - Add member
- `GET /api/v1/teams/{team_id}/members` - List members
- `DELETE /api/v1/teams/{team_id}/members/{user_id}` - Remove member

#### Kanban
- `POST /api/v1/kanban/columns` - Create column
- `GET /api/v1/kanban/projects/{project_id}/board` - Get board
- `PUT /api/v1/kanban/columns/{column_id}` - Update column
- `DELETE /api/v1/kanban/columns/{column_id}` - Delete column

#### Notifications
- `GET /api/v1/notifications` - List notifications
- `GET /api/v1/notifications/{notification_id}` - Get notification
- `PUT /api/v1/notifications/{notification_id}/read` - Mark as read
- `PUT /api/v1/notifications/mark-all-read` - Mark all as read
- `DELETE /api/v1/notifications/{notification_id}` - Delete notification

#### WebSocket
- `WS /api/v1/ws/projects/{project_id}` - Real-time project updates

## Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migration
```bash
alembic downgrade -1
```

### Show current revision
```bash
alembic current
```

## Testing

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/test_auth.py
```

### Run tests in parallel
```bash
pytest -n auto
```

## Project Structure

```
.
├── app/
│   ├── api/
│   │   ├── deps.py              # Shared dependencies
│   │   └── routes/
│   │       └── v1/              # API v1 routes
│   │           ├── auth.py
│   │           ├── users.py
│   │           ├── projects.py
│   │           ├── tasks.py
│   │           ├── teams.py
│   │           ├── notifications.py
│   │           ├── kanban.py
│   │           └── websocket.py
│   ├── core/
│   │   └── config.py            # Configuration
│   ├── db/
│   │   ├── base.py              # Database base
│   │   ├── session.py           # Database session
│   │   └── models/              # SQLAlchemy models
│   ├── schemas/                 # Pydantic schemas
│   ├── utils/                   # Utility functions
│   └── main.py                  # Application entry point
├── tests/                       # Test suite
├── alembic/                     # Database migrations
├── docker-compose.yml           # Docker Compose config
├── Dockerfile                   # Docker config
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Configuration

Configuration is managed through environment variables. See `.env.example` for all available options.

### Key Configuration Options

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key (change in production!)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration (default: 30)
- `ALLOWED_ORIGINS`: CORS allowed origins
- `REDIS_URL`: Redis connection string
- `DEBUG`: Debug mode (default: False)

## Security

- JWT-based authentication
- Bcrypt password hashing
- CORS protection
- Security headers (X-Frame-Options, X-Content-Type-Options, etc.)
- Input validation with Pydantic
- SQL injection protection (parameterized queries)
- Rate limiting (optional with Redis)

## Deployment

### Production Considerations

1. **Environment Variables**: Set secure values for `SECRET_KEY` and other sensitive configuration
2. **Database**: Use managed PostgreSQL service (AWS RDS, Google Cloud SQL, etc.)
3. **HTTPS**: Always use HTTPS in production
4. **Monitoring**: Set up logging and monitoring
5. **Backups**: Configure automated database backups
6. **Scaling**: Use load balancer for horizontal scaling

### Docker Deployment

```bash
# Build image
docker build -t task-management-api .

# Run container
docker run -d -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://... \
  -e SECRET_KEY=your-secret-key \
  task-management-api
```

### Kubernetes Deployment

Example Kubernetes manifests are available in the `k8s/` directory (to be added).

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues, questions, or contributions, please open an issue on GitHub.

## Roadmap

- [ ] Email notifications
- [ ] File attachments
- [ ] Task templates
- [ ] Time tracking
- [ ] Reports and analytics
- [ ] Mobile app API enhancements
- [ ] OAuth2 integration
- [ ] Advanced search and filtering
