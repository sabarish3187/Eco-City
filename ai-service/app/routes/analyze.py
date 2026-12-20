from functools import partial

import anyio
from anyio import to_thread
from fastapi import APIRouter, File, Query, Request, UploadFile

from app.config import get_settings
from app.models.schemas import AnalysisResult, HealthResponse
from app.services.image_analysis import ImageRejected, analyze_image, analyze_upload

router = APIRouter()

_ALLOWED_CONTENT_TYPES = frozenset({"image/jpeg", "image/png", "image/webp"})


def _limiter(request: Request) -> anyio.CapacityLimiter:
    """Cap how many images are decoded at once so a burst of large uploads
    cannot exhaust memory. Created lazily because it needs a running event loop."""
    limiter = getattr(request.app.state, "limiter", None)
    if limiter is None:
        limiter = anyio.CapacityLimiter(get_settings().max_concurrent_analyses)
        request.app.state.limiter = limiter
    return limiter


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse()


@router.post("/analyze", response_model=AnalysisResult)
async def analyze(request: Request, image: UploadFile = File(...)) -> AnalysisResult:
    settings = get_settings()
    if image.content_type not in _ALLOWED_CONTENT_TYPES:
        raise ImageRejected(415, "Upload JPEG, PNG or WebP")
    raw = await image.read(settings.max_image_bytes + 1)
    if len(raw) > settings.max_image_bytes:
        raise ImageRejected(413, "Image exceeds upload limit")
    # Pillow work is CPU-bound: run it in a worker thread so the event loop
    # keeps serving other requests (e.g. /health).
    return await to_thread.run_sync(
        partial(analyze_image, raw, settings), limiter=_limiter(request)
    )


@router.get("/analyze/path", response_model=AnalysisResult)
async def analyze_path(request: Request, path: str = Query(..., max_length=512)) -> AnalysisResult:
    # Only files inside the configured uploads folder can be read (see resolve_upload).
    return await to_thread.run_sync(
        partial(analyze_upload, path, get_settings()), limiter=_limiter(request)
    )
