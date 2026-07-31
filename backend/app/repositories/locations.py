from sqlalchemy.orm import Session, joinedload

from app.models import DeviceLocation


def get_location(db: Session, device_id: int) -> DeviceLocation | None:
    return db.query(DeviceLocation).options(joinedload(DeviceLocation.device)).filter(DeviceLocation.device_id == device_id).first()


def list_locations(db: Session) -> list[DeviceLocation]:
    return db.query(DeviceLocation).options(joinedload(DeviceLocation.device)).order_by(DeviceLocation.device_id.asc()).all()

