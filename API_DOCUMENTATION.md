# API Documentation

Comprehensive guide for the Task Management API.

## Table of Contents

1. [Authentication](#authentication)
2. [Users](#users)
3. [Projects](#projects)
4. [Tasks](#tasks)
5. [Teams](#teams)
6. [Kanban Boards](#kanban-boards)
7. [Notifications](#notifications)
8. [WebSocket](#websocket)
9. [Error Handling](#error-handling)

## Authentication

All authenticated endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <access_token>
```

### Register User

**Endpoint**: `POST /api/v1/auth/register`

**Request Body**:
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "SecurePass123"
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login

**Endpoint**: `POST /api/v1/auth/login`

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Response** (200):
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Refresh Token

**Endpoint**: `POST /api/v1/auth/refresh`

**Request Body**:
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response** (200):
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

## Users

### Get Current User

**Endpoint**: `GET /api/v1/users/me`

**Headers**: Authorization required

**Response** (200):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Update Current User

**Endpoint**: `PUT /api/v1/users/me`

**Headers**: Authorization required

**Request Body**:
```json
{
  "name": "John Smith",
  "email": "newmail@example.com"
}
```

**Response** (200): Updated user object

## Projects

### Create Project

**Endpoint**: `POST /api/v1/projects`

**Headers**: Authorization required

**Request Body**:
```json
{
  "name": "My Project",
  "description": "Project description",
  "team_id": "team-uuid" // optional
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "name": "My Project",
  "description": "Project description",
  "owner_id": "user-uuid",
  "team_id": "team-uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### List Projects

**Endpoint**: `GET /api/v1/projects?skip=0&limit=10`

**Headers**: Authorization required

**Query Parameters**:
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum records to return (default: 10, max: 100)

**Response** (200):
```json
{
  "projects": [
    {
      "id": "uuid",
      "name": "My Project",
      "description": "Project description",
      "owner_id": "user-uuid",
      "team_id": "team-uuid",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 1
}
```

### Get Project

**Endpoint**: `GET /api/v1/projects/{project_id}`

**Headers**: Authorization required

**Response** (200): Project object

### Update Project

**Endpoint**: `PUT /api/v1/projects/{project_id}`

**Headers**: Authorization required

**Request Body**:
```json
{
  "name": "Updated Project Name",
  "description": "Updated description"
}
```

**Response** (200): Updated project object

### Delete Project

**Endpoint**: `DELETE /api/v1/projects/{project_id}`

**Headers**: Authorization required

**Response** (204): No content

## Tasks

### Create Task

**Endpoint**: `POST /api/v1/tasks`

**Headers**: Authorization required

**Request Body**:
```json
{
  "title": "Task Title",
  "description": "Task description",
  "project_id": "project-uuid",
  "assignee_id": "user-uuid", // optional
  "kanban_column_id": "column-uuid", // optional
  "priority": "high", // low, medium, high, urgent
  "due_date": "2024-12-31T23:59:59Z" // optional
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "title": "Task Title",
  "description": "Task description",
  "project_id": "project-uuid",
  "creator_id": "user-uuid",
  "assignee_id": "user-uuid",
  "kanban_column_id": "column-uuid",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-12-31T23:59:59Z",
  "completed_at": null,
  "order_index": 0,
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### List Tasks

**Endpoint**: `GET /api/v1/tasks?project_id=uuid&status=todo&skip=0&limit=10`

**Headers**: Authorization required

**Query Parameters**:
- `project_id` (optional): Filter by project
- `assignee_id` (optional): Filter by assignee
- `status` (optional): Filter by status (todo, in_progress, in_review, done, cancelled)
- `skip` (optional): Number of records to skip
- `limit` (optional): Maximum records to return

**Response** (200):
```json
{
  "tasks": [...],
  "total": 10
}
```

### Update Task

**Endpoint**: `PUT /api/v1/tasks/{task_id}`

**Headers**: Authorization required

**Request Body**:
```json
{
  "title": "Updated Title",
  "status": "in_progress",
  "priority": "urgent",
  "assignee_id": "user-uuid"
}
```

**Response** (200): Updated task object

### Add Comment

**Endpoint**: `POST /api/v1/tasks/{task_id}/comments`

**Headers**: Authorization required

**Request Body**:
```json
{
  "content": "This is a comment"
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "task_id": "task-uuid",
  "author_id": "user-uuid",
  "content": "This is a comment",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Move Task

**Endpoint**: `POST /api/v1/tasks/{task_id}/move`

**Headers**: Authorization required

**Request Body**:
```json
{
  "kanban_column_id": "column-uuid",
  "order_index": 0 // optional
}
```

**Response** (200): Updated task object

## Teams

### Create Team

**Endpoint**: `POST /api/v1/teams`

**Headers**: Authorization required

**Request Body**:
```json
{
  "name": "My Team",
  "description": "Team description"
}
```

**Response** (201): Team object

### Add Team Member

**Endpoint**: `POST /api/v1/teams/{team_id}/members`

**Headers**: Authorization required

**Request Body**:
```json
{
  "user_id": "user-uuid",
  "role": "member" // owner, admin, member, viewer
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "team_id": "team-uuid",
  "user_id": "user-uuid",
  "role": "member",
  "joined_at": "2024-01-01T00:00:00Z"
}
```

## Kanban Boards

### Create Column

**Endpoint**: `POST /api/v1/kanban/columns`

**Headers**: Authorization required

**Request Body**:
```json
{
  "project_id": "project-uuid",
  "name": "To Do",
  "order_index": 0 // optional
}
```

**Response** (201): Column object

### Get Board

**Endpoint**: `GET /api/v1/kanban/projects/{project_id}/board`

**Headers**: Authorization required

**Response** (200):
```json
{
  "project_id": "project-uuid",
  "columns": [
    {
      "id": "uuid",
      "project_id": "project-uuid",
      "name": "To Do",
      "order_index": 0,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

## Notifications

### List Notifications

**Endpoint**: `GET /api/v1/notifications?unread_only=false&skip=0&limit=10`

**Headers**: Authorization required

**Query Parameters**:
- `unread_only` (optional): Show only unread (default: false)
- `skip` (optional): Number to skip
- `limit` (optional): Maximum to return

**Response** (200):
```json
{
  "notifications": [...],
  "unread_count": 5,
  "total": 20
}
```

### Mark as Read

**Endpoint**: `PUT /api/v1/notifications/{notification_id}/read`

**Headers**: Authorization required

**Response** (200): Updated notification object

## WebSocket

### Connect to Project Updates

**Endpoint**: `WS /api/v1/ws/projects/{project_id}?token=<access_token>`

**Connection**:
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/projects/{project_id}?token=' + accessToken);

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};

// Send message
ws.send(JSON.stringify({
  type: 'task_update',
  task_id: 'uuid',
  data: {...}
}));
```

**Message Format**:
```json
{
  "type": "update",
  "user_id": "user-uuid",
  "data": {
    "type": "task_update",
    "task_id": "uuid",
    "data": {...}
  }
}
```

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "detail": "Error message",
  "error_code": "ERROR_CODE", // optional
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Common HTTP Status Codes

- `200 OK`: Successful request
- `201 Created`: Resource created successfully
- `204 No Content`: Successful deletion
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict (e.g., duplicate email)
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

### Validation Errors

Validation errors return 422 with detailed field-level errors:

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```
