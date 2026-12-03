"""Optimiza las imágenes generadas sin modificar el contenido original."""

import io
import logging
import os
import tempfile
from pathlib import Path

from pelican import signals
from PIL import Image, ImageOps, UnidentifiedImageError

logger = logging.getLogger(__name__)
FORMATS = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}


def optimize_images(pelican):
    source_dir = Path(pelican.path) / "images"
    output_dir = Path(pelican.output_path) / "images"
    max_width = pelican.settings.get("IMAGE_MAX_WIDTH", 2000)
    quality = pelican.settings.get("IMAGE_QUALITY", 82)
    if not isinstance(max_width, int) or max_width < 1:
        raise ValueError("IMAGE_MAX_WIDTH debe ser un entero positivo")
    if not isinstance(quality, int) or not 1 <= quality <= 100:
        raise ValueError("IMAGE_QUALITY debe estar entre 1 y 100")
    if not source_dir.is_dir() or not output_dir.is_dir():
        return

    for source in source_dir.rglob("*"):
        expected_format = FORMATS.get(source.suffix.lower())
        destination = output_dir / source.relative_to(source_dir)
        if not expected_format or not source.is_file() or not destination.is_file():
            continue
        # Siempre codificar desde el original, nunca desde la salida anterior.
        try:
            original = source.read_bytes()
            with Image.open(io.BytesIO(original)) as image:
                if image.format != expected_format or getattr(image, "is_animated", False):
                    continue
                icc_profile = image.info.get("icc_profile")
                image = ImageOps.exif_transpose(image)
                resized = image.width > max_width
                if resized:
                    height = max(1, round(image.height * max_width / image.width))
                    image = image.resize((max_width, height), Image.Resampling.LANCZOS)
                options = {"optimize": True}
                if expected_format in {"JPEG", "WEBP"}:
                    options["quality"] = quality
                if icc_profile:
                    options["icc_profile"] = icc_profile
                buffer = io.BytesIO()
                image.save(buffer, format=expected_format, **options)
                optimized = buffer.getvalue()
            result = optimized if resized or len(optimized) < len(original) else original
            if not destination.is_symlink() and destination.read_bytes() == result:
                continue
            # Reemplazo atómico: no escribir a través de posibles enlaces al original.
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as tmp:
                temp_path = Path(tmp.name)
                try:
                    tmp.write(result)
                except BaseException:
                    temp_path.unlink(missing_ok=True)
                    raise
            try:
                os.replace(temp_path, destination)
            finally:
                temp_path.unlink(missing_ok=True)
        except (OSError, ValueError, UnidentifiedImageError) as error:
            logger.warning("No se pudo optimizar %s: %s", source, error)


def register():
    signals.finalized.connect(optimize_images)
