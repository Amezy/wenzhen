from datetime import datetime, timezone

from sqlalchemy import BigInteger, Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class FormTemplate(Base):
    """检查表模板：按科室挂钩的可填写表单定义。

    schema 存 JSON（字段定义），render_type 区分渲染方式：
      - 'fields'：通用字段表单（文本/数字/单选/勾选等），schema=字段数组
      - 'perio'：牙周组织网格（前端专用组件渲染），schema=网格配置
    """

    __tablename__ = "form_templates"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tenant: Mapped[str] = mapped_column(String(32), nullable=False, server_default="zhiyikang", index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)        # 表名，如「牙周组织表」
    department: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)  # 挂钩科室，如「口腔科」
    render_type: Mapped[str] = mapped_column(String(32), nullable=False, server_default="fields")
    schema: Mapped[str] = mapped_column(Text, nullable=False)             # JSON 字段/网格定义
    description: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="1")
    sort_order: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
