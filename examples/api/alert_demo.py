from datetime import datetime
from common import get, post, user_token


def push_alert(token):
    return post("/alert_event_push", {
        "event_name": "示例告警",
        "severity": "HIGH",
        "occurred_at": datetime.now().isoformat(),
        "reporting_device_id": 1,
        "location_text": "示例区域",
        "raw_payload": {},
    }, token)


def run():
    token = user_token()
    print(push_alert(token))
    print(get("/alert_event_get", token, limit=10, all=False))
    print(get("/alert_event_assign_state", token, limit=10, all=False))


if __name__ == "__main__":
    run()

