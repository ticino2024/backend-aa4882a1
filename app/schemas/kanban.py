"""Kanban Pydantic schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class KanbanColumnBase(BaseModel):
    """Base kanban column schema."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Column name")


class KanbanColumnCreate(KanbanColumnBase):
    """Kanban column creation schema."""
    
    project_id: str = Field(..., description="Project ID")
    order_index: Optional[int] = Field(None, description="Order index")


class KanbanColumnUpdate(BaseModel):
    """Kanban column update schema."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Column name")
    order_index: Optional[int] = Field(None, description="Order index")


class KanbanColumnResponse(KanbanColumnBase):
    """Kanban column response schema."""
    
    id: str = Field(..., description="Column ID")
    project_id: str = Field(..., description="Project ID")
    order_index: int = Field(..., description="Order index")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class KanbanBoardResponse(BaseModel):
    """Kanban board response schema."""
    
    project_id: str = Field(..., description="Project ID")
    columns: List[KanbanColumnResponse] = Field(..., description="List of columns")
