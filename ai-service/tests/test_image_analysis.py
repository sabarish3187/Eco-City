"""Tests for the framework-free image analysis logic (needs only Pillow + pydantic)."""
import os
from dataclasses import replace
from io import BytesIO

import pytest
from PIL import Image

from app.config import get_settings
from app.services import image_analysis as ia
from app.services.image_analysis import ImageRejected, analyze_image, analyze_upload, resolve_upload

SETTINGS = get_settings()


def make_image(fmt="PNG", size=(128, 96), color=(200, 100, 50), mode="RGB") -> bytes:
    buf = BytesIO()
    Image.new(mode, size, color).save(buf, format=fmt)
    return buf.getvalue()


def rejected(call, *args) -> ImageRejected:
    with pytest.raises(ImageRejected) as info:
        call(*args)
    return info.value


# ---------- analyze_image ----------

def test_valid_png_matches_previous_response_shape():
    result = analyze_image(make_image("PNG"), SETTINGS)
    assert result.model_dump(by_alias=True) == {
        "status": "REVIEW_REQUIRED",
        "severity": "UNASSESSED",
        "explanation": "Image is valid. No trained pollution-recognition model is installed; human review is required.",
        "imageWidth": 128,
        "imageHeight": 96,
        "averageBrightness": 116.7,  # (200 + 100 + 50) / 3
        "modelUsed": False,
        "privacyProcessing": "Face and number-plate blurring is not implemented.",
    }


@pytest.mark.parametrize("fmt", ["JPEG", "WEBP"])
def test_lossy_formats_are_accepted(fmt):
    result = analyze_image(make_image(fmt), SETTINGS)
    assert (result.image_width, result.image_height) == (128, 96)
    assert result.average_brightness == pytest.approx(116.7, abs=2.0)


def test_large_jpeg_reports_original_size_not_the_reduced_decode_size():
    result = analyze_image(make_image("JPEG", size=(3000, 2000)), SETTINGS)
    assert (result.image_width, result.image_height) == (3000, 2000)
    assert result.average_brightness == pytest.approx(116.7, abs=2.0)


def test_rgba_and_palette_and_gray_images_work():
    assert analyze_image(make_image("PNG", mode="RGBA", color=(200, 100, 50, 255)), SETTINGS).average_brightness == 116.7
    assert analyze_image(make_image("PNG", mode="L", color=90), SETTINGS).average_brightness == 90.0
    palette = Image.new("RGB", (128, 128), (200, 100, 50)).convert("P")
    buf = BytesIO()
    palette.save(buf, format="PNG")
    assert analyze_image(buf.getvalue(), SETTINGS).average_brightness == pytest.approx(116.7, abs=1.0)


def test_too_small_is_400():
    err = rejected(analyze_image, make_image(size=(63, 200)), SETTINGS)
    assert (err.status_code, err.detail) == (400, "Image resolution is too small")


def test_garbage_bytes_are_400():
    err = rejected(analyze_image, os.urandom(2048), SETTINGS)
    assert (err.status_code, err.detail) == (400, "Invalid or unsupported image")


def test_truncated_image_is_400():
    data = make_image("PNG", size=(400, 400))
    err = rejected(analyze_image, data[: len(data) // 2], SETTINGS)
    assert err.status_code == 400


def test_real_format_is_checked_not_the_claimed_one():
    err = rejected(analyze_image, make_image("GIF", mode="P", color=1), SETTINGS)
    assert err.status_code == 415


def test_pixel_limit_is_413_without_decoding():
    tight = replace(SETTINGS, max_pixels=1000)
    err = rejected(analyze_image, make_image(size=(128, 96)), tight)
    assert err.status_code == 413


# ---------- resolve_upload / analyze_upload ----------

@pytest.fixture
def uploads(tmp_path):
    folder = (tmp_path / "uploads").resolve()
    folder.mkdir()
    (folder / "good.upload").write_bytes(make_image("PNG"))
    return folder


@pytest.mark.parametrize(
    "name",
    ["", "..", "/", "../../etc/passwd", "missing.upload", "a\x00b", "bad name.upload", ".hidden"],
)
def test_unsafe_or_missing_names_are_404(uploads, name):
    assert rejected(resolve_upload, name, uploads).status_code == 404


def test_directory_is_404_not_a_crash(uploads):
    (uploads / "folder.upload").mkdir()
    assert rejected(resolve_upload, "/uploads/folder.upload", uploads).status_code == 404


def test_backend_style_path_resolves(uploads):
    assert resolve_upload("/uploads/good.upload", uploads) == uploads / "good.upload"


def test_symlink_pointing_outside_is_404(uploads, tmp_path):
    outside = tmp_path / "secret.png"
    outside.write_bytes(make_image("PNG"))
    link = uploads / "link.upload"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available")
    assert rejected(resolve_upload, "link.upload", uploads).status_code == 404


def test_analyze_upload_is_cached_and_invalidated_on_change(uploads):
    ia._analyze_cached.cache_clear()
    settings = replace(SETTINGS, upload_dir=uploads)

    first = analyze_upload("/uploads/good.upload", settings)
    second = analyze_upload("/uploads/good.upload", settings)
    assert first is second
    assert ia._analyze_cached.cache_info().hits == 1

    (uploads / "good.upload").write_bytes(make_image("PNG", size=(200, 200)))
    assert analyze_upload("/uploads/good.upload", settings).image_width == 200


def test_oversized_file_on_disk_is_413(uploads):
    settings = replace(SETTINGS, upload_dir=uploads, max_image_bytes=10)
    assert rejected(analyze_upload, "good.upload", settings).status_code == 413


def test_errors_are_not_cached(uploads):
    ia._analyze_cached.cache_clear()
    settings = replace(SETTINGS, upload_dir=uploads)
    (uploads / "bad.upload").write_bytes(b"not an image")
    assert rejected(analyze_upload, "bad.upload", settings).status_code == 400
    (uploads / "bad.upload").write_bytes(make_image("PNG"))
    assert analyze_upload("bad.upload", settings).status == "REVIEW_REQUIRED"
