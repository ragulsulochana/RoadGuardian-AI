"""Add refresh token persistence for auth rotation.

Revision ID: 20260803_0002
Revises: 20260803_0001
Create Date: 2026-08-03 17:20:00
"""

from alembic import op


revision = "20260803_0002"
down_revision = "20260803_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE refresh_tokens (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_family UUID NOT NULL,
            token_hash VARCHAR(128) NOT NULL,
            user_agent VARCHAR(512),
            ip_address VARCHAR(64),
            expires_at TIMESTAMPTZ NOT NULL,
            last_used_at TIMESTAMPTZ,
            revoked_at TIMESTAMPTZ,
            replaced_by_token_id UUID REFERENCES refresh_tokens(id) ON DELETE SET NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT uq_refresh_tokens_token_hash UNIQUE (token_hash)
        );

        CREATE INDEX ix_refresh_tokens_user_id ON refresh_tokens (user_id);
        CREATE INDEX ix_refresh_tokens_token_family ON refresh_tokens (token_family);
        CREATE INDEX ix_refresh_tokens_expires_at ON refresh_tokens (expires_at);
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS refresh_tokens;")
