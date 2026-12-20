from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from pathlib import Path
import os

app = FastAPI(title="EcoQuestra AI Service", version="0.1.0",
 description="Baseline image validation service. Not a trained pollution classifier.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8080"],
 allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["*"])

MAX_BYTES = int(os.getenv("MAX_IMAGE_BYTES", 8 * 1024 * 1024))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "../backend/uploads")).resolve()


@app.get("/health")
def health():
    return {"status":"ok","model":"baseline-image-validation","trained_classifier":False}

def inspect_image(raw: bytes):
    try:
        im = Image.open(BytesIO(raw))
        im.verify()
        im = Image.open(BytesIO(raw)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Invalid or unsupported image")
    width, height = im.size
    if width < 64 or height < 64:
        raise HTTPException(status_code=400, detail="Image resolution is too small")
    # A few basic image statistics are not sufficient to identify pollution.
    sample = im.resize((64,64))
    pixels = list(sample.getdata())
    brightness = sum((r+g+b)/3 for r,g,b in pixels) / len(pixels)
    return {"status":"REVIEW_REQUIRED","severity":"UNASSESSED",
            "explanation":"Image is valid. No trained pollution-recognition model is installed; human review is required.",
            "imageWidth":width,"imageHeight":height,"averageBrightness":round(brightness,1),
            "modelUsed":False,"privacyProcessing":"Face and number-plate blurring is not implemented."}

@app.post("/analyze")
async def analyze(image: UploadFile = File(...)):
    if image.content_type not in {"image/jpeg","image/png","image/webp"}:
        raise HTTPException(status_code=415, detail="Upload JPEG, PNG or WebP")
    raw = await image.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds upload limit")
    return inspect_image(raw)

@app.get("/analyze/path")
def analyze_path(path: str):
    # Only accept the backend's local uploads folder; no arbitrary filesystem reads.
    p = UPLOAD_DIR
    candidate = (p / Path(path).name).resolve()
    if not candidate.is_relative_to(p) or not candidate.exists():
        raise HTTPException(status_code=404, detail="Image not found in allowed upload directory")
    return inspect_image(candidate.read_bytes())
