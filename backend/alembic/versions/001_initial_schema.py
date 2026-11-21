"""Initial schema migration: create NEXUS tables

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-21 23:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.types import JSON

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Users
    op.create_table(
        'users',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)

    # 2. Investigations
    op.create_table(
        'investigations',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_reference', sa.String(length=64), nullable=False, unique=True),
        sa.Column('user_id', sa.String(length=36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('business_name', sa.String(length=255), nullable=False),
        sa.Column('business_description', sa.Text(), nullable=False),
        sa.Column('target_location', sa.String(length=255), nullable=False),
        sa.Column('country', sa.String(length=100), nullable=True),
        sa.Column('business_category', sa.String(length=100), nullable=False),
        sa.Column('investment_budget', sa.Numeric(precision=15, scale=2), nullable=False),
        sa.Column('investment_currency', sa.String(length=10), nullable=False, default='USD'),
        sa.Column('expected_business_scale', sa.String(length=50), nullable=False, default='SMALL'),
        sa.Column('additional_information', sa.Text(), nullable=True),
        sa.Column('target_audience', sa.String(length=500), nullable=True),
        sa.Column('investigation_status', sa.String(length=50), nullable=False, default='PENDING_DISPATCH'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )
    op.create_index('ix_investigations_reference', 'investigations', ['investigation_reference'], unique=True)
    op.create_index('ix_investigations_status', 'investigations', ['investigation_status'])
    op.create_index('idx_investigation_status_created', 'investigations', ['investigation_status', 'created_at'])

    # 3. Agent Executions
    op.create_table(
        'agent_executions',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('agent_id', sa.String(length=100), nullable=False),
        sa.Column('execution_status', sa.String(length=50), nullable=False, default='PENDING'),
        sa.Column('current_task', sa.String(length=255), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )
    op.create_index('ix_agent_executions_investigation_id', 'agent_executions', ['investigation_id'])
    op.create_index('idx_agent_exec_inv_agent', 'agent_executions', ['investigation_id', 'agent_id'])

    # 4. Agent Findings
    op.create_table(
        'agent_findings',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('finding_reference', sa.String(length=64), nullable=False, unique=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('agent_execution_id', sa.String(length=36), sa.ForeignKey('agent_executions.id', ondelete='SET NULL'), nullable=True),
        sa.Column('agent_id', sa.String(length=100), nullable=False),
        sa.Column('finding_type', sa.String(length=100), nullable=False),
        sa.Column('domain', sa.String(length=150), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('evidence', JSON, nullable=False),
        sa.Column('calculations', JSON, nullable=True),
        sa.Column('assumptions', JSON, nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('uncertainty_explanation', sa.Text(), nullable=True),
        sa.Column('risk_category', sa.String(length=50), nullable=False, default='MEDIUM'),
        sa.Column('suggested_next_action', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )
    op.create_index('ix_agent_findings_reference', 'agent_findings', ['finding_reference'], unique=True)
    op.create_index('idx_findings_inv_agent', 'agent_findings', ['investigation_id', 'agent_id'])
    op.create_index('idx_findings_risk', 'agent_findings', ['risk_category'])

    # 5. Agent Messages
    op.create_table(
        'agent_messages',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sender_agent_id', sa.String(length=100), nullable=False),
        sa.Column('recipient_agent_id', sa.String(length=100), nullable=True),
        sa.Column('message_type', sa.String(length=100), nullable=False),
        sa.Column('subject', sa.String(length=255), nullable=False),
        sa.Column('message_content', JSON, nullable=False),
        sa.Column('related_finding_id', sa.String(length=36), nullable=True),
        sa.Column('message_status', sa.String(length=50), nullable=False, default='DELIVERED'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )
    op.create_index('idx_agent_msgs_inv_recipient', 'agent_messages', ['investigation_id', 'recipient_agent_id'])

    # 6. Evidence Sources
    op.create_table(
        'evidence_sources',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('finding_id', sa.String(length=36), sa.ForeignKey('agent_findings.id', ondelete='SET NULL'), nullable=True),
        sa.Column('agent_id', sa.String(length=100), nullable=False),
        sa.Column('source_title', sa.String(length=255), nullable=False),
        sa.Column('source_url', sa.Text(), nullable=False),
        sa.Column('source_domain', sa.String(length=150), nullable=False),
        sa.Column('source_type', sa.String(length=50), nullable=False, default='WEB_PAGE'),
        sa.Column('source_excerpt', sa.Text(), nullable=True),
        sa.Column('publication_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )

    # 7. LLM Usage Records
    op.create_table(
        'llm_usage_records',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('agent_id', sa.String(length=100), nullable=True),
        sa.Column('provider', sa.String(length=50), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('input_tokens', sa.Integer(), nullable=False, default=0),
        sa.Column('output_tokens', sa.Integer(), nullable=False, default=0),
        sa.Column('total_tokens', sa.Integer(), nullable=False, default=0),
        sa.Column('estimated_cost', sa.Numeric(precision=10, scale=6), nullable=False, default=0.0),
        sa.Column('request_status', sa.String(length=50), nullable=False, default='SUCCESS'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )

    # 8. Generated Reports
    op.create_table(
        'generated_reports',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('investigation_id', sa.String(length=36), sa.ForeignKey('investigations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('report_type', sa.String(length=100), nullable=False, default='FEASIBILITY_ASSESSMENT'),
        sa.Column('report_title', sa.String(length=255), nullable=False),
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('report_status', sa.String(length=50), nullable=False, default='GENERATED'),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )


def downgrade() -> None:
    op.drop_table('generated_reports')
    op.drop_table('llm_usage_records')
    op.drop_table('evidence_sources')
    op.drop_table('agent_messages')
    op.drop_table('agent_findings')
    op.drop_table('agent_executions')
    op.drop_table('investigations')
    op.drop_table('users')
