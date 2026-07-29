from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.llm_config import LLMConfig
from app.schemas.llm_config import LLMConfigCreate, LLMConfigUpdate


def mask_api_key(key: str) -> str:
    if len(key) <= 8:
        return "****"
    return key[:3] + "****" + key[-4:]


def config_to_response(config: LLMConfig) -> dict:
    return {
        "id": config.id,
        "name": config.name,
        "provider": config.provider,
        "api_base": config.api_base,
        "api_key_masked": mask_api_key(config.api_key),
        "model": config.model,
        "vision_model": config.vision_model,
        "is_active": config.is_active,
        "created_at": config.created_at,
        "updated_at": config.updated_at,
    }


async def get_configs(
    db: AsyncSession, page: int = 1, page_size: int = 20
) -> tuple[list[dict], int]:
    count_stmt = select(func.count()).select_from(LLMConfig)
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = (
        select(LLMConfig)
        .order_by(LLMConfig.is_active.desc(), LLMConfig.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    configs = list(result.scalars().all())
    return [config_to_response(c) for c in configs], total


async def get_config_by_id(db: AsyncSession, config_id: int) -> LLMConfig | None:
    stmt = select(LLMConfig).where(LLMConfig.id == config_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_config(db: AsyncSession, data: LLMConfigCreate) -> dict:
    config = LLMConfig(
        name=data.name,
        provider=data.provider,
        api_base=data.api_base,
        api_key=data.api_key,
        model=data.model,
        vision_model=data.vision_model,
        is_active=False,
    )
    db.add(config)
    await db.commit()
    await db.refresh(config)
    return config_to_response(config)


async def update_config(db: AsyncSession, config_id: int, data: LLMConfigUpdate) -> dict:
    config = await get_config_by_id(db, config_id)
    if config is None:
        raise ValueError("配置不存在")

    update_data = data.model_dump(exclude_unset=True)
    # If api_key is empty string, keep the original
    if "api_key" in update_data and not update_data["api_key"]:
        del update_data["api_key"]

    for key, value in update_data.items():
        setattr(config, key, value)

    await db.commit()
    await db.refresh(config)
    return config_to_response(config)


async def delete_config(db: AsyncSession, config_id: int) -> None:
    config = await get_config_by_id(db, config_id)
    if config is None:
        raise ValueError("配置不存在")
    if config.is_active:
        raise ValueError("不能删除激活中的配置")
    await db.delete(config)
    await db.commit()


async def activate_config(db: AsyncSession, config_id: int) -> dict:
    config = await get_config_by_id(db, config_id)
    if config is None:
        raise ValueError("配置不存在")

    # Deactivate all others
    await db.execute(
        update(LLMConfig).where(LLMConfig.id != config_id).values(is_active=False)
    )
    config.is_active = True
    await db.commit()
    await db.refresh(config)
    return config_to_response(config)
