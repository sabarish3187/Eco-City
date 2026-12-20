"""Runtime configuration for the AI service.

Values come from real environment variables first, then from ``ai-service/.env``
(which the previous version never loaded). Everything is validated once at
startup, so a bad value fails immediately with a clear message instead of
causing odd behaviour on the first request.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# The ai-service/ folder. Relative paths in .env are resolved against this,
# not against the shell's current directory, so the service behaves the same
# no matter where uvicorn is started from.
BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    max_image_bytes: int
    max_pixels: int
    min_side: int
    upload_dir: Path
    cors_origins: tuple[str, ...]
    max_concurrent_analyses: int


def _env_int(name: str, default: int, *, minimum: int = 1) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw)
    except ValueError:
        raise RuntimeError(f"{name} must be an integer, got {raw!r}") from None
    if value < minimum:
        raise RuntimeError(f"{name} must be >= {minimum}, got {value}")
    return value


def _resolve_dir(raw: str) -> Path:
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = BASE_DIR / path
    return path.resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv(BASE_DIR / ".env", override=False)  # real env vars win over .env
    origins = os.getenv("CORS_ORIGINS", "http://localhost:8080")
    return Settings(
        max_image_bytes=_env_int("MAX_IMAGE_BYTES", 8 * 1024 * 1024),
        max_pixels=_env_int("MAX_IMAGE_PIXELS", 40_000_000),
        min_side=_env_int("MIN_IMAGE_SIDE", 64),
        upload_dir=_resolve_dir(os.getenv("UPLOAD_DIR") or "../backend/uploads"),
        cors_origins=tuple(o.strip() for o in origins.split(",") if o.strip()),
        max_concurrent_analyses=_env_int("MAX_CONCURRENT_ANALYSES", 4),
    )
