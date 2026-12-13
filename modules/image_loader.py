"""Safe image loading: validation, EXIF rotation and size limits."""
import io
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from . import config


class ImageLoadError(Exception):
    """Raised with a user-facing (Persian) message when an image is unusable."""


@dataclass
class LoadedImage:
    pixels: np.ndarray  # BGR, uint8
    scale: float  # processed size / original size
    width: int  # original width (after EXIF rotation)
    height: int


def load_from_bytes(data: bytes, max_side: int = config.MAX_SIDE) -> LoadedImage:
    if not data:
        raise ImageLoadError("فایل خالی است.")
    if len(data) > config.MAX_FILE_BYTES:
        raise ImageLoadError(f"حجم فایل بیشتر از {config.MAX_FILE_BYTES // (1024 * 1024)} مگابایت است.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as img:
                if img.format not in config.ALLOWED_FORMATS:
                    raise ImageLoadError("این قالب تصویر پشتیبانی نمی‌شود.")
                if img.width * img.height > config.MAX_PIXELS:
                    raise ImageLoadError("ابعاد تصویر بیش از حد بزرگ است.")
                rgba = ImageOps.exif_transpose(img).convert("RGBA")
    except ImageLoadError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError,
            Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImageLoadError("فایل تصویر معتبر نیست یا خراب شده است.") from exc

    # Flatten transparency onto white (a plain RGB conversion would turn it black).
    background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    rgb = Image.alpha_composite(background, rgba).convert("RGB")

    width, height = rgb.size
    scale = min(1.0, max_side / max(width, height))
    if scale < 1.0:
        rgb = rgb.resize((max(1, round(width * scale)), max(1, round(height * scale))), Image.LANCZOS)
    pixels = np.ascontiguousarray(np.asarray(rgb, dtype=np.uint8)[:, :, ::-1])
    return LoadedImage(pixels=pixels, scale=scale, width=width, height=height)


def load_from_path(path, max_side: int = config.MAX_SIDE) -> LoadedImage:
    # Reading bytes (instead of cv2.imread) also works with Persian file names on Windows.
    path = Path(path)
    if not path.is_file():
        raise ImageLoadError("فایل پیدا نشد.")
    if path.stat().st_size > config.MAX_FILE_BYTES:
        raise ImageLoadError(f"حجم فایل بیشتر از {config.MAX_FILE_BYTES // (1024 * 1024)} مگابایت است.")
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ImageLoadError("خواندن فایل ممکن نشد.") from exc
    return load_from_bytes(data, max_side)
