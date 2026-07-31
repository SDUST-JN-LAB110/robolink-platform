"""allow duplicate monitor channel WebRTC URLs

Revision ID: 0002_allow_duplicate_monitor_urls
Revises: 0001_initial
Create Date: 2026-07-31
"""

from alembic import op

revision = "0002_allow_duplicate_monitor_urls"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_index("ix_monitor_channels_webrtc_url", table_name="monitor_channels")
    op.create_index("ix_monitor_channels_webrtc_url", "monitor_channels", ["webrtc_url"])


def downgrade() -> None:
    op.drop_index("ix_monitor_channels_webrtc_url", table_name="monitor_channels")
    op.create_index("ix_monitor_channels_webrtc_url", "monitor_channels", ["webrtc_url"], unique=True)
