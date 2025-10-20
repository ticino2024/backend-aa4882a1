"""Team management endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.team import Team, TeamMember, TeamRole
from app.schemas.team import (
    TeamCreate,
    TeamUpdate,
    TeamResponse,
    TeamMemberAdd,
    TeamMemberResponse,
)
from app.utils.dependencies import get_current_active_user
from app.api.deps import get_team_or_404, check_team_access

router = APIRouter()


@router.post(
    "",
    response_model=TeamResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create team",
    description="Create a new team",
    responses={
        201: {"description": "Team created successfully"}
    }
)
async def create_team(
    team_data: TeamCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TeamResponse:
    """Create a new team."""
    new_team = Team(
        name=team_data.name,
        description=team_data.description
    )
    
    db.add(new_team)
    await db.flush()
    
    # Add creator as owner
    team_member = TeamMember(
        team_id=new_team.id,
        user_id=current_user.id,
        role=TeamRole.OWNER
    )
    db.add(team_member)
    
    await db.commit()
    await db.refresh(new_team)
    
    return new_team


@router.get(
    "",
    response_model=List[TeamResponse],
    status_code=status.HTTP_200_OK,
    summary="List teams",
    description="Get list of teams for current user",
    responses={
        200: {"description": "Teams retrieved successfully"}
    }
)
async def list_teams(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> List[TeamResponse]:
    """List teams for current user."""
    # Get teams where user is a member
    result = await db.execute(
        select(Team)
        .join(TeamMember)
        .where(TeamMember.user_id == current_user.id, Team.is_active == True)
        .offset(skip)
        .limit(limit)
    )
    teams = result.scalars().all()
    
    return teams


@router.get(
    "/{team_id}",
    response_model=TeamResponse,
    status_code=status.HTTP_200_OK,
    summary="Get team",
    description="Get team by ID",
    responses={
        200: {"description": "Team retrieved successfully"},
        404: {"description": "Team not found"},
        403: {"description": "Access denied"}
    }
)
async def get_team(
    team: Team = Depends(check_team_access)
) -> TeamResponse:
    """Get team by ID."""
    return team


@router.put(
    "/{team_id}",
    response_model=TeamResponse,
    status_code=status.HTTP_200_OK,
    summary="Update team",
    description="Update team details",
    responses={
        200: {"description": "Team updated successfully"},
        404: {"description": "Team not found"},
        403: {"description": "Access denied"}
    }
)
async def update_team(
    team_data: TeamUpdate,
    team: Team = Depends(check_team_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TeamResponse:
    """Update team details."""
    # Check if user has admin or owner role
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == current_user.id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member or member.role not in [TeamRole.OWNER, TeamRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owners or admins can update team"
        )
    
    if team_data.name is not None:
        team.name = team_data.name
    
    if team_data.description is not None:
        team.description = team_data.description
    
    await db.commit()
    await db.refresh(team)
    
    return team


@router.delete(
    "/{team_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete team",
    description="Soft delete team",
    responses={
        204: {"description": "Team deleted successfully"},
        404: {"description": "Team not found"},
        403: {"description": "Access denied"}
    }
)
async def delete_team(
    team: Team = Depends(check_team_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete team (soft delete)."""
    # Check if user is owner
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == current_user.id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member or member.role != TeamRole.OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owner can delete team"
        )
    
    team.is_active = False
    await db.commit()


@router.post(
    "/{team_id}/members",
    response_model=TeamMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add team member",
    description="Add a member to the team",
    responses={
        201: {"description": "Member added successfully"},
        404: {"description": "Team or user not found"},
        403: {"description": "Access denied"},
        409: {"description": "User already in team"}
    }
)
async def add_team_member(
    member_data: TeamMemberAdd,
    team: Team = Depends(check_team_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> TeamMemberResponse:
    """Add a member to the team."""
    # Check if current user has permission to add members
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == current_user.id
        )
    )
    current_member = result.scalar_one_or_none()
    
    if not current_member or current_member.role not in [TeamRole.OWNER, TeamRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owners or admins can add members"
        )
    
    # Check if user already in team
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == member_data.user_id
        )
    )
    existing_member = result.scalar_one_or_none()
    
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already in team"
        )
    
    # Verify user exists
    result = await db.execute(
        select(User).where(User.id == member_data.user_id, User.is_active == True)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Add member
    new_member = TeamMember(
        team_id=team.id,
        user_id=member_data.user_id,
        role=member_data.role
    )
    
    db.add(new_member)
    await db.commit()
    await db.refresh(new_member)
    
    return new_member


@router.get(
    "/{team_id}/members",
    response_model=List[TeamMemberResponse],
    status_code=status.HTTP_200_OK,
    summary="Get team members",
    description="Get all members of a team",
    responses={
        200: {"description": "Members retrieved successfully"},
        404: {"description": "Team not found"},
        403: {"description": "Access denied"}
    }
)
async def get_team_members(
    team: Team = Depends(check_team_access),
    db: AsyncSession = Depends(get_db)
) -> List[TeamMemberResponse]:
    """Get all members of a team."""
    result = await db.execute(
        select(TeamMember)
        .where(TeamMember.team_id == team.id)
        .order_by(TeamMember.joined_at.desc())
    )
    members = result.scalars().all()
    
    return members


@router.delete(
    "/{team_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove team member",
    description="Remove a member from the team",
    responses={
        204: {"description": "Member removed successfully"},
        404: {"description": "Team or member not found"},
        403: {"description": "Access denied"}
    }
)
async def remove_team_member(
    user_id: str,
    team: Team = Depends(check_team_access),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove a member from the team."""
    # Check if current user has permission
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == current_user.id
        )
    )
    current_member = result.scalar_one_or_none()
    
    if not current_member or current_member.role not in [TeamRole.OWNER, TeamRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owners or admins can remove members"
        )
    
    # Get member to remove
    result = await db.execute(
        select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == user_id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Cannot remove owner
    if member.role == TeamRole.OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot remove team owner"
        )
    
    await db.delete(member)
    await db.commit()
