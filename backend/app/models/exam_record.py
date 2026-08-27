from datetime import date, datetime, timezone

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ExamRecord(Base):
    """检查记录：医生录入本次检查结果（检查项目 + 表单数据 + 拍照存档）。

    与 ExamReminder（复诊提醒）职责分离：本表只记录"查了什么、结果如何"，不含提醒时间。
    """

    __tablename__ = "exam_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tenant: Mapped[str] = mapped_column(String(32), nullable=False, server_default="zhiyikang", index=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)

    exam_name: Mapped[str] = mapped_column(String(128), nullable=False)          # 检查项目
    exam_date: Mapped[date | None] = mapped_column(Date, nullable=True)          # 检查日期
    result_summary: Mapped[str | None] = mapped_column(Text, nullable=True)      # 检查结果/结论摘要
    template_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, index=True)  # 关联检查表模板（可空）
    form_data: Mapped[str | None] = mapped_column(Text, nullable=True)           # 按模板填写的 JSON 值（如牙周表）
    attachments: Mapped[str | None] = mapped_column(Text, nullable=True)         # 拍照存档 URL（JSON 数组）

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
