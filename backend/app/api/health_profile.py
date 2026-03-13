from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.health_profile import HealthProfileResponse, HealthProfileUpdate
from app.services import health_profile_service

router = APIRouter(prefix="/api/health-profile", tags=["health-profile"])


@router.get("", response_model=HealthProfileResponse | None)
async def get_health_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await health_profile_service.get_profile(db, current_user.id)
    if profile is None:
        return None
    return HealthProfileResponse.model_validate(profile)


@router.put("", response_model=HealthProfileResponse)
async def update_health_profile(
    body: HealthProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await health_profile_service.upsert_profile(db, current_user.id, body)
    return HealthProfileResponse.model_validate(profile)
