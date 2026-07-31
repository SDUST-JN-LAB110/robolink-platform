from pathlib import Path
from common import BASE_URL, admin_token, headers, post
import requests


def preview_monitor_import(token, xlsx_path):
    with Path(xlsx_path).open("rb") as file:
        response = requests.post(f"{BASE_URL}/admin/monitor-channels/import/preview", headers=headers(token), files={"file": file}, timeout=10)
    response.raise_for_status()
    return response.json()["data"]


def confirm_import(token, preview_token, strategy="skip"):
    return post("/admin/monitor-channels/import/confirm", {"preview_token": preview_token, "duplicate_strategy": strategy}, token)


if __name__ == "__main__":
    token = admin_token()
    print("先从管理端下载模板并填写，再取消下面注释执行导入。")
    # preview = preview_monitor_import(token, "monitor_channels_template.xlsx")
    # print(preview)
    # confirm_import(token, preview["preview_token"], "skip")

