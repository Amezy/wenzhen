"""create form_templates and extend exam_reminders (template-driven exam forms)

Revision ID: 019
Revises: 018
"""

import json

from alembic import op
import sqlalchemy as sa

revision = "019"
down_revision = "018"
branch_labels = None
depends_on = None

# 牙周组织表网格配置（前端 'perio' 组件按此渲染）
PERIO_SCHEMA = {
    "arches": [
        {"key": "MAX", "label": "上颌", "teeth": [8, 7, 6, 5, 4, 3, 2, 1, 1, 2, 3, 4, 5, 6, 7, 8]},
        {"key": "MAN", "label": "下颌", "teeth": [8, 7, 6, 5, 4, 3, 2, 1, 1, 2, 3, 4, 5, 6, 7, 8]},
    ],
    # 每颗牙颊侧(B)/舌侧(L)各3个位点
    "sides": [{"key": "B", "label": "颊侧"}, {"key": "L", "label": "舌侧"}],
    "sites_per_side": 3,
    # 每位点填写的指标
    "metrics": [
        {"key": "PD", "label": "探诊深度", "type": "number"},
        {"key": "GR", "label": "龈退缩", "type": "number"},
        {"key": "CAL", "label": "附着丧失", "type": "number"},
        {"key": "BOP", "label": "探诊出血", "type": "bool"},
        {"key": "BI", "label": "出血指数", "type": "number"},
        {"key": "PLQ", "label": "菌斑", "type": "bool"},
    ],
    # 每颗牙一次性指标
    "tooth_metrics": [
        {"key": "MOB", "label": "松动度", "type": "number"},
        {"key": "FURC", "label": "根分叉", "type": "number"},
    ],
    "header_fields": ["姓名", "性别", "年龄", "检查日期", "药物过敏史", "医师"],
}


def upgrade() -> None:
    op.create_table(
        "form_templates",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("tenant", sa.String(32), nullable=False, server_default="zhiyikang"),
        sa.Column("name", sa.String(128), nullable=False),
        sa.Column("department", sa.String(128), nullable=True),
        sa.Column("render_type", sa.String(32), nullable=False, server_default="fields"),
        sa.Column("schema", sa.Text, nullable=False),
        sa.Column("description", sa.String(512), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("1")),
        sa.Column("sort_order", sa.BigInteger, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_form_templates_tenant", "form_templates", ["tenant"])
    op.create_index("ix_form_templates_department", "form_templates", ["department"])

    # exam_reminders 扩展列
    op.add_column("exam_reminders", sa.Column("template_id", sa.BigInteger, nullable=True))
    op.add_column("exam_reminders", sa.Column("form_data", sa.Text, nullable=True))
    op.add_column("exam_reminders", sa.Column("attachments", sa.Text, nullable=True))
    op.create_index("ix_exam_reminders_template_id", "exam_reminders", ["template_id"])

    # 为两个租户各播种一张牙周组织表模板 + 一张通用检查单示例
    generic_schema = {
        "fields": [
            {"key": "item", "label": "检查项目", "type": "text", "required": True},
            {"key": "result", "label": "检查结果", "type": "textarea"},
            {"key": "conclusion", "label": "结论", "type": "textarea"},
            {"key": "advice", "label": "医嘱建议", "type": "textarea"},
        ]
    }
    for tenant in ("zhiyikang", "xiaoyeruchu"):
        # 注意：schema 是 MySQL 保留字，必须用反引号包裹
        op.execute(
            sa.text(
                "INSERT INTO form_templates (tenant, name, department, render_type, `schema`, description, is_active, sort_order) "
                "VALUES (:t, :n, :d, :r, :s, :desc, 1, :o)"
            ).bindparams(
                t=tenant, n="牙周组织检查表", d="口腔科", r="perio",
                s=json.dumps(PERIO_SCHEMA, ensure_ascii=False),
                desc="全口牙周探诊记录（PD/GR/CAL/BOP/BI/菌斑，含松动度、根分叉）", o=1,
            )
        )
        op.execute(
            sa.text(
                "INSERT INTO form_templates (tenant, name, department, render_type, `schema`, description, is_active, sort_order) "
                "VALUES (:t, :n, :d, :r, :s, :desc, 1, :o)"
            ).bindparams(
                t=tenant, n="通用检查单", d=None, r="fields",
                s=json.dumps(generic_schema, ensure_ascii=False),
                desc="适用于多数科室的通用检查记录", o=0,
            )
        )


def downgrade() -> None:
    op.drop_index("ix_exam_reminders_template_id", table_name="exam_reminders")
    op.drop_column("exam_reminders", "attachments")
    op.drop_column("exam_reminders", "form_data")
    op.drop_column("exam_reminders", "template_id")
    op.drop_index("ix_form_templates_department", table_name="form_templates")
    op.drop_index("ix_form_templates_tenant", table_name="form_templates")
    op.drop_table("form_templates")
