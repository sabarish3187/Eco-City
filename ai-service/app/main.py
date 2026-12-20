from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routes.analyze import router
from app.services.image_analysis import ImageRejected

settings = get_settings()

# Multipart framing adds a little on top of the image bytes.
_MULTIPART_OVERHEAD = 64 * 1024

app = FastAPI(
    title="EcoQuestra AI Service",
    version="0.2.0",
    description="Baseline image validation service. Not a trained pollution classifier.",
)


@app.exception_handler(ImageRejected)
async def image_rejected_handler(_: Request, exc: ImageRejected) -> JSONResponse:
    # Same body shape as FastAPI's HTTPException: {"detail": "..."}.
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


@app.middleware("http")
async def reject_oversized_upload(request: Request, call_next):
    # Best effort: refuse an oversized upload from its Content-Length header
    # before the body is buffered. The exact limit is still enforced in the route.
    if request.method == "POST" and request.url.path == "/analyze":
        try:
            declared = int(request.headers.get("content-length", "0"))
        except ValueError:
            declared = 0
        if declared > settings.max_image_bytes + _MULTIPART_OVERHEAD:
            return JSONResponse({"detail": "Image exceeds upload limit"}, status_code=413)
    return await call_next(request)


# Added after the middleware above so CORS is outermost and also covers its 413.
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(router)
