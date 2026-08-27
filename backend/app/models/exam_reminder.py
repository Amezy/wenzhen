from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ExamReminder(Base):
    """复诊提醒：医生为患者设置复诊时间，到期在患者端提醒复查。

    只管"什么时候提醒患者回来复诊"，不含检查结果/检查表（那在 ExamRecord）。
    """

    __tablename__ = "exam_reminders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tenant: Mapped[str] = mapped_column(String(32), nullable=False, server_default="zhiyikang", index=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    exam_name: Mapped[str] = mapped_column(String(128), nullable=False)  # 复诊事由（如"牙周复查"）
    exam_info: Mapped[str | None] = mapped_column(Text, nullable=True)   # 提醒备注 / 复诊说明
    remind_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)  # 复诊提醒时间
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
