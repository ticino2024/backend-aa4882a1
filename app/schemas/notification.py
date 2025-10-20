"""Notification Pydantic schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class NotificationType(str, Enum):
    """Notification type enumeration."""
    TASK_ASSIGNED = "task_assigned"
    TASK_UPDATED = "task_updated"
    TASK_COMPLETED = "task_completed"
    COMMENT_ADDED = "comment_added"
    MENTION = "mention"
    DEADLINE_APPROACHING = "deadline_approaching"
    PROJECT_INVITE = "project_invite"
    TEAM_INVITE = "team_invite"


class NotificationResponse(BaseModel):
    """Notification response schema."""
    
    id: str = Field(..., description="Notification ID")
    user_id: str = Field(..., description="User ID")
    type: NotificationType = Field(..., description="Notification type")
    title: str = Field(..., description="Notification title")
    message: str = Field(..., description="Notification message")
    link: Optional[str] = Field(None, description="Related link")
    is_read: bool = Field(..., description="Read status")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class NotificationListResponse(BaseModel):
    """Notification list response."""
    
    notifications: List[NotificationResponse] = Field(..., description="List of notifications")
    unread_count: int = Field(..., description="Number of unread notifications")
    total: int = Field(..., description="Total number of notifications")
