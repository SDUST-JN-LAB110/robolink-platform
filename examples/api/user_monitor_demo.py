from pathlib import Path
import requests
from common import BASE_URL, get, headers, user_token


def run():
    token = user_token()
    channels = get("/monitor-channels", token)
    print(channels)
    if channels:
        response = requests.get(f"{BASE_URL}/monitor-channels/{channels[0]['id']}/preview", headers=headers(token), timeout=10)
        response.raise_for_status()
        Path("monitor_preview.jpg").write_bytes(response.content)
        print("已保存：monitor_preview.jpg")


if __name__ == "__main__":
    run()

