import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.form_template import FormTemplate


def _to_dict(t: FormTemplate, with_schema: bool = True) -> dict:
    d = {
        "id": t.id,
        "name": t.name,
        "department": t.department,
        "render_type": t.render_type,
        "description": t.description,
        "is_active": t.is_active,
        "sort_order": t.sort_order,
    }
    if with_schema:
        try:
            d["schema"] = json.loads(t.schema) if t.schema else None
        except (ValueError, TypeError):
            d["schema"] = None
    return d


async def list_templates(db: AsyncSession, department: str | None = None) -> list[dict]:
    """列出可用检查表模板；可按科室筛选（不传则全部）。仅返回启用的。"""
    filters = [FormTemplate.is_active == True]  # noqa: E712
    if department:
        filters.append(FormTemplate.department == department)
    stmt = select(FormTemplate).where(*filters).order_by(
        FormTemplate.sort_order.desc(), FormTemplate.id.asc()
    )
    rows = (await db.execute(stmt)).scalars().all()
    # 列表不带 schema（体积大），详情才带
    return [_to_dict(t, with_schema=False) for t in rows]


async def get_template(db: AsyncSession, template_id: int) -> dict:
    t = (await db.execute(
        select(FormTemplate).where(FormTemplate.id == template_id)
    )).scalar_one_or_none()
    if t is None:
        raise NotFoundError("检查表模板不存在")
    return _to_dict(t, with_schema=True)
