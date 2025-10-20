"""Project management endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListResponse
from app.utils.dependencies import get_current_active_user
from app.api.deps import get_project_or_404, check_project_access

router = APIRouter()


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create project",
    description="Create a new project",
    responses={
        201: {"description": "Project created successfully"}
    }
)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> ProjectResponse:
    """Create a new project."""
    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id,
        team_id=project_data.team_id
    )
    
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    
    return new_project


@router.get(
    "",
    response_model=ProjectListResponse,
    status_code=status.HTTP_200_OK,
    summary="List projects",
    description="Get list of projects accessible to current user",
    responses={
        200: {"description": "Projects retrieved successfully"}
    }
)
async def list_projects(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> ProjectListResponse:
    """List projects accessible to current user."""
    # Get projects owned by user
    result = await db.execute(
        select(Project)
        .where(Project.owner_id == current_user.id, Project.is_active == True)
        .offset(skip)
        .limit(limit)
    )
    projects = result.scalars().all()
    
    # Get total count
    count_result = await db.execute(
        select(func.count(Project.id))
        .where(Project.owner_id == current_user.id, Project.is_active == True)
    )
    total = count_result.scalar()
    
    return ProjectListResponse(
        projects=projects,
        total=total
    )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK,
    summary="Get project",
    description="Get project by ID",
    responses={
        200: {"description": "Project retrieved successfully"},
        404: {"description": "Project not found"},
        403: {"description": "Access denied"}
    }
)
async def get_project(
    project: Project = Depends(check_project_access)
) -> ProjectResponse:
    """Get project by ID."""
    return project


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK,
    summary="Update project",
    description="Update project details",
    responses={
        200: {"description": "Project updated successfully"},
        404: {"description": "Project not found"},
        403: {"description": "Access denied"}
    }
)
async def update_project(
    project_data: ProjectUpdate,
    project: Project = Depends(check_project_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> ProjectResponse:
    """Update project details."""
    # Only owner can update project
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can update project"
        )
    
    if project_data.name is not None:
        project.name = project_data.name
    
    if project_data.description is not None:
        project.description = project_data.description
    
    if project_data.team_id is not None:
        project.team_id = project_data.team_id
    
    await db.commit()
    await db.refresh(project)
    
    return project


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project",
    description="Soft delete project",
    responses={
        204: {"description": "Project deleted successfully"},
        404: {"description": "Project not found"},
        403: {"description": "Access denied"}
    }
)
async def delete_project(
    project: Project = Depends(check_project_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete project (soft delete)."""
    # Only owner can delete project
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can delete project"
        )
    
    project.is_active = False
    await db.commit()
