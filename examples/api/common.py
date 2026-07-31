from pathlib import Path
import json
import requests

BASE_URL = "http://127.0.0.1:8000/api"
TIMEOUT = 10


def check_response(response):
    try:
        payload = response.json()
    except Exception:
        response.raise_for_status()
        return response.content
    if response.status_code >= 400 or payload.get("code") != 0:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        response.raise_for_status()
    return payload["data"]


def login(username, password):
    data = post("/auth/login", {"username": username, "password": password}, token=None)
    token = data["access_token"]
    print(f"登录成功：{username}，Token 前缀：{token[:12]}...")
    return token


def user_token():
    return login("user", "user123")


def admin_token():
    return login("admin", "admin123")


def headers(token):
    return {"Authorization": f"Bearer {token}"} if token else {}


def get(path, token, **params):
    return check_response(requests.get(BASE_URL + path, headers=headers(token), params=params, timeout=TIMEOUT))


def post(path, payload=None, token=None, files=None):
    return check_response(requests.post(BASE_URL + path, headers=headers(token), json=payload if files is None else None, files=files, timeout=TIMEOUT))


def put(path, payload, token):
    return check_response(requests.put(BASE_URL + path, headers=headers(token), json=payload, timeout=TIMEOUT))


def delete(path, token):
    return check_response(requests.delete(BASE_URL + path, headers=headers(token), timeout=TIMEOUT))


def download(path, token, filename):
    response = requests.get(BASE_URL + path, headers=headers(token), timeout=TIMEOUT)
    response.raise_for_status()
    Path(filename).write_bytes(response.content)
    print(f"已保存：{filename}")

