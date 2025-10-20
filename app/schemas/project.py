"""Project Pydantic schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    """Base project schema."""
    
    name: str = Field(..., min_length=1, max_length=200, description="Project name")
    description: Optional[str] = Field(None, description="Project description")


class ProjectCreate(ProjectBase):
    """Project creation schema."""
    
    team_id: Optional[str] = Field(None, description="Team ID")


class ProjectUpdate(BaseModel):
    """Project update schema."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="Project name")
    description: Optional[str] = Field(None, description="Project description")
    team_id: Optional[str] = Field(None, description="Team ID")


class ProjectResponse(ProjectBase):
    """Project response schema."""
    
    id: str = Field(..., description="Project ID")
    owner_id: str = Field(..., description="Owner user ID")
    team_id: Optional[str] = Field(None, description="Team ID")
    is_active: bool = Field(..., description="Project active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Project list response."""
    
    projects: List[ProjectResponse] = Field(..., description="List of projects")
    total: int = Field(..., description="Total number of projects")
