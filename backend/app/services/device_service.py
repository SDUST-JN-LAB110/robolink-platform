from io import BytesIO
from uuid import uuid4

from fastapi.responses import StreamingResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.encryption import decrypt_secret, encrypt_secret
from app.core.exceptions import AppError
from app.models import Device, DeviceStream
from app.repositories import devices as repo
from app.schemas.device import DeviceCreate, DeviceStreamBase, DeviceStreamUpdate, DeviceUpdate
from app.utils.excel import make_workbook, parse_xlsx
from app.utils.stream_url import resolve_stream_url

DEVICE_HEADERS = [
    "device_name",
    "device_type",
    "device_ip",
    "rgb_url",
    "rgb_username",
    "rgb_password",
    "infrared_url",
    "infrared_username",
    "infrared_password",
    "depth_url",
    "depth_username",
    "depth_password",
    "radar_url",
    "radar_username",
    "radar_password",
]
_device_previews: dict[str, dict] = {}


def _stream_to_out(stream: DeviceStream) -> dict:
    return {
        "id": stream.id,
        "device_id": stream.device_id,
        "stream_type": stream.stream_type,
        "url_template": stream.url_template,
        "resolved_url": resolve_stream_url(stream.url_template, stream.device.device_ip),
        "protocol": stream.protocol,
        "has_username": bool(stream.username),
        "has_password": bool(stream.encrypted_password),
        "username_status": "已设置" if stream.username else "未设置",
        "password_status": "已设置" if stream.encrypted_password else "未设置",
    }


def _device_to_out(device: Device, detail: bool = False) -> dict:
    data = {
        "id": device.id,
        "device_name": device.device_name,
        "device_type": device.device_type,
        "device_ip": device.device_ip,
        "created_at": device.created_at,
        "updated_at": device.updated_at,
        "stream_count": len(device.streams),
    }
    if detail:
        data["streams"] = [_stream_to_out(item) for item in sorted(device.streams, key=lambda s: s.id)]
    return data


def list_devices(db: Session) -> list[dict]:
    return [_device_to_out(item) for item in repo.list_devices(db)]


def get_device_detail(db: Session, device_id: int) -> dict:
    device = repo.get_device(db, device_id)
    if not device:
        raise AppError("设备不存在", 40031, 404)
    return _device_to_out(device, True)


def list_streams(db: Session, device_id: int) -> list[dict]:
    device = repo.get_device(db, device_id)
    if not device:
        raise AppError("设备不存在", 40031, 404)
    order = {"RGB": 0, "INFRARED": 1, "DEPTH": 2, "RADAR": 3}
    return [_stream_to_out(item) for item in sorted(device.streams, key=lambda s: order.get(s.stream_type, 99))]


def _ensure_unique_stream_types(streams) -> None:
    stream_types = [item.stream_type for item in streams]
    if len(stream_types) != len(set(stream_types)):
        raise AppError("同一设备的同一种视频流只能配置一条", 40032, 400)


def _build_stream(payload: DeviceStreamBase | DeviceStreamUpdate) -> DeviceStream:
    return DeviceStream(
        stream_type=payload.stream_type.value,
        url_template=payload.url_template,
        protocol=payload.protocol.value,
        username=payload.username,
        encrypted_password=encrypt_secret(payload.password),
    )


def create_device(db: Session, payload: DeviceCreate) -> dict:
    _ensure_unique_stream_types(payload.streams)
    if repo.get_device_by_ip(db, payload.device_ip):
        raise AppError("设备 IP 已存在", 40033, 400)
    device = Device(device_name=payload.device_name, device_type=payload.device_type.value, device_ip=payload.device_ip)
    device.streams = [_build_stream(item) for item in payload.streams]
    try:
        repo.create_device(db, device)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError("设备保存失败，可能存在重复数据", 40034, 400) from exc
    return get_device_detail(db, device.id)


def update_device(db: Session, device_id: int, payload: DeviceUpdate) -> dict:
    _ensure_unique_stream_types(payload.streams)
    device = repo.get_device(db, device_id)
    if not device:
        raise AppError("设备不存在", 40031, 404)
    duplicate = repo.get_device_by_ip(db, payload.device_ip)
    if duplicate and duplicate.id != device_id:
        raise AppError("设备 IP 已存在", 40033, 400)
    device.device_name = payload.device_name
    device.device_type = payload.device_type.value
    device.device_ip = payload.device_ip
    existing = {stream.id: stream for stream in device.streams}
    device.streams.clear()
    db.flush()
    for item in payload.streams:
        old = existing.get(item.id) if item.id else None
        stream = DeviceStream(
            stream_type=item.stream_type.value,
            url_template=item.url_template,
            protocol=item.protocol.value,
            username=item.username,
            encrypted_password=None if item.clear_password else encrypt_secret(item.password) if item.password is not None else old.encrypted_password if old else None,
        )
        device.streams.append(stream)
    db.commit()
    return get_device_detail(db, device.id)


