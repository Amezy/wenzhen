"""多租户核心：租户解析 + SQLAlchemy 全局读过滤/写标记。

设计：
- 每个请求在 get_db 创建 session 时，把租户写入 session.info["tenant"]。
- do_orm_execute 事件：对所有 ORM SELECT 自动追加 `Model.tenant == <当前租户>` 过滤（读隔离）。
- before_flush 事件：给新建对象自动填上当前租户（写标记）。

好处：租户隔离集中在一处，各 service/router 无需逐一改写查询，避免遗漏导致串数据。
如需跨租户查询（如超级后台聚合），可对语句设置 execution_options(skip_tenant=True)。
"""

from app.core.config import settings
from app.core.security import verify_token


def resolve_tenant(authorization: str | None, x_tenant: str | None) -> str:
    """解析请求所属租户。已登录以 JWT 中的 tenant 为准，其次 X-Tenant 头，最后默认租户。"""
    if authorization and authorization.startswith("Bearer "):
        payload = verify_token(authorization[7:])
        if payload and payload.get("tenant"):
            return payload["tenant"]
    if x_tenant:
        return x_tenant
    return settings.DEFAULT_TENANT


_INSTALLED = False


def install_tenant_events() -> None:
    """注册 SQLAlchemy 事件：读过滤 + 写标记。应在应用启动时调用一次。"""
    global _INSTALLED
    if _INSTALLED:
        return
    _INSTALLED = True

    from sqlalchemy import event
    from sqlalchemy.orm import Session, with_loader_criteria

    from app.models import (
        Article,
        ArticleLike,
        DoctorProfile,
        ExamReminder,
        ExamRecord,
        Feedback,
        FormTemplate,
        MedicalRecord,
        HealthProfile,
        LLMConfig,
        LLMUsageLog,
        Message,
        SuggestedQuestion,
        User,
    )
    from app.models import Session as ChatSession

    tenant_models = [
        User,
        ChatSession,
        Message,
        HealthProfile,
        DoctorProfile,
        Article,
        ArticleLike,
        SuggestedQuestion,
        Feedback,
        LLMConfig,
        LLMUsageLog,
        ExamReminder,
        ExamRecord,
        FormTemplate,
        MedicalRecord,
    ]

    @event.listens_for(Session, "do_orm_execute")
    def _apply_tenant_read_filter(state):
        # 仅过滤 ORM 主查询，跳过列加载/关系懒加载，避免刷新场景异常
        if not state.is_select or state.is_column_load or state.is_relationship_load:
            return
        if state.execution_options.get("skip_tenant", False):
            return
        tenant = state.session.info.get("tenant")
        if not tenant:
            return
        for model in tenant_models:
            state.statement = state.statement.options(
                with_loader_criteria(model, model.tenant == tenant, include_aliases=True)
            )

    @event.listens_for(Session, "before_flush")
    def _tag_tenant_on_insert(session, flush_context, instances):
        tenant = session.info.get("tenant")
        if not tenant:
            return
        for obj in session.new:
            if hasattr(obj, "tenant") and getattr(obj, "tenant", None) is None:
                obj.tenant = tenant
