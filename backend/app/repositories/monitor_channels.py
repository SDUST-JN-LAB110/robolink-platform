from sqlalchemy.orm import Session

from app.models import MonitorChannel


def list_channels(db: Session) -> list[MonitorChannel]:
    return db.query(MonitorChannel).order_by(MonitorChannel.id.asc()).all()


def get_channel(db: Session, channel_id: int) -> MonitorChannel | None:
    return db.query(MonitorChannel).filter(MonitorChannel.id == channel_id).first()


def get_by_url(db: Session, url: str) -> MonitorChannel | None:
    return db.query(MonitorChannel).filter(MonitorChannel.webrtc_url == url).first()


def delete_channels(db: Session, ids: list[int]) -> int:
    return db.query(MonitorChannel).filter(MonitorChannel.id.in_(ids)).delete(synchronize_session=False)