def delete_device(db: Session, device_id: int) -> None:
    device = repo.get_device(db, device_id)
    if not device:
        raise AppError("设备不存在", 40031, 404)
    db.delete(device)
    db.commit()


def batch_delete_devices(db: Session, ids: list[int]) -> int:
    ids = list(dict.fromkeys(ids))
    if not ids:
        raise AppError("请选择要删除的设备", 40035, 400)
    deleted = repo.delete_devices(db, ids)
    db.commit()
    return deleted


def playback_config(db: Session, stream_id: int) -> dict:
    stream = repo.get_stream(db, stream_id)
    if not stream:
        raise AppError("视频流不存在", 40036, 404)
    password = decrypt_secret(stream.encrypted_password)
    return {
        "url": resolve_stream_url(stream.url_template, stream.device.device_ip),
        "protocol": stream.protocol,
        "username": stream.username,
        "password": password,
        "has_auth": bool(stream.username or password),
    }


def device_template_response() -> StreamingResponse:
    content = make_workbook(DEVICE_HEADERS, [])
    return StreamingResponse(BytesIO(content), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=devices_template.xlsx"})


def export_devices(db: Session) -> StreamingResponse:
    rows = []
    for device in repo.list_devices(db):
        row = {"device_name": device.device_name, "device_type": device.device_type, "device_ip": device.device_ip}
        for stream in device.streams:
            key = {"RGB": "rgb", "INFRARED": "infrared", "DEPTH": "depth", "RADAR": "radar"}[stream.stream_type]
            row[f"{key}_url"] = stream.url_template
            row[f"{key}_username"] = stream.username or ""
            row[f"{key}_password"] = "******" if stream.encrypted_password else ""
        rows.append(row)
    content = make_workbook(DEVICE_HEADERS, rows)
    return StreamingResponse(BytesIO(content), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=devices.xlsx"})


def import_preview(db: Session, content: bytes) -> dict:
    rows = parse_xlsx(content, DEVICE_HEADERS)
    items = []
    duplicates = []
    allowed_types = {"DOG", "DRONE", "HUMANOID", "AUTO_CAR"}
    for index, row in enumerate(rows, start=2):
        item = {key: (str(row.get(key) or "").strip() or None) for key in DEVICE_HEADERS}
        item["row"] = index
        item["errors"] = []
        item["duplicate"] = False
        if not item["device_name"]:
            item["errors"].append("device_name 必填")
        if item["device_type"] not in allowed_types:
            item["errors"].append("device_type 不合法")
        if not item["device_ip"]:
            item["errors"].append("device_ip 必填")
        elif repo.get_device_by_ip(db, item["device_ip"]):
            item["duplicate"] = True
            duplicates.append(item["device_ip"])
        items.append(item)
    token = str(uuid4())
    _device_previews[token] = {"items": items}
    return {"preview_token": token, "items": items, "duplicate_count": len(duplicates), "duplicate_ips": duplicates}


def import_confirm(db: Session, preview_token: str, duplicate_strategy: str) -> dict:
    preview = _device_previews.get(preview_token)
    if not preview:
        raise AppError("导入预览已失效", 40046, 400)
    if duplicate_strategy == "cancel":
        _device_previews.pop(preview_token, None)
        return {"created": 0, "updated": 0, "skipped": 0}
    created = updated = skipped = 0
    stream_map = [
        ("RGB", "rgb"),
        ("INFRARED", "infrared"),
        ("DEPTH", "depth"),
        ("RADAR", "radar"),
    ]
    for item in preview["items"]:
        if item["errors"]:
            skipped += 1
            continue
        existing = repo.get_device_by_ip(db, item["device_ip"])
        if existing and duplicate_strategy == "skip":
            skipped += 1
            continue
        device = existing or Device(device_name=item["device_name"], device_type=item["device_type"], device_ip=item["device_ip"])
        device.device_name = item["device_name"]
        device.device_type = item["device_type"]
        device.device_ip = item["device_ip"]
        device.streams.clear()
        db.add(device)
        db.flush()
        for stream_type, key in stream_map:
            url = item.get(f"{key}_url")
            if url:
                device.streams.append(DeviceStream(
                    stream_type=stream_type,
                    protocol="WEBRTC",
                    url_template=url,
                    username=item.get(f"{key}_username"),
                    encrypted_password=encrypt_secret(item.get(f"{key}_password")),
                ))
        if existing:
            updated += 1
        else:
            created += 1
    db.commit()
    _device_previews.pop(preview_token, None)
    return {"created": created, "updated": updated, "skipped": skipped}
