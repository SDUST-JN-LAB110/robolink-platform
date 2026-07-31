from common import admin_token, delete, get, post, put


def create_channel(token):
    return post("/admin/monitor-channels", {
        "monitor_name": "API 示例监控",
        "webrtc_url": "http://127.0.0.1:8889/api-demo/whep",
        "username": None,
        "password": None,
        "tags": ["示例"],
    }, token)


def run():
    token = admin_token()
    created = create_channel(token)
    print(created)
    put(f"/admin/monitor-channels/{created['id']}", {**created, "password": None, "clear_password": False}, token)
    print(get("/monitor-channels", token))
    # delete(f"/admin/monitor-channels/{created['id']}", token)


if __name__ == "__main__":
    run()

