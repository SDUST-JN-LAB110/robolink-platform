from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.exceptions import success
from app.db.session import get_db
from app.services import device_service, monitor_service

router = APIRouter(prefix="/playback", tags=["播放配置"])


@router.post("/device-streams/{stream_id}/config")
def device_stream_config(stream_id: int, response: Response, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"
    return success(device_service.playback_config(db, stream_id))


@router.post("/monitor-channels/{channel_id}/config")
def monitor_channel_config(channel_id: int, response: Response, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"
    return success(monitor_service.playback_config(db, channel_id))

