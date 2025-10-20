"""Health check endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.session import get_db
from app.schemas.common import SuccessResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
    description="Check API health status"
)
async def health_check():
    """Health check endpoint."""
    return SuccessResponse(message="API is healthy")


@router.get(
    "/health/db",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Database health check",
    description="Check database connectivity"
)
async def database_health_check(db: AsyncSession = Depends(get_db)):
    """Database health check endpoint."""
    try:
        await db.execute(text("SELECT 1"))
        return SuccessResponse(message="Database is healthy")
    except Exception as e:
        return SuccessResponse(message=f"Database error: {str(e)}")
