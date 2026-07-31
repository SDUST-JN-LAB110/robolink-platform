from common import get, post, user_token


def run():
    token = user_token()
    devices = get("/devices", token)
    if devices:
        streams = get(f"/devices/{devices[0]['id']}/streams", token)
        if streams:
            print(post(f"/playback/device-streams/{streams[0]['id']}/config", token=token))
    channels = get("/monitor-channels", token)
    if channels:
        print(post(f"/playback/monitor-channels/{channels[0]['id']}/config", token=token))


if __name__ == "__main__":
    run()

