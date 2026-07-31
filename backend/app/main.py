from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import alerts, auth, dashboard, device_streams, devices, locations, monitor_channels, playback
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.base import Base
from app.db.init_db import ensure_monitor_url_index_allows_duplicates, init_db
from app.db.session import SessionLocal, engine
from app.workers.alert_worker import AlertWorker

worker = AlertWorker()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_monitor_url_index_allows_duplicates()
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
    await worker.start()
    yield
    await worker.stop()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

api_prefix = "/api"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(devices.router, prefix=api_prefix)
app.include_router(device_streams.router, prefix=api_prefix)
app.include_router(monitor_channels.router, prefix=api_prefix)
app.include_router(playback.router, prefix=api_prefix)
app.include_router(alerts.router, prefix=api_prefix)
app.include_router(locations.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)


@app.get("/health")
def health():
    return {"status": "ok"}
