"""API v1 routes."""

from fastapi import APIRouter
from app.api.routes.v1 import (
    health,
    auth,
    users,
    projects,
    tasks,
    teams,
    notifications,
    kanban,
    websocket,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(teams.router, prefix="/teams", tags=["Teams"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(kanban.router, prefix="/kanban", tags=["Kanban"])
api_router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])
