from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.encryption import encrypt_secret
from app.core.security import hash_password
from app.db.session import SessionLocal, engine
from app.models import AlertEvent, AlertTaskQueue, Device, DeviceLocation, DeviceStream, MonitorChannel, User
from app.db.base import Base


def ensure_monitor_url_index_allows_duplicates() -> None:
    if engine.url.get_backend_name() != "sqlite":
        return
    with engine.begin() as conn:
        indexes = conn.execute(text("PRAGMA index_list('monitor_channels')")).mappings().all()
        unique_index_exists = any(
            index["name"] == "ix_monitor_channels_webrtc_url" and index["unique"]
            for index in indexes
        )
        if not unique_index_exists:
            return
        conn.execute(text("DROP INDEX IF EXISTS ix_monitor_channels_webrtc_url"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_monitor_channels_webrtc_url ON monitor_channels (webrtc_url)"))


def init_db(db: Session) -> None:
    if not db.query(User).filter(User.username == "user").first():
        db.add(User(username="user", password_hash=hash_password("user123"), role="USER"))
    if not db.query(User).filter(User.username == "admin").first():
        db.add(User(username="admin", password_hash=hash_password("admin123"), role="ADMIN"))

    if db.query(Device).count() == 0:
        devices = [
            Device(device_name="机械狗 A", device_type="DOG", device_ip="192.168.1.101"),
            Device(device_name="机械狗 B", device_type="DOG", device_ip="192.168.1.102"),
            Device(device_name="巡检车 1", device_type="AUTO_CAR", device_ip="192.168.1.201"),
        ]
        devices[0].streams = [
            DeviceStream(stream_type="RGB", protocol="WEBRTC", url_template="http://{device_ip}:8889/rgb/whep"),
            DeviceStream(stream_type="INFRARED", protocol="WEBRTC", url_template="http://{device_ip}:8889/infrared/whep", username="viewer", encrypted_password=encrypt_secret("stream123")),
        ]
        devices[1].streams = [DeviceStream(stream_type="RGB", protocol="HTTP", url_template="http://{device_ip}:8080/live.mp4")]
        db.add_all(devices)
        db.flush()
        db.add_all([
            DeviceLocation(device_id=devices[0].id, x=120.5, y=86.2, reported_at=datetime.now()),
            DeviceLocation(device_id=devices[1].id, x=260.0, y=160.0, reported_at=datetime.now()),
            DeviceLocation(device_id=devices[2].id, x=420.0, y=210.0, reported_at=datetime.now()),
        ])

    if db.query(MonitorChannel).count() == 0:
        db.add_all([
            MonitorChannel(monitor_name="厂区东门", webrtc_url="http://127.0.0.1:8889/east/whep", tags=["厂区", "东门"]),
            MonitorChannel(monitor_name="厂区南门", webrtc_url="http://127.0.0.1:8889/south/whep", username="viewer", tags=["厂区", "南门"]),
            MonitorChannel(monitor_name="仓储通道", webrtc_url="http://127.0.0.1:8889/store/whep", encrypted_password=encrypt_secret("monitor123"), tags=["仓储"]),
            MonitorChannel(monitor_name="充电区域", webrtc_url="http://127.0.0.1:8889/charge/whep", tags=["充电区", "重点"]),
        ])

    if db.query(AlertEvent).count() == 0:
        base = datetime.now() - timedelta(minutes=30)
        alerts = [
            AlertEvent(event_name="明火检测", severity="HIGH", occurred_at=base, reporting_device_id=1, location_text="化工区 A", raw_payload={}),
            AlertEvent(event_name="人员越界", severity="MEDIUM", occurred_at=base + timedelta(minutes=8), reporting_device_id=2, location_text="仓储区 B", raw_payload={}),
            AlertEvent(event_name="设备离线", severity="LOW", occurred_at=base + timedelta(minutes=16), reporting_device_id=3, location_text="充电区域", raw_payload={}),
        ]
        db.add_all(alerts)
        db.flush()
        db.add_all([AlertTaskQueue(alert_event_id=alert.id, queue_status="PENDING", retry_count=0) for alert in alerts])
    db.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_monitor_url_index_allows_duplicates()
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
