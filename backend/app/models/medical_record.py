from datetime import date, datetime, timezone

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MedicalRecord(Base):
    """门诊病历：医生为患者书写、归档，患者可查看多份。

    对齐赵堃初诊病历模板：基本信息 + 主诉/现病史/既往史/检查/诊断/治疗计划/处置/医嘱 + 医师签名。
    不含医院抬头（前端显示时也不加），面向的是「保存本次就诊记录」的场景。
    """

    __tablename__ = "medical_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tenant: Mapped[str] = mapped_column(String(32), nullable=False, server_default="zhiyikang", index=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)

    # 基本信息（都可空，医生按需填）
    patient_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    patient_gender: Mapped[str | None] = mapped_column(String(8), nullable=True)
    patient_age: Mapped[str | None] = mapped_column(String(16), nullable=True)
    card_no: Mapped[str | None] = mapped_column(String(32), nullable=True)
    department: Mapped[str | None] = mapped_column(String(64), nullable=True)
    visit_date: Mapped[date | None] = mapped_column(Date, nullable=True)  # 挂号/就诊日期

    # 病历正文（对齐模板 8 项，均自由文本）
    chief_complaint: Mapped[str | None] = mapped_column(Text, nullable=True)   # 主诉
    present_illness: Mapped[str | None] = mapped_column(Text, nullable=True)   # 现病史
    past_history: Mapped[str | None] = mapped_column(Text, nullable=True)      # 既往史
    examination: Mapped[str | None] = mapped_column(Text, nullable=True)       # 检查
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)         # 诊断
    treatment_plan: Mapped[str | None] = mapped_column(Text, nullable=True)    # 治疗计划
    disposal: Mapped[str | None] = mapped_column(Text, nullable=True)          # 处置
    advice: Mapped[str | None] = mapped_column(Text, nullable=True)            # 医嘱

    # 签名（写医生姓名或职称，用文本存足够；后续如需真实电子签名再加图）
    doctor_signature: Mapped[str | None] = mapped_column(String(64), nullable=True)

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
