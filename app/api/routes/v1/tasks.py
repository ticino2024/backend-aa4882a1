"""Task management endpoints."""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.task import Task, TaskComment, TaskStatus
from app.db.models.kanban import TaskActivity, ActivityType
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse,
    TaskCommentCreate,
    TaskCommentResponse,
    TaskMoveRequest,
)
from app.utils.dependencies import get_current_active_user
from app.api.deps import get_task_or_404, check_project_access

router = APIRouter()


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create task",
    description="Create a new task in a project",
    responses={
        201: {"description": "Task created successfully"}
    }
)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TaskResponse:
    """Create a new task."""
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        project_id=task_data.project_id,
        creator_id=current_user.id,
        assignee_id=task_data.assignee_id,
        kanban_column_id=task_data.kanban_column_id,
        priority=task_data.priority,
        due_date=task_data.due_date
    )
    
    db.add(new_task)
    await db.flush()
    
    # Create activity
    activity = TaskActivity(
        task_id=new_task.id,
        user_id=current_user.id,
        activity_type=ActivityType.CREATED,
        description=f"Task created by {current_user.name}"
    )
    db.add(activity)
    
    await db.commit()
    await db.refresh(new_task)
    
    return new_task


@router.get(
    "",
    response_model=TaskListResponse,
    status_code=status.HTTP_200_OK,
    summary="List tasks",
    description="Get list of tasks for a project",
    responses={
        200: {"description": "Tasks retrieved successfully"}
    }
)
async def list_tasks(
    project_id: Optional[str] = Query(None, description="Filter by project ID"),
    assignee_id: Optional[str] = Query(None, description="Filter by assignee ID"),
    status_filter: Optional[TaskStatus] = Query(None, description="Filter by status"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TaskListResponse:
    """List tasks with filters."""
    query = select(Task).where(Task.is_active == True)
    
    if project_id:
        query = query.where(Task.project_id == project_id)
    
    if assignee_id:
        query = query.where(Task.assignee_id == assignee_id)
    
    if status_filter:
        query = query.where(Task.status == status_filter)
    
    result = await db.execute(query.offset(skip).limit(limit))
    tasks = result.scalars().all()
    
    # Get total count
    count_query = select(func.count(Task.id)).where(Task.is_active == True)
    if project_id:
        count_query = count_query.where(Task.project_id == project_id)
    if assignee_id:
        count_query = count_query.where(Task.assignee_id == assignee_id)
    if status_filter:
        count_query = count_query.where(Task.status == status_filter)
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    return TaskListResponse(tasks=tasks, total=total)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get task",
    description="Get task by ID",
    responses={
        200: {"description": "Task retrieved successfully"},
        404: {"description": "Task not found"}
    }
)
async def get_task(
    task: Task = Depends(get_task_or_404)
) -> TaskResponse:
    """Get task by ID."""
    return task


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update task",
    description="Update task details",
    responses={
        200: {"description": "Task updated successfully"},
        404: {"description": "Task not found"}
    }
)
async def update_task(
    task_data: TaskUpdate,
    task: Task = Depends(get_task_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TaskResponse:
    """Update task details."""
    changes = []
    
    if task_data.title is not None:
        task.title = task_data.title
        changes.append("title")
    
    if task_data.description is not None:
        task.description = task_data.description
        changes.append("description")
    
    if task_data.assignee_id is not None:
        old_assignee = task.assignee_id
        task.assignee_id = task_data.assignee_id
        if old_assignee != task_data.assignee_id:
            changes.append("assignee")
    
    if task_data.kanban_column_id is not None:
        task.kanban_column_id = task_data.kanban_column_id
        changes.append("column")
    
    if task_data.status is not None:
        old_status = task.status
        task.status = task_data.status
        if old_status != task_data.status:
            changes.append("status")
            if task_data.status == TaskStatus.DONE:
                task.completed_at = datetime.utcnow()
    
    if task_data.priority is not None:
        task.priority = task_data.priority
        changes.append("priority")
    
    if task_data.due_date is not None:
        task.due_date = task_data.due_date
        changes.append("due_date")
    
    # Create activity
    if changes:
        activity = TaskActivity(
            task_id=task.id,
            user_id=current_user.id,
            activity_type=ActivityType.UPDATED,
            description=f"Task updated by {current_user.name}: {', '.join(changes)}"
        )
        db.add(activity)
    
    await db.commit()
    await db.refresh(task)
    
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Soft delete task",
    responses={
        204: {"description": "Task deleted successfully"},
        404: {"description": "Task not found"}
    }
)
async def delete_task(
    task: Task = Depends(get_task_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete task (soft delete)."""
    task.is_active = False
    await db.commit()


@router.post(
    "/{task_id}/comments",
    response_model=TaskCommentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add comment",
    description="Add a comment to a task",
    responses={
        201: {"description": "Comment added successfully"},
        404: {"description": "Task not found"}
    }
)
async def add_task_comment(
    comment_data: TaskCommentCreate,
    task: Task = Depends(get_task_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TaskCommentResponse:
    """Add a comment to a task."""
    new_comment = TaskComment(
        task_id=task.id,
        author_id=current_user.id,
        content=comment_data.content
    )
    
    db.add(new_comment)
    await db.flush()
    
    # Create activity
    activity = TaskActivity(
        task_id=task.id,
        user_id=current_user.id,
        activity_type=ActivityType.COMMENTED,
        description=f"{current_user.name} added a comment"
    )
    db.add(activity)
    
    await db.commit()
    await db.refresh(new_comment)
    
    return new_comment


@router.get(
    "/{task_id}/comments",
    response_model=List[TaskCommentResponse],
    status_code=status.HTTP_200_OK,
    summary="Get comments",
    description="Get all comments for a task",
    responses={
        200: {"description": "Comments retrieved successfully"},
        404: {"description": "Task not found"}
    }
)
async def get_task_comments(
    task: Task = Depends(get_task_or_404),
    db: AsyncSession = Depends(get_db)
) -> List[TaskCommentResponse]:
    """Get all comments for a task."""
    result = await db.execute(
        select(TaskComment)
        .where(TaskComment.task_id == task.id, TaskComment.is_active == True)
        .order_by(TaskComment.created_at.desc())
    )
    comments = result.scalars().all()
    
    return comments


@router.post(
    "/{task_id}/move",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Move task",
    description="Move task to different kanban column",
    responses={
        200: {"description": "Task moved successfully"},
        404: {"description": "Task not found"}
    }
)
async def move_task(
    move_data: TaskMoveRequest,
    task: Task = Depends(get_task_or_404),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TaskResponse:
    """Move task to different kanban column."""
    old_column = task.kanban_column_id
    task.kanban_column_id = move_data.kanban_column_id
    
    if move_data.order_index is not None:
        task.order_index = move_data.order_index
    
    # Create activity
    activity = TaskActivity(
        task_id=task.id,
        user_id=current_user.id,
        activity_type=ActivityType.MOVED,
        description=f"Task moved by {current_user.name}"
    )
    db.add(activity)
    
    await db.commit()
    await db.refresh(task)
    
    return task
