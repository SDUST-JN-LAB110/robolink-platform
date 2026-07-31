from common import get, user_token


def run():
    token = user_token()
    print(get("/dashboard/summary", token))
    print(get("/dashboard/device-status", token, device_id=1))


if __name__ == "__main__":
    run()

