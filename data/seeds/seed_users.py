"""Seed demo users: CEO, Analyst, West Manager, East Manager, Admin."""
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models.user import User
from app.security.jwt_handler import hash_password

DEMO_USERS = [
    {
        "email": "ceo@demo.com",
        "display_name": "Sarah Chen (CEO)",
        "password": "demo123",
        "role": "executive",
        "region": None,
    },
    {
        "email": "analyst@demo.com",
        "display_name": "Marcus Webb (Analyst)",
        "password": "demo123",
        "role": "analyst",
        "region": None,
    },
    {
        "email": "west.manager@demo.com",
        "display_name": "Priya Kapoor (West)",
        "password": "demo123",
        "role": "regional_manager",
        "region": "West",
    },
    {
        "email": "east.manager@demo.com",
        "display_name": "James Okonkwo (East)",
        "password": "demo123",
        "role": "regional_manager",
        "region": "East",
    },
    {
        "email": "admin@demo.com",
        "display_name": "Admin",
        "password": "demo123",
        "role": "admin",
        "region": None,
    },
]


async def seed_users(db: AsyncSession):
    for u in DEMO_USERS:
        existing = await db.execute(select(User).where(User.email == u["email"]))
        if existing.scalar_one_or_none():
            continue
        user = User(
            id=uuid.uuid4(),
            email=u["email"],
            display_name=u["display_name"],
            hashed_password=hash_password(u["password"]),
            role=u["role"],
            region=u["region"],
            is_active=True,
            created_at=datetime.utcnow(),
        )
        db.add(user)
    await db.commit()
    print(f"  Seeded {len(DEMO_USERS)} demo users")
