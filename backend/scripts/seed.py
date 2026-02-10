"""Seed script: creates a demo user for development."""
import asyncio
import sys

sys.path.insert(0, "/app")

from app.core.database import async_session_maker
from app.core.security import get_password_hash
from app.models.user import User
from sqlalchemy import select


async def seed():
    async with async_session_maker() as db:
        # Check if demo user already exists
        result = await db.execute(
            select(User).where(User.email == "demo@shieldscan.dev")
        )
        existing = result.scalar_one_or_none()

        if existing:
            print("Demo user already exists. Skipping.")
            return

        demo_user = User(
            email="demo@shieldscan.dev",
            password_hash=get_password_hash("Demo123456"),
            full_name="Demo User",
            is_active=True,
        )
        db.add(demo_user)
        await db.commit()
        print("Demo user created: demo@shieldscan.dev / Demo123456")


if __name__ == "__main__":
    asyncio.run(seed())
