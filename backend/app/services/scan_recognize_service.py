"""检查表扫描识别 L2：拍照 → Qwen-VL 视觉模型提取字段 → 返回结构化建议供医生核对。

适用于简单检查单（化验单、常规检查单），不适用于牙周密集网格（识别率低）。
识别结果仅作草稿，医生必须核对修正后才采用。
"""

import base64
import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.services.llm.qwen import get_llm_service
from app.services.llm_usage_service import log_usage

_SYSTEM = (
    "你是医疗检查单识别助手。请识别图片中的检查单内容，提取为 JSON。"
    "字段包括：exam_name(检查项目名称)、result_summary(检查结果/主要发现的文字摘要)、"
    "items(数组，每项 {name:指标名, value:数值或结果, unit:单位, ref:参考范围})。"
    "只输出 JSON，不要额外说明、不要 markdown 代码块。识别不到的字段留空字符串或空数组。"
)


def _extract_json(text: str) -> dict:
    """从模型输出里稳健地取出 JSON（容忍 ```json 包裹或前后杂串）。"""
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`")
        if t.startswith("json"):
            t = t[4:]
    # 取第一个 { 到最后一个 }
    l, r = t.find("{"), t.rfind("}")
    if l >= 0 and r > l:
        t = t[l : r + 1]
    try:
        return json.loads(t)
    except (ValueError, TypeError):
        return {}


async def recognize(db: AsyncSession, doctor_id: int, image_bytes: bytes, mime: str = "image/jpeg") -> dict:
    b64 = base64.b64encode(image_bytes).decode("ascii")
    content_parts = [
        {"type": "text", "text": "请识别这张检查单，按要求提取为 JSON。"},
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
    ]
    messages = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": content_parts},
    ]

    llm_service, config_id = await get_llm_service(db)
    vision_model = getattr(llm_service, "vision_model", None) or settings.LLM_VISION_MODEL

    chunks: list[str] = []
    async for c in llm_service.stream(messages, model=vision_model):
        chunks.append(c)
    text = "".join(chunks)

    usage = llm_service.get_last_usage()
    if usage:
        await log_usage(db, config_id, doctor_id, None, vision_model, usage, "scan_recognize")

    parsed = _extract_json(text)
    return {
        "exam_name": parsed.get("exam_name", ""),
        "result_summary": parsed.get("result_summary", ""),
        "items": parsed.get("items", []),
        "raw": text if not parsed else None,  # 解析失败时回传原文，前端可展示
    }
