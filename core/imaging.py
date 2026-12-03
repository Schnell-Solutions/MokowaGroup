"""Convert newly uploaded images to WebP before they hit storage."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps

WEBP_QUALITY = 82
MAX_EDGE = 2000


def convert_upload_to_webp(
    uploaded_file,
    *,
    quality: int = WEBP_QUALITY,
    max_edge: int = MAX_EDGE,
) -> ContentFile:
    """
    Re-encode an uploaded image as WebP.

    Keeps visual quality high while shrinking file size. Existing stored
    files are never passed through this — only UploadedFile instances.
    """
    uploaded_file.seek(0)
    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image)

    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "A" in image.getbands() else "RGB")

    width, height = image.size
    longest = max(width, height)
    if longest > max_edge:
        scale = max_edge / longest
        image = image.resize(
            (max(1, int(width * scale)), max(1, int(height * scale))),
            Image.Resampling.LANCZOS,
        )

    buffer = BytesIO()
    save_kwargs = {"format": "WEBP", "quality": quality, "method": 6}
    if image.mode == "RGBA":
        image.save(buffer, **save_kwargs)
    else:
        image.convert("RGB").save(buffer, **save_kwargs)
    buffer.seek(0)

    stem = Path(getattr(uploaded_file, "name", "image") or "image").stem or "image"
    return ContentFile(buffer.read(), name=f"{stem}.webp")


def ensure_webp_upload(value):
    """Convert only fresh uploads; leave committed media files untouched."""
    if not value:
        return value
    if isinstance(value, UploadedFile):
        return convert_upload_to_webp(value)
    return value
