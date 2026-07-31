from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.exceptions import success
from app.db.session import get_db
from app.schemas.location import LocationPush
from app.services import location_service

router = APIRouter(tags=["位置"])


@router.post("/location_push")
def location_push(payload: LocationPush, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(location_service.push_location(db, payload))


@router.get("/location_get")
def location_get(device_id: int | None = None, _: object = Depends(get_current_user), db: Session = Depends(get_db)):
    return success(location_service.query_locations(db, device_id))

