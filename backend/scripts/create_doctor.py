"""Create a doctor user in the database.

Usage:
    cd backend
    python -m scripts.create_doctor --username admin --password your_password
    python -m scripts.create_doctor --username admin --password your_password --nickname "张医生" --phone "13800138000"
"""
import argparse
import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory
from app.core.security import hash_password
from app.models.user import User


async def create_doctor(
    username: str,
    password: str,
    nickname: str = "医生",
    phone: str | None = None,
) -> None:
    async with async_session_factory() as db:
        stmt = select(User).where(User.username == username)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing is not None:
            print(f"Error: username '{username}' already exists (id={existing.id})")
            return

        user = User(
            username=username,
            password_hash=hash_password(password),
            nickname=nickname,
            phone=phone,
            role="doctor",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        print(f"Doctor created: id={user.id}, username={username}, nickname={nickname}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a doctor user")
    parser.add_argument("--username", required=True, help="Doctor login username")
    parser.add_argument("--password", required=True, help="Doctor login password")
    parser.add_argument("--nickname", default="医生", help="Display name")
    parser.add_argument("--phone", default=None, help="Phone number")
    args = parser.parse_args()

    asyncio.run(create_doctor(args.username, args.password, args.nickname, args.phone))


if __name__ == "__main__":
    main()
