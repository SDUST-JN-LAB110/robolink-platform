from common import admin_token, download


def run():
    token = admin_token()
    download("/admin/devices/export", token, "devices.xlsx")
    download("/admin/monitor-channels/export", token, "monitor_channels.xlsx")


if __name__ == "__main__":
    run()

