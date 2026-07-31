from common import get, user_token


def run():
    token = user_token()
    devices = get("/devices", token)
    print(devices)
    if devices:
        print(get(f"/devices/{devices[0]['id']}", token))
        print(get(f"/devices/{devices[0]['id']}/streams", token))


if __name__ == "__main__":
    run()

