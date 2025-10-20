"""Database base class and model registry."""

from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Import all models here for Alembic
from app.db.models.user import User  # noqa
from app.db.models.project import Project  # noqa
from app.db.models.task import Task, TaskComment  # noqa
from app.db.models.team import Team, TeamMember  # noqa
from app.db.models.notification import Notification  # noqa
from app.db.models.kanban import KanbanColumn, TaskActivity  # noqa
