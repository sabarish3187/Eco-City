"""HTTP-level tests. Skipped automatically if fastapi/httpx are not installed
(pip install -r requirements-dev.txt)."""
from dataclasses import replace
from io import BytesIO

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def png_bytes(size=(128, 96), color=(200, 100, 50)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def post(data: bytes, content_type="image/png"):
    return client.post("/analyze", files={"image": ("photo", data, content_type)})


def test_health_is_unchanged():
    assert client.get("/health").json() == {
        "status": "ok",
        "model": "baseline-image-validation",
        "trained_classifier": False,
    }


def test_analyze_returns_camel_case_contract():
    response = post(png_bytes())
    assert response.status_code == 200
    body = response.json()
    assert list(body) == [
        "status", "severity", "explanation", "imageWidth", "imageHeight",
        "averageBrightness", "modelUsed", "privacyProcessing",
    ]
    assert body["status"] == "REVIEW_REQUIRED" and body["modelUsed"] is False


def test_wrong_content_type_is_415():
    assert post(png_bytes(), "text/plain").status_code == 415


def test_corrupt_image_is_400():
    response = post(b"definitely not an image")
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid or unsupported image"}


def test_oversized_upload_is_413():
    assert post(b"0" * (9 * 1024 * 1024)).status_code == 413


def test_analyze_path_reads_only_from_upload_dir(tmp_path, monkeypatch):
    uploads = (tmp_path / "uploads").resolve()
    uploads.mkdir()
    (uploads / "abc.upload").write_bytes(png_bytes())
    patched = replace(get_settings(), upload_dir=uploads)
    monkeypatch.setattr("app.routes.analyze.get_settings", lambda: patched)

    ok = client.get("/analyze/path", params={"path": "/uploads/abc.upload"})
    assert ok.status_code == 200 and ok.json()["imageWidth"] == 128

    for bad in ["../../etc/passwd", "", "/uploads/missing.upload"]:
        assert client.get("/analyze/path", params={"path": bad}).status_code == 404
