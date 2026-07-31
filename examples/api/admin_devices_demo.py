from common import admin_token, delete, get, post, put


def create_device(token):
    return post("/admin/devices", {
        "device_name": "API 示例设备",
        "device_type": "DOG",
        "device_ip": "10.10.10.10",
        "streams": [{"stream_type": "RGB", "protocol": "WEBRTC", "url_template": "http://{device_ip}:8889/rgb/whep"}],
    }, token)


def run():
    token = admin_token()
    created = create_device(token)
    print(created)
    put(f"/admin/devices/{created['id']}", {**created, "streams": []}, token)
    print(get(f"/devices/{created['id']}", token))
    # delete(f"/admin/devices/{created['id']}", token)


if __name__ == "__main__":
    run()

