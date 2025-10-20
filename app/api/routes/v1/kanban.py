"""Kanban board endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.project import Project
from app.db.models.kanban import KanbanColumn
from app.schemas.kanban import (
    KanbanColumnCreate,
    KanbanColumnUpdate,
    KanbanColumnResponse,
    KanbanBoardResponse,
)
from app.utils.dependencies import get_current_active_user
from app.api.deps import get_project_or_404, check_project_access

router = APIRouter()


@router.post(
    "/columns",
    response_model=KanbanColumnResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create kanban column",
    description="Create a new kanban column in a project",
    responses={
        201: {"description": "Column created successfully"}
    }
)
async def create_kanban_column(
    column_data: KanbanColumnCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> KanbanColumnResponse:
    """Create a new kanban column."""
    # Get max order index
    if column_data.order_index is None:
        result = await db.execute(
            select(func.max(KanbanColumn.order_index))
            .where(KanbanColumn.project_id == column_data.project_id)
        )
        max_order = result.scalar()
        order_index = (max_order or 0) + 1
    else:
        order_index = column_data.order_index
    
    new_column = KanbanColumn(
        project_id=column_data.project_id,
        name=column_data.name,
        order_index=order_index
    )
    
    db.add(new_column)
    await db.commit()
    await db.refresh(new_column)
    
    return new_column


@router.get(
    "/projects/{project_id}/board",
    response_model=KanbanBoardResponse,
    status_code=status.HTTP_200_OK,
    summary="Get kanban board",
    description="Get kanban board for a project",
    responses={
        200: {"description": "Board retrieved successfully"},
        404: {"description": "Project not found"},
        403: {"description": "Access denied"}
    }
)
async def get_kanban_board(
    project: Project = Depends(check_project_access),
    db: AsyncSession = Depends(get_db)
) -> KanbanBoardResponse:
    """Get kanban board for a project."""
    result = await db.execute(
        select(KanbanColumn)
        .where(KanbanColumn.project_id == project.id)
        .order_by(KanbanColumn.order_index)
    )
    columns = result.scalars().all()
    
    return KanbanBoardResponse(
        project_id=project.id,
        columns=columns
    )


@router.put(
    "/columns/{column_id}",
    response_model=KanbanColumnResponse,
    status_code=status.HTTP_200_OK,
    summary="Update kanban column",
    description="Update kanban column details",
    responses={
        200: {"description": "Column updated successfully"},
        404: {"description": "Column not found"}
    }
)
async def update_kanban_column(
    column_id: str,
    column_data: KanbanColumnUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> KanbanColumnResponse:
    """Update kanban column details."""
    result = await db.execute(
        select(KanbanColumn).where(KanbanColumn.id == column_id)
    )
    column = result.scalar_one_or_none()
    
    if not column:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Column not found"
        )
    
    if column_data.name is not None:
        column.name = column_data.name
    
    if column_data.order_index is not None:
        column.order_index = column_data.order_index
    
    await db.commit()
    await db.refresh(column)
    
    return column


@router.delete(
    "/columns/{column_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete kanban column",
    description="Delete kanban column",
    responses={
        204: {"description": "Column deleted successfully"},
        404: {"description": "Column not found"}
    }
)
async def delete_kanban_column(
    column_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete kanban column."""
    result = await db.execute(
        select(KanbanColumn).where(KanbanColumn.id == column_id)
    )
    column = result.scalar_one_or_none()
    
    if not column:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Column not found"
        )
    
    await db.delete(column)
    await db.commit()
