import asyncio
from contextlib import suppress

from app.db.session import SessionLocal
from app.services.alert_service import alert_event_process


class AlertWorker:
    def __init__(self, interval_seconds: float = 1.0):
        self.interval_seconds = interval_seconds
        self._task: asyncio.Task | None = None
        self._stop = asyncio.Event()

    async def start(self) -> None:
        self._stop.clear()
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task

    async def _run(self) -> None:
        while not self._stop.is_set():
            db = SessionLocal()
            try:
                alert_event_process(db)
            finally:
                db.close()
            await asyncio.sleep(self.interval_seconds)

