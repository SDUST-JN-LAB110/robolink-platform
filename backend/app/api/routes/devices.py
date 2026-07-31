from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.core.exceptions import success
from app.core.config import settings
from app.core.exceptions import AppError
from app.db.session import get_db
from app.schemas.device import BatchDeleteRequest, DeviceCreate, DeviceUpdate
from app.schemas.monitor import ImportConfirmRequest
from app.services import device_service

router = APIRouter(tags=["设备"])


async def _read_xlsx(file: UploadFile) -> bytes:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise AppError("只允许上传 .xlsx 文件", 40012, 400)
    content = await file.read()
    if len(content) > settings.upload_max_bytes:
        raise AppError("上传文件超过大小限制", 40013, 400)
    return content


@router.get("/devices")
def list_devices(_: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(device_service.list_devices(db))


@router.get("/devices/{device_id}")
def get_device(device_id: int, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(device_service.get_device_detail(db, device_id))


@router.get("/devices/{device_id}/streams")
def list_streams(device_id: int, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(device_service.list_streams(db, device_id))


@router.post("/admin/devices")
def admin_create_device(payload: DeviceCreate, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(device_service.create_device(db, payload))


@router.put("/admin/devices/{device_id}")
def admin_update_device(device_id: int, payload: DeviceUpdate, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(device_service.update_device(db, device_id, payload))


@router.delete("/admin/devices/{device_id}")
def admin_delete_device(device_id: int, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    device_service.delete_device(db, device_id)
    return success({"deleted": 1})


@router.post("/admin/devices/batch-delete")
def admin_batch_delete_devices(payload: BatchDeleteRequest, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success({"deleted": device_service.batch_delete_devices(db, payload.ids)})


@router.get("/admin/devices/import-template")
def admin_device_template(_: object = Depends(require_admin)):
    return device_service.device_template_response()


@router.post("/admin/devices/import/preview")
async def admin_device_import_preview(file: UploadFile = File(...), _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(device_service.import_preview(db, await _read_xlsx(file)))


@router.post("/admin/devices/import/confirm")
def admin_device_import_confirm(payload: ImportConfirmRequest, _: object = Depends(require_admin), db: Session = Depends(get_db)):
    return success(device_service.import_confirm(db, payload.preview_token, payload.duplicate_strategy))


@router.get("/admin/devices/export")
def admin_export_devices(_: object = Depends(require_admin), db: Session = Depends(get_db)):
    return device_service.export_devices(db)
