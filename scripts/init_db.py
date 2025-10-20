#!/usr/bin/env python
"""Initialize database with sample data for development."""

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.db.models.user import User
from app.utils.security import get_password_hash


async def create_sample_data():
    """Create sample data for development."""
    async with AsyncSessionLocal() as session:
        try:
            # Create admin user
            admin_user = User(
                email="admin@example.com",
                name="Admin User",
                password_hash=get_password_hash("Admin123!"),
                is_superuser=True
            )
            session.add(admin_user)
            
            # Create regular user
            regular_user = User(
                email="user@example.com",
                name="Regular User",
                password_hash=get_password_hash("User123!")
            )
            session.add(regular_user)
            
            await session.commit()
            
            print("Sample data created successfully!")
            print("\nAdmin credentials:")
            print("  Email: admin@example.com")
            print("  Password: Admin123!")
            print("\nUser credentials:")
            print("  Email: user@example.com")
            print("  Password: User123!")
            
        except Exception as e:
            print(f"Error creating sample data: {e}")
            await session.rollback()


if __name__ == "__main__":
    asyncio.run(create_sample_data())
