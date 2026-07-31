from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.exceptions import success
from app.db.session import get_db
from app.schemas.alert import AlertPush
from app.services import alert_service

router = APIRouter(tags=["告警"])


@router.post("/alert_event_push")
def alert_push(payload: AlertPush, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(alert_service.push_alert(db, payload))


@router.get("/alert_event_get")
def alert_get(limit: int = 10, all: bool = False, page: int = 1, page_size: int = 20, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(alert_service.list_alert_events(db, limit, all, page, page_size))


@router.get("/alert_event_assign_state")
def alert_assign_state(event_id: int | None = None, limit: int = 10, all: bool = False, page: int = 1, page_size: int = 20, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(alert_service.list_assignment_state(db, event_id, limit, all, page, page_size))

