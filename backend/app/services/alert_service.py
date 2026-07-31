from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models import AlertAssignment, AlertEvent, AlertTaskQueue
from app.repositories import alerts as repo
from app.repositories.devices import get_device, list_devices
from app.schemas.alert import AlertPush
from app.strategies.task_assignment import select_assignment_device


def push_alert(db: Session, payload: AlertPush) -> dict:
    if payload.reporting_device_id and not get_device(db, payload.reporting_device_id):
        raise AppError("上报设备不存在", 40051, 404)
    event = AlertEvent(
        event_name=payload.event_name,
        severity=payload.severity.value,
        occurred_at=payload.occurred_at,
        reporting_device_id=payload.reporting_device_id,
        location_text=payload.location_text,
        raw_payload=payload.raw_payload or {},
    )
    queue = AlertTaskQueue(alert_event=event, queue_status="PENDING", retry_count=0)
    try:
        db.add(event)
        db.add(queue)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {"alert_event_id": event.id, "queue_task_id": queue.id}


def alert_event_process(db: Session) -> bool:
    queue = repo.earliest_pending_queue(db)
    if not queue:
        return False
    try:
        queue.queue_status = "PROCESSING"
        db.flush()
        event = repo.get_event(db, queue.alert_event_id)
        candidate_devices = list_devices(db)
        selected = select_assignment_device(event, candidate_devices) if event else None
        assignment = repo.get_assignment(db, queue.alert_event_id)
        if not assignment:
            assignment = AlertAssignment(alert_event_id=queue.alert_event_id, assignment_status="UNASSIGNED")
            db.add(assignment)
        if selected:
            assignment.assigned_device_id = selected.id
            assignment.assignment_status = "ASSIGNED"
            assignment.assigned_at = datetime.now()
            queue.queue_status = "ASSIGNED"
            queue.error_message = None
        else:
            assignment.assigned_device_id = None
            assignment.assignment_status = "UNASSIGNED"
            queue.queue_status = "PENDING"
            queue.error_message = "暂无可分配设备"
        db.commit()
        return True
    except Exception as exc:
        db.rollback()
        queue = repo.earliest_pending_queue(db)
        if queue:
            queue.retry_count += 1
            queue.queue_status = "FAILED" if queue.retry_count >= 3 else "PENDING"
            queue.error_message = str(exc)[:500]
            db.commit()
        return False


def list_alert_events(db: Session, limit: int, all_items: bool, page: int, page_size: int) -> dict:
    items, total = repo.list_events(db, limit, all_items, page, page_size)
    return {
        "items": [
            {
                "id": item.id,
                "event_name": item.event_name,
                "severity": item.severity,
                "occurred_at": item.occurred_at,
                "reporting_device_id": item.reporting_device_id,
                "reporting_device_name": item.reporting_device.device_name if item.reporting_device else None,
                "location_text": item.location_text,
            }
            for item in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


def list_assignment_state(db: Session, event_id: int | None, limit: int, all_items: bool, page: int, page_size: int) -> dict:
    items, total = repo.list_assignments(db, event_id, limit, all_items, page, page_size)
    return {
        "items": [
            {
                "event_id": item.alert_event_id,
                "event_name": item.alert_event.event_name,
                "assigned_device_id": item.assigned_device_id,
                "assigned_device_name": item.assigned_device.device_name if item.assigned_device else None,
                "assigned_device_type": item.assigned_device.device_type if item.assigned_device else None,
                "assignment_status": item.assignment_status,
                "assigned_at": item.assigned_at,
                "processed_at": item.processed_at,
            }
            for item in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }

