"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-31
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("username", sa.String(64), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("role", sa.String(16), nullable=False), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_table("devices", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("device_name", sa.String(128), nullable=False), sa.Column("device_type", sa.String(32), nullable=False), sa.Column("device_ip", sa.String(45), nullable=False), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_devices_device_ip", "devices", ["device_ip"], unique=True)
    op.create_index("ix_devices_device_type", "devices", ["device_type"])
    op.create_table("monitor_channels", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("monitor_name", sa.String(128), nullable=False), sa.Column("webrtc_url", sa.String(512), nullable=False), sa.Column("username", sa.String(128)), sa.Column("encrypted_password", sa.String(512)), sa.Column("tags", sa.JSON()), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_monitor_channels_webrtc_url", "monitor_channels", ["webrtc_url"])
    op.create_table("device_streams", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("device_id", sa.Integer(), sa.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False), sa.Column("stream_type", sa.String(32), nullable=False), sa.Column("url_template", sa.String(512), nullable=False), sa.Column("protocol", sa.String(16), nullable=False), sa.Column("username", sa.String(128)), sa.Column("encrypted_password", sa.String(512)), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.UniqueConstraint("device_id", "stream_type", name="uq_device_stream_type"))
    op.create_index("ix_device_streams_device_id", "device_streams", ["device_id"])
    op.create_table("alert_events", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("event_name", sa.String(128), nullable=False), sa.Column("severity", sa.String(16), nullable=False), sa.Column("occurred_at", sa.DateTime(), nullable=False), sa.Column("reporting_device_id", sa.Integer(), sa.ForeignKey("devices.id", ondelete="SET NULL")), sa.Column("location_text", sa.String(255)), sa.Column("raw_payload", sa.JSON()), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_alert_events_occurred_at", "alert_events", ["occurred_at"])
    op.create_table("alert_task_queue", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("alert_event_id", sa.Integer(), sa.ForeignKey("alert_events.id", ondelete="CASCADE"), nullable=False), sa.Column("queue_status", sa.String(24), nullable=False), sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"), sa.Column("error_message", sa.Text()), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_alert_task_queue_queue_status", "alert_task_queue", ["queue_status"])
    op.create_table("alert_assignments", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("alert_event_id", sa.Integer(), sa.ForeignKey("alert_events.id", ondelete="CASCADE"), nullable=False, unique=True), sa.Column("assigned_device_id", sa.Integer(), sa.ForeignKey("devices.id", ondelete="SET NULL")), sa.Column("assignment_status", sa.String(24), nullable=False), sa.Column("assigned_at", sa.DateTime()), sa.Column("processed_at", sa.DateTime()), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_alert_assignments_assignment_status", "alert_assignments", ["assignment_status"])
    op.create_table("device_locations", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("device_id", sa.Integer(), sa.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, unique=True), sa.Column("x", sa.Float(), nullable=False), sa.Column("y", sa.Float(), nullable=False), sa.Column("reported_at", sa.DateTime(), nullable=False))
    op.create_index("ix_device_locations_device_id", "device_locations", ["device_id"])


def downgrade() -> None:
    op.drop_table("device_locations")
    op.drop_table("alert_assignments")
    op.drop_table("alert_task_queue")
    op.drop_table("alert_events")
    op.drop_table("device_streams")
    op.drop_table("monitor_channels")
    op.drop_table("devices")
    op.drop_table("users")
