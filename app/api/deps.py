"""Shared API dependencies."""

from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.project import Project
from app.db.models.task import Task
from app.db.models.team import Team, TeamMember
from app.utils.dependencies import get_current_active_user


async def get_project_or_404(
    project_id: str,
    db: AsyncSession = Depends(get_db)
) -> Project:
    """Get project by ID or raise 404."""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.is_active == True)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project


async def get_task_or_404(
    task_id: str,
    db: AsyncSession = Depends(get_db)
) -> Task:
    """Get task by ID or raise 404."""
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.is_active == True)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task


async def get_team_or_404(
    team_id: str,
    db: AsyncSession = Depends(get_db)
) -> Team:
    """Get team by ID or raise 404."""
    result = await db.execute(
        select(Team).where(Team.id == team_id, Team.is_active == True)
    )
    team = result.scalar_one_or_none()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return team


async def check_project_access(
    project: Project = Depends(get_project_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Project:
    """Check if user has access to project."""
    # Owner always has access
    if project.owner_id == current_user.id:
        return project
    
    # Check team membership
    if project.team_id:
        result = await db.execute(
            select(TeamMember).where(
                TeamMember.team_id == project.team_id,
                TeamMember.user_id == current_user.id
            )
        )
        team_member = result.scalar_one_or_none()
        
        if team_member:
            return project
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You don't have access to this project"
    )


async def check_team_access(
    team: Team = Depends(get_team_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Team:
    """Check if user has access to team."""
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == current_user.id
        )
    )
    team_member = result.scalar_one_or_none()
    
    if not team_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this team"
        )
    
    return team
