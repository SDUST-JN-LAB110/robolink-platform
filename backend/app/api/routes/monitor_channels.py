from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.core.config import settings
from app.core.exceptions import AppError, success
from app.db.session import get_db
from app.models import User
from app.schemas.device import BatchDeleteRequest
from app.schemas.monitor import ImportConfirmRequest, MonitorChannelCreate, MonitorChannelUpdate
from app.services import monitor_service

router = APIRouter(tags=["监控通道"])


async def _read_xlsx(file: UploadFile) -> bytes:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise AppError("只允许上传 .xlsx 文件", 40012, 400)
    content = await file.read()
    if len(content) > settings.upload_max_bytes:
        raise AppError("上传文件超过大小限制", 40013, 400)
    return content


@router.get("/monitor-channels")
def list_monitor_channels(_: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(monitor_service.list_channels(db))


@router.get("/monitor-channels/{channel_id}/preview")
def monitor_preview(channel_id: int, frame: int = 10, refresh: bool = False, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return monitor_service.preview_response(db, channel_id, frame, refresh=refresh)


@router.post("/admin/monitor-channels")
def create_monitor_channel(payload: MonitorChannelCreate, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(monitor_service.create_channel(db, payload))


@router.put("/admin/monitor-channels/{channel_id}")
def update_monitor_channel(channel_id: int, payload: MonitorChannelUpdate, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(monitor_service.update_channel(db, channel_id, payload))


@router.delete("/admin/monitor-channels/{channel_id}")
def delete_monitor_channel(channel_id: int, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    monitor_service.delete_channel(db, channel_id)
    return success({"deleted": 1})


@router.post("/admin/monitor-channels/batch-delete")
def batch_delete_monitor_channels(payload: BatchDeleteRequest, user: User = Depends(require_admin), db: Session = Depends(get_db)):
    return success({"deleted": monitor_service.batch_delete_channels(db, payload.ids, payload.current_password or "", user)})


@router.get("/admin/monitor-channels/import-template")
def monitor_import_template(_: object = Depends(require_admin)):
    return monitor_service.template_response()


@router.post("/admin/monitor-channels/import/preview")
async def monitor_import_preview(file: UploadFile = File(...), _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(monitor_service.import_preview(db, await _read_xlsx(file)))


@router.post("/admin/monitor-channels/import/confirm")
def monitor_import_confirm(payload: ImportConfirmRequest, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(monitor_service.import_confirm(db, payload.preview_token, payload.duplicate_strategy))


@router.get("/admin/monitor-channels/export")
def monitor_export(_: object = Depends(require_admin), db: Session = Depends(get_db)):
    return monitor_service.export_channels(db)
