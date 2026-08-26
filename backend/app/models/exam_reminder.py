from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ExamReminder(Base):
    """检查提醒：医生为患者录入检查信息并设置复查提醒时间，到期在患者端提醒。"""

    __tablename__ = "exam_reminders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tenant: Mapped[str] = mapped_column(String(32), nullable=False, server_default="zhiyikang", index=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    exam_name: Mapped[str] = mapped_column(String(128), nullable=False)  # 检查项目
    exam_info: Mapped[str | None] = mapped_column(Text, nullable=True)   # 检查信息 / 医嘱
    template_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, index=True)  # 关联检查表模板（可空=无表）
    form_data: Mapped[str | None] = mapped_column(Text, nullable=True)   # 按模板填写的 JSON 值
    attachments: Mapped[str | None] = mapped_column(Text, nullable=True) # 扫描/拍照附件 URL（JSON 数组）
    remind_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)  # 提醒时间
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")  # pending/done/cancelled
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    patient = relationship("User", foreign_keys=[patient_id], lazy="noload")
    doctor = relationship("User", foreign_keys=[doctor_id], lazy="noload")
