from datetime import datetime

from app.db.session import SessionLocal
from app.models import AlertAssignment, AlertTaskQueue, Device
from app.services.alert_service import alert_event_process
from app.utils.stream_url import resolve_stream_url
from tests.conftest import auth_header, login


def test_login_and_admin_permission(client):
    user_token = login(client, "user", "user123")
    admin_token = login(client, "admin", "admin123")
    assert client.post("/api/auth/login", json={"username": "user", "password": "bad"}).status_code == 401
    assert client.post("/api/admin/devices", headers=auth_header(user_token), json={"device_name": "X", "device_type": "DOG", "device_ip": "10.0.0.1", "streams": []}).status_code == 403
    assert client.get("/api/devices", headers=auth_header(admin_token)).status_code == 200


def test_device_create_ipv4_stream_uniqueness_and_placeholder(client):
    token = login(client, "admin", "admin123")
    bad = client.post("/api/admin/devices", headers=auth_header(token), json={"device_name": "坏 IP", "device_type": "DOG", "device_ip": "999.1.1.1", "streams": []})
    assert bad.status_code == 422
    duplicate_stream = {
        "device_name": "测试狗",
        "device_type": "DOG",
        "device_ip": "10.0.0.8",
        "streams": [
            {"stream_type": "RGB", "protocol": "WEBRTC", "url_template": "http://{device_ip}:8889/a"},
            {"stream_type": "RGB", "protocol": "WEBRTC", "url_template": "http://{device_ip}:8889/b"},
        ],
    }
    assert client.post("/api/admin/devices", headers=auth_header(token), json=duplicate_stream).status_code == 400
    payload = duplicate_stream | {"streams": [{"stream_type": "RGB", "protocol": "WEBRTC", "url_template": "http://{device_ip}:8889/a"}]}
    created = client.post("/api/admin/devices", headers=auth_header(token), json=payload)
    assert created.status_code == 200
    device_id = created.json()["data"]["id"]
    stream = client.get(f"/api/devices/{device_id}/streams", headers=auth_header(token)).json()["data"][0]
    assert stream["resolved_url"] == "http://10.0.0.8:8889/a"
    assert stream["url_template"] == "http://{device_ip}:8889/a"
    assert resolve_stream_url("http://{device_ip}/x", "1.2.3.4") == "http://1.2.3.4/x"


def test_monitor_channel_optional_credentials_update_clear_and_export(client):
    token = login(client, "admin", "admin123")
    for payload in [
        {"monitor_name": "无鉴权", "webrtc_url": "http://x/a", "username": None, "password": None, "tags": []},
        {"monitor_name": "仅用户名", "webrtc_url": "http://x/b", "username": "u", "password": None, "tags": []},
        {"monitor_name": "仅密码", "webrtc_url": "http://x/c", "username": None, "password": "p", "tags": []},
    ]:
        assert client.post("/api/admin/monitor-channels", headers=auth_header(token), json=payload).status_code == 200
    channels = client.get("/api/monitor-channels", headers=auth_header(token)).json()["data"]
    created = next(item for item in channels if item["webrtc_url"] == "http://x/c")
    assert "password" not in created
    keep = client.put(f"/api/admin/monitor-channels/{created['id']}", headers=auth_header(token), json={"monitor_name": "仅密码2", "webrtc_url": "http://x/c", "username": None, "password": None, "tags": [], "clear_password": False})
    assert keep.json()["data"]["has_password"] is True
    clear = client.put(f"/api/admin/monitor-channels/{created['id']}", headers=auth_header(token), json={"monitor_name": "仅密码3", "webrtc_url": "http://x/c", "username": None, "password": None, "tags": [], "clear_password": True})
    assert clear.json()["data"]["has_password"] is False
    exported = client.get("/api/admin/monitor-channels/export", headers=auth_header(token))
    assert b"monitor123" not in exported.content


def test_monitor_channels_allow_duplicate_webrtc_urls(client):
    token = login(client, "admin", "admin123")
    first = client.post(
        "/api/admin/monitor-channels",
        headers=auth_header(token),
        json={"monitor_name": "测试通道 A", "webrtc_url": "http://same/whep", "tags": []},
    )
    second = client.post(
        "/api/admin/monitor-channels",
        headers=auth_header(token),
        json={"monitor_name": "测试通道 B", "webrtc_url": "http://same/whep", "tags": []},
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_id = first.json()["data"]["id"]
    update = client.put(
        f"/api/admin/monitor-channels/{first_id}",
        headers=auth_header(token),
        json={"monitor_name": "测试通道 A2", "webrtc_url": "http://127.0.0.1:8889/camera/whep", "tags": []},
    )
    assert update.status_code == 200
    repeat_update = client.put(
        f"/api/admin/monitor-channels/{first_id}",
        headers=auth_header(token),
        json={"monitor_name": "测试通道 A3", "webrtc_url": "http://same/whep", "tags": []},
    )
    assert repeat_update.status_code == 200

    channels = client.get("/api/monitor-channels", headers=auth_header(token)).json()["data"]
    assert sum(item["webrtc_url"] == "http://same/whep" for item in channels) >= 2


def test_alert_queue_process_and_location_query(client):
    token = login(client, "user", "user123")
    pushed = client.post("/api/alert_event_push", headers=auth_header(token), json={
        "event_name": "烟雾检测",
        "severity": "HIGH",
        "occurred_at": datetime.now().isoformat(),
        "reporting_device_id": 1,
        "location_text": "A 区",
        "raw_payload": {},
    })
    assert pushed.status_code == 200
    db = SessionLocal()
    try:
        assert db.query(AlertTaskQueue).filter(AlertTaskQueue.alert_event_id == pushed.json()["data"]["alert_event_id"]).first()
        alert_event_process(db)
        assignment = db.query(AlertAssignment).filter(AlertAssignment.alert_event_id == pushed.json()["data"]["alert_event_id"]).first()
        assert assignment.assigned_device_id == db.query(Device).order_by(Device.id.asc()).first().id
    finally:
        db.close()
    assert client.post("/api/location_push", headers=auth_header(token), json={"device_id": 1, "x": 10, "y": 20, "reported_at": datetime.now().isoformat()}).status_code == 200
    all_locations = client.get("/api/location_get", headers=auth_header(token), params={"device_id": -1}).json()["data"]
    assert any(item["device_id"] == 1 for item in all_locations)


def test_batch_delete_requires_admin_password(client):
    token = login(client, "admin", "admin123")
    created = client.post("/api/admin/monitor-channels", headers=auth_header(token), json={"monitor_name": "临时", "webrtc_url": "http://temp/whep", "tags": []}).json()["data"]
    bad = client.post("/api/admin/monitor-channels/batch-delete", headers=auth_header(token), json={"ids": [created["id"]], "current_password": "bad"})
    assert bad.status_code == 403
    ok = client.post("/api/admin/monitor-channels/batch-delete", headers=auth_header(token), json={"ids": [created["id"]], "current_password": "admin123"})
    assert ok.status_code == 200
