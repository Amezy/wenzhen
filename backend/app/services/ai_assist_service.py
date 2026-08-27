"""医生端 AI 辅助：根据已填信息生成 病历初稿 / 诊断建议 / 检查解读。

复用现有 LLM 配置（qwen），记 llm_usage_log（request_type=ai_assist_*）。
非流式：收集完整输出一次性返回，便于"生成→填入表单→医生编辑"的交互。
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.llm.qwen import get_llm_service
from app.services.llm_usage_service import log_usage

_PROMPTS = {
    "medical_record": (
        "你是一名临床医生助手。根据医生提供的患者就诊信息，生成规范的门诊病历草稿。"
        "输出应包含：现病史、诊断建议、治疗计划、医嘱 四部分，用简洁专业的中文分段。"
        "只输出病历内容本身，不要额外说明。若信息不足，可基于常见情况合理补全并标注‘（待核实）’。"
    ),
    "diagnosis": (
        "你是一名临床医生助手。根据患者主诉与检查所见，给出可能的诊断建议（按可能性排序）"
        "及推荐的进一步检查。中文、简洁、专业，只输出诊断建议内容。"
    ),
    "exam_interpret": (
        "你是一名临床医生助手。根据医生录入的检查所见/检查数据，用通俗但专业的中文解读检查结果，"
        "指出主要异常与临床意义，并给出后续建议。只输出解读内容。"
    ),
}

_TYPE_MAP = {
    "medical_record": "ai_assist_record",
    "diagnosis": "ai_assist_diagnosis",
    "exam_interpret": "ai_assist_exam",
}


async def generate(db: AsyncSession, doctor_id: int, kind: str, context: str) -> dict:
    """kind ∈ {medical_record, diagnosis, exam_interpret}；context 为医生已填的信息拼接。"""
    system_prompt = _PROMPTS.get(kind, _PROMPTS["medical_record"])
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": context.strip() or "（医生未提供额外信息，请给出该场景的通用模板）"},
    ]

    llm_service, config_id = await get_llm_service(db)
    chunks: list[str] = []
    async for c in llm_service.stream(messages):
        chunks.append(c)
    text = "".join(chunks).strip()

    usage = llm_service.get_last_usage()
    if usage:
        await log_usage(
            db, config_id, doctor_id, None,
            getattr(llm_service, "model", "unknown"),
            usage, _TYPE_MAP.get(kind, "ai_assist"),
        )

    return {"content": text}
