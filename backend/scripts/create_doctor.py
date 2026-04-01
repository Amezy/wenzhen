"""Create a doctor profile in the database (admin pre-registration).

Usage:
    cd backend
    python -m scripts.create_doctor --phone 13800138000
    python -m scripts.create_doctor --phone 13800138000 --nickname "张医生" --title "主任医师" --hospital "某某医院"
"""
import argparse
import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory
from app.models.doctor_profile import DoctorProfile


async def create_doctor(
    phone: str,
    nickname: str = "医生",
    title: str | None = None,
    specialty: str | None = None,
    hospital: str | None = None,
    department: str | None = None,
) -> None:
    async with async_session_factory() as db:
        stmt = select(DoctorProfile).where(DoctorProfile.phone == phone)
        existing = (await db.execute(stmt)).scalar_one_or_none()

        if existing is not None:
            print(f"Error: phone '{phone}' already exists (profile id={existing.id})")
            return

        profile = DoctorProfile(
            phone=phone,
            nickname=nickname,
            title=title,
            specialty=specialty,
            hospital=hospital,
            department=department,
        )
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
        print(f"Doctor profile created: id={profile.id}, phone={phone}, nickname={nickname}")
        print("Doctor can now bind via WeChat phone verification.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a doctor profile (pre-registration)")
    parser.add_argument("--phone", required=True, help="Doctor phone number")
    parser.add_argument("--nickname", default="医生", help="Display name")
    parser.add_argument("--title", default=None, help="Professional title")
    parser.add_argument("--specialty", default=None, help="Specialty")
    parser.add_argument("--hospital", default=None, help="Hospital")
    parser.add_argument("--department", default=None, help="Department")
    args = parser.parse_args()

    asyncio.run(create_doctor(
        args.phone, args.nickname, args.title, args.specialty,
        args.hospital, args.department,
    ))


if __name__ == "__main__":
    main()
