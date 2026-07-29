from datetime import datetime

from pydantic import BaseModel


# ── LLM Config schemas ──

class LLMConfigCreate(BaseModel):
    name: str
    provider: str = "qwen"
    api_base: str
    api_key: str
    model: str
    vision_model: str | None = None


class LLMConfigUpdate(BaseModel):
    name: str | None = None
    provider: str | None = None
    api_base: str | None = None
    api_key: str | None = None
    model: str | None = None
    vision_model: str | None = None


class LLMConfigResponse(BaseModel):
    id: int
    name: str
    provider: str
    api_base: str
    api_key_masked: str
    model: str
    vision_model: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LLMConfigListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[LLMConfigResponse]


class LLMConfigTestRequest(BaseModel):
    api_base: str
    api_key: str
    model: str


class LLMConfigTestResponse(BaseModel):
    success: bool
    message: str


# ── LLM Usage schemas ──

class LLMUsageLogResponse(BaseModel):
    id: int
    config_id: int | None = None
    user_id: int | None = None
    session_id: int | None = None
    model_name: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    request_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class LLMUsageLogListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[LLMUsageLogResponse]


class DailyUsage(BaseModel):
    date: str
    total_tokens: int
    request_count: int


class ModelUsage(BaseModel):
    model_name: str
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    request_count: int


class LLMUsageStatsResponse(BaseModel):
    today_tokens: int
    month_tokens: int
    all_time_tokens: int
    today_requests: int
    month_requests: int
    daily_usage: list[DailyUsage]
    model_usage: list[ModelUsage]
