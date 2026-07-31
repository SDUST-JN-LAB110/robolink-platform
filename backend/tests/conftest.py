import os
from pathlib import Path

import pytest

os.environ["DATABASE_URL"] = "sqlite:///./test_robolink.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["STREAM_ENCRYPTION_KEY"] = "test-stream-secret"

from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.main import app


def reset_db():
    Path("test_robolink.db").unlink(missing_ok=True)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()


def login(client: TestClient, username: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()["data"]["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def pytest_runtest_setup(item):
    reset_db()


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client
