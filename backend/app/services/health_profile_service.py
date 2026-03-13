from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.health_profile import HealthProfile
from app.schemas.health_profile import HealthProfileUpdate


def _calculate_bmi(height: float | None, weight: float | None) -> float | None:
    if height and weight and height > 0:
        height_m = height / 100.0
        return round(weight / (height_m * height_m), 1)
    return None


async def get_profile(db: AsyncSession, user_id: int) -> HealthProfile | None:
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def upsert_profile(
    db: AsyncSession, user_id: int, data: HealthProfileUpdate
) -> HealthProfile:
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    result = await db.execute(stmt)
    profile = result.scalar_one_or_none()

    update_data = data.model_dump(exclude_unset=True)

    if profile is None:
        profile = HealthProfile(user_id=user_id, **update_data)
        db.add(profile)
    else:
        for field, value in update_data.items():
            setattr(profile, field, value)

    # Auto-calculate BMI
    profile.bmi = _calculate_bmi(profile.height, profile.weight)

    await db.flush()
    await db.commit()
    await db.refresh(profile)
    return profile
