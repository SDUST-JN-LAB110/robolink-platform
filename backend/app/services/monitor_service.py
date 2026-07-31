from io import BytesIO
from uuid import uuid4

from fastapi.responses import Response, StreamingResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.encryption import decrypt_secret, encrypt_secret
from app.core.exceptions import AppError
from app.core.security import verify_password
from app.models import MonitorChannel, User
from app.repositories import monitor_channels as repo
from app.utils.excel import make_workbook, parse_xlsx
from app.utils.preview_frame import extract_preview_frame

MONITOR_HEADERS = ["monitor_name", "webrtc_url", "username", "password", "tags"]
_monitor_previews: dict[str, dict] = {}


def _out(channel: MonitorChannel) -> dict:
    return {
        "id": channel.id,
        "monitor_name": channel.monitor_name,
        "webrtc_url": channel.webrtc_url,
        "tags": channel.tags or [],
        "has_username": bool(channel.username),
        "has_password": bool(channel.encrypted_password),
        "username_status": "已设置" if channel.username else "未设置",
        "password_status": "已设置" if channel.encrypted_password else "未设置",
        "created_at": channel.created_at,
        "updated_at": channel.updated_at,
    }


def list_channels(db: Session) -> list[dict]:
    return [_out(item) for item in repo.list_channels(db)]


def get_channel_or_404(db: Session, channel_id: int) -> MonitorChannel:
    channel = repo.get_channel(db, channel_id)
    if not channel:
        raise AppError("监控通道不存在", 40041, 404)
    return channel


def create_channel(db: Session, payload) -> dict:
    channel = MonitorChannel(
        monitor_name=payload.monitor_name,
        webrtc_url=payload.webrtc_url,
        username=payload.username,
        encrypted_password=encrypt_secret(payload.password),
        tags=payload.tags or [],
    )
    db.add(channel)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError("监控通道保存失败", 40043, 400) from exc
    db.refresh(channel)
    return _out(channel)


def update_channel(db: Session, channel_id: int, payload) -> dict:
    channel = get_channel_or_404(db, channel_id)
    channel.monitor_name = payload.monitor_name
    channel.webrtc_url = payload.webrtc_url
    channel.username = payload.username
    channel.tags = payload.tags or []
    if payload.clear_password:
        channel.encrypted_password = None
    elif payload.password is not None:
        channel.encrypted_password = encrypt_secret(payload.password)
    db.commit()
    db.refresh(channel)
    return _out(channel)


def delete_channel(db: Session, channel_id: int) -> None:
    channel = get_channel_or_404(db, channel_id)
    db.delete(channel)
    db.commit()


def batch_delete_channels(db: Session, ids: list[int], current_password: str, user: User) -> int:
    ids = list(dict.fromkeys(ids))
    if not ids:
        raise AppError("请选择要删除的监控通道", 40044, 400)
    if not verify_password(current_password, user.password_hash):
        raise AppError("当前登录密码错误", 40045, 403)
    deleted = repo.delete_channels(db, ids)
    db.commit()
    return deleted


def playback_config(db: Session, channel_id: int) -> dict:
    channel = get_channel_or_404(db, channel_id)
    password = decrypt_secret(channel.encrypted_password)
    return {
        "url": channel.webrtc_url,
        "protocol": "WEBRTC",
        "username": channel.username,
        "password": password,
        "has_auth": bool(channel.username or password),
    }


def preview_response(db: Session, channel_id: int, frame: int, refresh: bool = False) -> Response:
    channel = get_channel_or_404(db, channel_id)
    data, ok = extract_preview_frame(channel.webrtc_url, f"monitor_{channel.id}", frame, refresh=refresh)
    headers = {
        "X-Preview-Status": "ok" if ok else "unavailable",
        "Cache-Control": "no-store" if refresh else "private, max-age=30",
    }
    return Response(content=data, media_type="image/jpeg", headers=headers)


def template_response() -> StreamingResponse:
    content = make_workbook(MONITOR_HEADERS, [])
    return StreamingResponse(BytesIO(content), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=monitor_channels_template.xlsx"})


def import_preview(db: Session, content: bytes) -> dict:
    rows = parse_xlsx(content, MONITOR_HEADERS)
    items = []
    duplicates = []
    seen_urls: set[str] = set()
    for index, row in enumerate(rows, start=2):
        tags = [item.strip() for item in str(row.get("tags") or "").split(";") if item.strip()]
        item = {
            "row": index,
            "monitor_name": str(row.get("monitor_name") or "").strip(),
            "webrtc_url": str(row.get("webrtc_url") or "").strip(),
            "username": str(row.get("username") or "").strip() or None,
            "password": str(row.get("password") or "").strip() or None,
            "tags": tags,
            "errors": [],
        }
        if not item["monitor_name"]:
            item["errors"].append("monitor_name 必填")
        if not item["webrtc_url"]:
            item["errors"].append("webrtc_url 必填")
        if item["webrtc_url"] and item["webrtc_url"] in seen_urls:
            item["duplicate"] = True
            duplicates.append(item["webrtc_url"])
        else:
            item["duplicate"] = False
        if item["webrtc_url"]:
            seen_urls.add(item["webrtc_url"])
        items.append(item)
    token = str(uuid4())
    _monitor_previews[token] = {"items": items}
    return {"preview_token": token, "items": items, "duplicate_count": len(duplicates), "duplicate_urls": duplicates}


def import_confirm(db: Session, preview_token: str, duplicate_strategy: str) -> dict:
    preview = _monitor_previews.get(preview_token)
    if not preview:
        raise AppError("导入预览已失效", 40046, 400)
    if duplicate_strategy == "cancel":
        _monitor_previews.pop(preview_token, None)
        return {"created": 0, "updated": 0, "skipped": 0}
    created = updated = skipped = 0
    for item in preview["items"]:
        if item["errors"]:
            skipped += 1
            continue
        if item.get("duplicate") and duplicate_strategy == "skip":
            skipped += 1
            continue
        db.add(
            MonitorChannel(
                monitor_name=item["monitor_name"],
                webrtc_url=item["webrtc_url"],
                username=item["username"],
                encrypted_password=encrypt_secret(item["password"]),
                tags=item["tags"],
            )
        )
        created += 1
    db.commit()
    _monitor_previews.pop(preview_token, None)
    return {"created": created, "updated": updated, "skipped": skipped}


def export_channels(db: Session) -> StreamingResponse:
    rows = []
    for channel in repo.list_channels(db):
        rows.append({
            "monitor_name": channel.monitor_name,
            "webrtc_url": channel.webrtc_url,
            "username": channel.username or "",
            "password": "******" if channel.encrypted_password else "",
            "tags": ";".join(channel.tags or []),
        })
    content = make_workbook(MONITOR_HEADERS, rows)
    return StreamingResponse(BytesIO(content), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=monitor_channels.xlsx"})
