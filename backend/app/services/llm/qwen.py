import json
from collections.abc import AsyncGenerator

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.services.llm.base import BaseLLMService, LLMUsage


class QwenService(BaseLLMService):
    def __init__(
        self,
        api_base: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        vision_model: str | None = None,
    ):
        self.api_base = api_base or settings.LLM_API_BASE
        self.api_key = api_key or settings.LLM_API_KEY
        self.model = model or settings.LLM_MODEL
        self.vision_model = vision_model or settings.LLM_VISION_MODEL
        self._last_usage: LLMUsage | None = None

    async def stream(
        self, messages: list[dict], **kwargs
    ) -> AsyncGenerator[str, None]:
        url = f"{self.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": kwargs.get("model", self.model),
            "messages": messages,
            "stream": True,
            "stream_options": {"include_usage": True},
        }

        self._last_usage = None

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, json=payload, headers=headers) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                        # Capture usage from the final chunk
                        usage = data.get("usage")
                        if usage:
                            self._last_usage = LLMUsage(
                                prompt_tokens=usage.get("prompt_tokens", 0),
                                completion_tokens=usage.get("completion_tokens", 0),
                                total_tokens=usage.get("total_tokens", 0),
                            )
                        choices = data.get("choices", [])
                        if choices:
                            delta = choices[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield content
                    except json.JSONDecodeError:
                        continue


async def get_llm_service(db: AsyncSession | None = None) -> tuple[BaseLLMService, int | None]:
    """Factory that returns (llm_service, config_id).

    If db is provided, tries to load the active config from DB.
    Falls back to environment variables if no active config found.
    """
    if db is not None:
        from app.models.llm_config import LLMConfig

        stmt = select(LLMConfig).where(LLMConfig.is_active.is_(True)).limit(1)
        result = await db.execute(stmt)
        config = result.scalar_one_or_none()
        if config is not None:
            service = QwenService(
                api_base=config.api_base,
                api_key=config.api_key,
                model=config.model,
                vision_model=config.vision_model,
            )
            return service, config.id

    return QwenService(), None
