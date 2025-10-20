"""Task Pydantic schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class TaskStatus(str, Enum):
    """Task status enumeration."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    """Task priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskBase(BaseModel):
    """Base task schema."""
    
    title: str = Field(..., min_length=1, max_length=300, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")


class TaskCreate(TaskBase):
    """Task creation schema."""
    
    project_id: str = Field(..., description="Project ID")
    assignee_id: Optional[str] = Field(None, description="Assignee user ID")
    kanban_column_id: Optional[str] = Field(None, description="Kanban column ID")
    due_date: Optional[datetime] = Field(None, description="Due date")


class TaskUpdate(BaseModel):
    """Task update schema."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=300, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    assignee_id: Optional[str] = Field(None, description="Assignee user ID")
    kanban_column_id: Optional[str] = Field(None, description="Kanban column ID")
    status: Optional[TaskStatus] = Field(None, description="Task status")
    priority: Optional[TaskPriority] = Field(None, description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Due date")


class TaskResponse(TaskBase):
    """Task response schema."""
    
    id: str = Field(..., description="Task ID")
    project_id: str = Field(..., description="Project ID")
    creator_id: str = Field(..., description="Creator user ID")
    assignee_id: Optional[str] = Field(None, description="Assignee user ID")
    kanban_column_id: Optional[str] = Field(None, description="Kanban column ID")
    status: TaskStatus = Field(..., description="Task status")
    due_date: Optional[datetime] = Field(None, description="Due date")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    order_index: int = Field(..., description="Order index")
    is_active: bool = Field(..., description="Task active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class TaskListResponse(BaseModel):
    """Task list response."""
    
    tasks: List[TaskResponse] = Field(..., description="List of tasks")
    total: int = Field(..., description="Total number of tasks")


class TaskCommentCreate(BaseModel):
    """Task comment creation schema."""
    
    content: str = Field(..., min_length=1, description="Comment content")


class TaskCommentResponse(BaseModel):
    """Task comment response schema."""
    
    id: str = Field(..., description="Comment ID")
    task_id: str = Field(..., description="Task ID")
    author_id: str = Field(..., description="Author user ID")
    content: str = Field(..., description="Comment content")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class TaskMoveRequest(BaseModel):
    """Task move request schema."""
    
    kanban_column_id: str = Field(..., description="Target kanban column ID")
    order_index: Optional[int] = Field(None, description="New order index")
