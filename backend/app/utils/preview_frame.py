import base64
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse, urlunparse

from app.core.config import settings


PLACEHOLDER_JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAX/"
    "xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIQAxAAAAH/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAEFAqf/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAEDAQE/ASP/"
    "xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAECAQE/ASP/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAY/Al//xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAE/IV//2gAMAwEAAgADAAAAEP/"
    "EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQMBAT8QH//EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQIBAT8QH//EABQQAQAAAAAAAAAAAAAAAAAAABD/2gAIAQEAAT8QH//Z"
)


def _preview_candidates(url: str) -> list[str]:
    candidates = [url]
    parsed = urlparse(url)
    if parsed.path.endswith("/whep"):
        hls_path = parsed.path[: -len("/whep")] + "/index.m3u8"
        candidates.append(urlunparse(parsed._replace(path=hls_path, netloc=parsed.netloc.replace(":8889", ":8888"))))
    return list(dict.fromkeys(candidates))


def extract_preview_frame(url: str, cache_key: str, frame: int = 10, refresh: bool = False) -> tuple[bytes, bool]:
    cache_dir = Path(__file__).resolve().parents[1] / "preview_cache"
    cache_dir.mkdir(exist_ok=True)
    cached = cache_dir / f"{cache_key}_{frame}.jpg"
    if cached.exists() and not refresh:
        return cached.read_bytes(), True
    for candidate in _preview_candidates(url):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "frame.jpg"
            cmd = [
                settings.ffmpeg_bin,
                "-y",
                "-i",
                candidate,
                "-vf",
                f"select=gte(n\\,{max(frame - 1, 0)})",
                "-vframes",
                "1",
                str(out),
            ]
            try:
                subprocess.run(cmd, timeout=8, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                data = out.read_bytes()
                cached.write_bytes(data)
                return data, True
            except Exception:
                continue
    return PLACEHOLDER_JPEG, False
