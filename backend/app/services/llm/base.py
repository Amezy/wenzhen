from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator


class BaseLLMService(ABC):
    @abstractmethod
    async def stream(
        self, messages: list[dict], **kwargs
    ) -> AsyncGenerator[str, None]:
        yield ""
