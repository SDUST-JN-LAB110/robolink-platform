from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models import DeviceLocation
from app.repositories.devices import get_device
from app.repositories.locations import get_location, list_locations
from app.schemas.location import LocationPush


def push_location(db: Session, payload: LocationPush) -> dict:
    device = get_device(db, payload.device_id)
    if not device:
        raise AppError("设备不存在", 40031, 404)
    location = get_location(db, payload.device_id)
    if location:
        location.x = payload.x
        location.y = payload.y
        location.reported_at = payload.reported_at
    else:
        location = DeviceLocation(device_id=payload.device_id, x=payload.x, y=payload.y, reported_at=payload.reported_at)
        db.add(location)
    db.commit()
    return {"device_id": payload.device_id, "saved": True}


def query_locations(db: Session, device_id: int | None) -> list[dict]:
    locations = list_locations(db) if device_id in (None, -1) else [get_location(db, device_id)]
    return [
        {
            "device_id": item.device_id,
            "device_name": item.device.device_name,
            "device_type": item.device.device_type,
            "x": item.x,
            "y": item.y,
            "reported_at": item.reported_at,
        }
        for item in locations
        if item is not None
    ]

