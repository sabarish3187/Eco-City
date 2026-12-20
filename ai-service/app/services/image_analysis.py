"""Image validation and basic statistics.

This is still a baseline: it validates the image and measures brightness, it
does not recognise pollution. To plug in a real model later, replace the body
of ``analyze_image`` and keep its signature; routes and caching stay the same.

This module has no web-framework imports, so it can be unit-tested and reused
without FastAPI.
"""
from __future__ import annotations

import re
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageStat, UnidentifiedImageError

from app.config import Settings
from app.models.schemas import AnalysisResult

ALLOWED_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})  # checked against the real bytes
SAMPLE_SIDE = 64  # brightness is measured on a 64x64 thumbnail
_THUMBNAIL_FRIENDLY_MODES = frozenset({"RGB", "RGBA", "L", "LA", "P", "1"})

# Names the backend generates look like "<uuid>.upload".
_SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")

_EXPLANATION = (
    "Image is valid. No trained pollution-recognition model is installed; "
    "human review is required."
)
_PRIVACY = "Face and number-plate blurring is not implemented."


class ImageRejected(Exception):
    """The image cannot be analysed. Carries the HTTP status the API should return."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def analyze_image(raw: bytes, settings: Settings) -> AnalysisResult:
    """Validate ``raw`` image bytes and compute basic statistics.

    Efficiency notes:
    * Format, width and height are read from the file header, so bad, tiny or
      oversized images are rejected before any pixel data is decoded.
    * One decode only (the old code did verify() + a second open + full-size
      RGB conversion). ``thumbnail`` lets Pillow decode JPEGs at reduced scale.
    * Brightness comes from ImageStat on the 64x64 thumbnail instead of a
      Python loop over a list of pixel tuples.
    """
    try:
        with Image.open(BytesIO(raw)) as im:
            if im.format not in ALLOWED_FORMATS:
                raise ImageRejected(415, "Upload JPEG, PNG or WebP")
            width, height = im.size
            if width < settings.min_side or height < settings.min_side:
                raise ImageRejected(400, "Image resolution is too small")
            if width * height > settings.max_pixels:
                raise ImageRejected(413, "Image dimensions exceed the allowed limit")

            if im.mode not in _THUMBNAIL_FRIENDLY_MODES:
                im = im.convert("RGB")  # e.g. 16-bit or CMYK
            im.thumbnail((SAMPLE_SIDE, SAMPLE_SIDE))
            # Same metric as before: mean of (r+g+b)/3 over all sampled pixels.
            brightness = sum(ImageStat.Stat(im.convert("RGB")).mean) / 3
    except Image.DecompressionBombError:
        raise ImageRejected(413, "Image dimensions exceed the allowed limit") from None
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        # SyntaxError: Pillow's PNG plugin reports some corrupt files this way.
        raise ImageRejected(400, "Invalid or unsupported image") from None

    return AnalysisResult(
        status="REVIEW_REQUIRED",
        severity="UNASSESSED",
        explanation=_EXPLANATION,
        image_width=width,
        image_height=height,
        average_brightness=round(brightness, 1),
        model_used=False,
        privacy_processing=_PRIVACY,
    )


def _not_found() -> ImageRejected:
    return ImageRejected(404, "Image not found in allowed upload directory")


def resolve_upload(name: str, upload_dir: Path) -> Path:
    """Map a backend image path such as "/uploads/<uuid>.upload" to a file inside
    ``upload_dir`` (which must already be resolved). Only the final path component
    is used, and anything that is not a plain file name is treated as not found.
    """
    safe = Path(name).name
    if not _SAFE_NAME.fullmatch(safe):  # also rejects "", "..", null bytes
        raise _not_found()
    candidate = (upload_dir / safe).resolve()  # follows symlinks
    if not candidate.is_relative_to(upload_dir) or not candidate.is_file():
        raise _not_found()
    return candidate


@lru_cache(maxsize=256)
def _analyze_cached(path: str, size: int, mtime_ns: int, settings: Settings) -> AnalysisResult:
    # size and mtime_ns only exist to invalidate the cache if the file changes.
    # Exceptions are never cached by lru_cache, so failures are retried.
    return analyze_image(Path(path).read_bytes(), settings)


def analyze_upload(name: str, settings: Settings) -> AnalysisResult:
    """Analyse a stored upload by name. Repeat calls for the same unchanged file
    (the backend calls this on every view of a report) are served from a cache."""
    candidate = resolve_upload(name, settings.upload_dir)
    stat = candidate.stat()
    if stat.st_size > settings.max_image_bytes:
        raise ImageRejected(413, "Image exceeds upload limit")
    try:
        return _analyze_cached(str(candidate), stat.st_size, stat.st_mtime_ns, settings)
    except FileNotFoundError:  # deleted between the checks and the read
        raise _not_found() from None
