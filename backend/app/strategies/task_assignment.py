from app.models import AlertEvent, Device


def select_assignment_device(alert_event: AlertEvent, candidate_devices: list[Device]) -> Device | None:
    """
    当前策略仅用于项目演示，默认分配给 ID 最小的设备。
    未来应在此替换为用户编写的任务分配算法，例如根据设备类型、
    任务能力、设备距离、电量、在线状态、当前负载和优先级完成调度。
    """
    _ = alert_event
    if not candidate_devices:
        return None
    return sorted(candidate_devices, key=lambda item: item.id)[0]

