from sqlalchemy.orm import Session, joinedload

from app.models import AlertAssignment, AlertEvent, AlertTaskQueue


def get_event(db: Session, event_id: int) -> AlertEvent | None:
    return db.query(AlertEvent).filter(AlertEvent.id == event_id).first()


def list_events(db: Session, limit: int, all_items: bool, page: int = 1, page_size: int = 20) -> tuple[list[AlertEvent], int]:
    query = db.query(AlertEvent).options(joinedload(AlertEvent.reporting_device)).order_by(AlertEvent.occurred_at.desc(), AlertEvent.created_at.desc())
    total = query.count()
    if all_items:
        return query.offset((page - 1) * page_size).limit(page_size).all(), total
    return query.limit(limit).all(), min(total, limit)


def earliest_pending_queue(db: Session) -> AlertTaskQueue | None:
    return (
        db.query(AlertTaskQueue)
        .filter(AlertTaskQueue.queue_status == "PENDING")
        .order_by(AlertTaskQueue.created_at.asc(), AlertTaskQueue.id.asc())
        .first()
    )


def get_assignment(db: Session, event_id: int) -> AlertAssignment | None:
    return db.query(AlertAssignment).filter(AlertAssignment.alert_event_id == event_id).first()


def list_assignments(db: Session, event_id: int | None, limit: int, all_items: bool, page: int = 1, page_size: int = 20):
    query = db.query(AlertAssignment).options(
        joinedload(AlertAssignment.alert_event), joinedload(AlertAssignment.assigned_device)
    )
    if event_id:
        query = query.filter(AlertAssignment.alert_event_id == event_id)
    query = query.order_by(AlertAssignment.created_at.desc(), AlertAssignment.id.desc())
    total = query.count()
    if all_items:
        return query.offset((page - 1) * page_size).limit(page_size).all(), total
    return query.limit(limit).all(), min(total, limit)

