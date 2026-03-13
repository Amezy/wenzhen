from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: str
    content: str


class ReportAnalysisRequest(BaseModel):
    session_id: str


class ChatCompletionChunk(BaseModel):
    content: str
    done: bool
    message_id: str | None = None
