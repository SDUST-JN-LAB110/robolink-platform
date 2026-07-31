from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.core.exceptions import success
from app.services.dashboard_service import device_status, summary

router = APIRouter(prefix="/dashboard", tags=["中控台"])


@router.get("/summary")
def dashboard_summary(_: object = Depends(get_current_user)):
    return success(summary())


@router.get("/device-status")
def dashboard_device_status(device_id: int, _: object = Depends(get_current_user)):
    return success(device_status(device_id))

