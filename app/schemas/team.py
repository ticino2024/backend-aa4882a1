"""Team Pydantic schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class TeamRole(str, Enum):
    """Team member role enumeration."""
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class TeamBase(BaseModel):
    """Base team schema."""
    
    name: str = Field(..., min_length=1, max_length=200, description="Team name")
    description: Optional[str] = Field(None, description="Team description")


class TeamCreate(TeamBase):
    """Team creation schema."""
    pass


class TeamUpdate(BaseModel):
    """Team update schema."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="Team name")
    description: Optional[str] = Field(None, description="Team description")


class TeamResponse(TeamBase):
    """Team response schema."""
    
    id: str = Field(..., description="Team ID")
    is_active: bool = Field(..., description="Team active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class TeamMemberAdd(BaseModel):
    """Team member addition schema."""
    
    user_id: str = Field(..., description="User ID")
    role: TeamRole = Field(default=TeamRole.MEMBER, description="Team role")


class TeamMemberResponse(BaseModel):
    """Team member response schema."""
    
    id: str = Field(..., description="Membership ID")
    team_id: str = Field(..., description="Team ID")
    user_id: str = Field(..., description="User ID")
    role: TeamRole = Field(..., description="Team role")
    joined_at: datetime = Field(..., description="Join timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True
