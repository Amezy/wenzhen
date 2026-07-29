import json
import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.suggested_question import SuggestedQuestion
from app.schemas.suggested_question import SuggestedQuestionCreate, SuggestedQuestionUpdate
from app.services.llm.qwen import get_llm_service
from app.services.llm_usage_service import log_usage

logger = logging.getLogger(__name__)


async def get_random_active_questions(db: AsyncSession, count: int = 3) -> list[SuggestedQuestion]:
    stmt = (
        select(SuggestedQuestion)
        .where(SuggestedQuestion.is_active.is_(True))
        .order_by(func.rand())
        .limit(count)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_questions(
    db: AsyncSession, page: int = 1, page_size: int = 20
) -> tuple[list[SuggestedQuestion], int]:
    count_stmt = select(func.count()).select_from(SuggestedQuestion)
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = (
        select(SuggestedQuestion)
        .order_by(SuggestedQuestion.sort_order.asc(), SuggestedQuestion.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all()), total


async def create_question(db: AsyncSession, data: SuggestedQuestionCreate) -> SuggestedQuestion:
    question = SuggestedQuestion(**data.model_dump())
    db.add(question)
    await db.commit()
    await db.refresh(question)
    return question


async def update_question(
    db: AsyncSession, question_id: int, data: SuggestedQuestionUpdate
) -> SuggestedQuestion:
    stmt = select(SuggestedQuestion).where(SuggestedQuestion.id == question_id)
    result = await db.execute(stmt)
    question = result.scalar_one_or_none()
    if question is None:
        raise ValueError("问题不存在")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(question, key, value)

    await db.commit()
    await db.refresh(question)
    return question


async def delete_question(db: AsyncSession, question_id: int) -> None:
    stmt = select(SuggestedQuestion).where(SuggestedQuestion.id == question_id)
    result = await db.execute(stmt)
    question = result.scalar_one_or_none()
    if question is None:
        raise ValueError("问题不存在")

    await db.delete(question)
    await db.commit()


async def batch_delete_questions(db: AsyncSession, ids: list[int]) -> int:
    from sqlalchemy import delete as sa_delete
    stmt = sa_delete(SuggestedQuestion).where(SuggestedQuestion.id.in_(ids))
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount


async def clear_all_questions(db: AsyncSession) -> int:
    from sqlalchemy import delete as sa_delete
    stmt = sa_delete(SuggestedQuestion)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount


async def _get_existing_contents(db: AsyncSession) -> set[str]:
    """Get all existing question contents for dedup."""
    stmt = select(SuggestedQuestion.content)
    result = await db.execute(stmt)
    return {row[0] for row in result.all()}


async def ai_generate_questions(db: AsyncSession, count: int = 5) -> list[SuggestedQuestion]:
    existing = await _get_existing_contents(db)

    llm, config_id = await get_llm_service(db)
    # Build existing list hint for the prompt
    existing_hint = ""
    if existing:
        samples = list(existing)[:20]
        existing_hint = f"\n\n以下问题已存在，请勿生成重复或意思相近的问题：\n{json.dumps(samples, ensure_ascii=False)}"

    # Request extra to account for possible duplicates
    request_count = count + 5

    prompt = f"""你是一个面向大众的健康科普平台的顾问。请生成{request_count}个普通人日常关心的健康问题。

要求：
1. 问题简短精炼，不超过20个字
2. 面向普通大众，不要太专业，要通俗易懂
3. 话题广泛覆盖：饮食营养、睡眠、运动健身、季节养生、生活习惯、常见症状、体检指标、中医调理、心理健康、皮肤护理、减肥塑形等
4. 问题要有吸引力和实用性，让人看到就想点击了解
5. 每个问题的角度和话题都不同，不要重复
6. 直接返回JSON数组格式，不要有其他内容{existing_hint}

示例格式：
["吃什么水果能清肺？", "晚上喝牛奶对入睡有帮助吗？", "久坐腰疼怎么缓解？"]"""

    messages = [{"role": "user", "content": prompt}]
    full_response = ""
    async for chunk in llm.stream(messages):
        full_response += chunk

    usage = llm.get_last_usage()
    if usage:
        await log_usage(db, config_id, None, None, llm.model, usage, "question_generation")

    try:
        start = full_response.find("[")
        end = full_response.rfind("]") + 1
        if start >= 0 and end > start:
            questions_list = json.loads(full_response[start:end])
        else:
            questions_list = json.loads(full_response)
    except json.JSONDecodeError:
        logger.error(f"Failed to parse AI response: {full_response}")
        raise ValueError("AI生成的内容格式异常，请重试")

    created = []
    for content in questions_list:
        if not isinstance(content, str) or not content.strip():
            continue
        text = content.strip()
        # Skip if exact duplicate exists
        if text in existing:
            continue
        existing.add(text)
        q = SuggestedQuestion(content=text, is_active=True)
        db.add(q)
        created.append(q)
        if len(created) >= count:
            break

    if not created:
        raise ValueError("生成的问题全部与已有问题重复，请重试")

    await db.commit()
    for q in created:
        await db.refresh(q)

    return created
