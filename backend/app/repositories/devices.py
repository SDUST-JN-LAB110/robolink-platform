from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models import Device, DeviceStream


def list_devices(db: Session) -> list[Device]:
    return db.query(Device).options(joinedload(Device.streams)).order_by(Device.id.asc()).all()


def get_device(db: Session, device_id: int) -> Device | None:
    return db.query(Device).options(joinedload(Device.streams)).filter(Device.id == device_id).first()


def get_device_by_ip(db: Session, device_ip: str) -> Device | None:
    return db.query(Device).filter(Device.device_ip == device_ip).first()


def create_device(db: Session, device: Device) -> Device:
    db.add(device)
    db.flush()
    return device


def delete_devices(db: Session, ids: list[int]) -> int:
    return db.query(Device).filter(Device.id.in_(ids)).delete(synchronize_session=False)


def first_device(db: Session) -> Device | None:
    return db.query(Device).order_by(Device.id.asc()).first()


def get_stream(db: Session, stream_id: int) -> DeviceStream | None:
    return db.query(DeviceStream).options(joinedload(DeviceStream.device)).filter(DeviceStream.id == stream_id).first()

