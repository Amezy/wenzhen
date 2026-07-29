from datetime import datetime, timedelta, timezone

from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.llm_usage_log import LLMUsageLog
from app.services.llm.base import LLMUsage


async def log_usage(
    db: AsyncSession,
    config_id: int | None,
    user_id: int | None,
    session_id: int | None,
    model_name: str,
    usage: LLMUsage,
    request_type: str = "chat",
) -> LLMUsageLog:
    log = LLMUsageLog(
        config_id=config_id,
        user_id=user_id,
        session_id=session_id,
        model_name=model_name,
        prompt_tokens=usage.prompt_tokens,
        completion_tokens=usage.completion_tokens,
        total_tokens=usage.total_tokens,
        request_type=request_type,
    )
    db.add(log)
    await db.commit()
    return log


async def get_usage_stats(db: AsyncSession) -> dict:
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    thirty_days_ago = now - timedelta(days=30)

    # Today stats
    today_stmt = select(
        func.coalesce(func.sum(LLMUsageLog.total_tokens), 0),
        func.count(),
    ).where(LLMUsageLog.created_at >= today_start)
    today_result = await db.execute(today_stmt)
    today_row = today_result.one()
    today_tokens = int(today_row[0])
    today_requests = int(today_row[1])

    # Month stats
    month_stmt = select(
        func.coalesce(func.sum(LLMUsageLog.total_tokens), 0),
        func.count(),
    ).where(LLMUsageLog.created_at >= month_start)
    month_result = await db.execute(month_stmt)
    month_row = month_result.one()
    month_tokens = int(month_row[0])
    month_requests = int(month_row[1])

    # All time
    all_stmt = select(func.coalesce(func.sum(LLMUsageLog.total_tokens), 0))
    all_tokens = int((await db.execute(all_stmt)).scalar() or 0)

    # Daily usage (last 30 days)
    daily_stmt = (
        select(
            cast(LLMUsageLog.created_at, Date).label("date"),
            func.coalesce(func.sum(LLMUsageLog.total_tokens), 0).label("total_tokens"),
            func.count().label("request_count"),
        )
        .where(LLMUsageLog.created_at >= thirty_days_ago)
        .group_by(cast(LLMUsageLog.created_at, Date))
        .order_by(cast(LLMUsageLog.created_at, Date))
    )
    daily_result = await db.execute(daily_stmt)
    daily_usage = [
        {"date": str(row.date), "total_tokens": int(row.total_tokens), "request_count": int(row.request_count)}
        for row in daily_result.all()
    ]

    # Model usage
    model_stmt = (
        select(
            LLMUsageLog.model_name,
            func.coalesce(func.sum(LLMUsageLog.total_tokens), 0).label("total_tokens"),
            func.coalesce(func.sum(LLMUsageLog.prompt_tokens), 0).label("prompt_tokens"),
            func.coalesce(func.sum(LLMUsageLog.completion_tokens), 0).label("completion_tokens"),
            func.count().label("request_count"),
        )
        .group_by(LLMUsageLog.model_name)
        .order_by(func.sum(LLMUsageLog.total_tokens).desc())
    )
    model_result = await db.execute(model_stmt)
    model_usage = [
        {
            "model_name": row.model_name,
            "total_tokens": int(row.total_tokens),
            "prompt_tokens": int(row.prompt_tokens),
            "completion_tokens": int(row.completion_tokens),
            "request_count": int(row.request_count),
        }
        for row in model_result.all()
    ]

    return {
        "today_tokens": today_tokens,
        "month_tokens": month_tokens,
        "all_time_tokens": all_tokens,
        "today_requests": today_requests,
        "month_requests": month_requests,
        "daily_usage": daily_usage,
        "model_usage": model_usage,
    }


async def get_usage_logs(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    model_name: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> tuple[list[LLMUsageLog], int]:
    base = select(LLMUsageLog)
    count_base = select(func.count()).select_from(LLMUsageLog)

    if model_name:
        base = base.where(LLMUsageLog.model_name == model_name)
        count_base = count_base.where(LLMUsageLog.model_name == model_name)
    if date_from:
        base = base.where(LLMUsageLog.created_at >= date_from)
        count_base = count_base.where(LLMUsageLog.created_at >= date_from)
    if date_to:
        base = base.where(LLMUsageLog.created_at <= date_to + " 23:59:59")
        count_base = count_base.where(LLMUsageLog.created_at <= date_to + " 23:59:59")

    total = (await db.execute(count_base)).scalar() or 0

    stmt = (
        base
        .order_by(LLMUsageLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all()), total
