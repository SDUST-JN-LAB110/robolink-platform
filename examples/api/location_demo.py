from datetime import datetime
from common import get, post, user_token


def run():
    token = user_token()
    print(post("/location_push", {"device_id": 1, "x": 120.5, "y": 85.2, "reported_at": datetime.now().isoformat()}, token))
    print(get("/location_get", token, device_id=-1))


if __name__ == "__main__":
    run()

