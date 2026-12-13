"""Full pipeline for one image: load, detect, estimate, annotate."""
import logging
import threading
import time
from dataclasses import dataclass, field

import cv2
import numpy as np

from . import age_estimator, config, face_detector, image_loader

logger = logging.getLogger(__name__)
# Streamlit serves sessions on threads; run one inference at a time to bound memory.
_MODEL_LOCK = threading.Lock()


@dataclass
class FaceResult:
    number: int
    age: int
    group: str
    confidence: float
    x: int  # coordinates refer to the original image
    y: int
    w: int
    h: int


@dataclass
class ImageResult:
    name: str
    faces: list = field(default_factory=list)
    annotated: np.ndarray = None  # RGB
    error: str = None
    seconds: float = 0.0


def draw_faces(image: np.ndarray, boxes: list) -> np.ndarray:
    """Draw (face, label) pairs on a copy of a BGR image and return it as RGB."""
    output = image.copy()
    thickness = max(2, round(max(output.shape[:2]) / 400))
    scale = max(0.5, max(output.shape[:2]) / 1400)
    color = (80, 175, 40)
    for face, label in boxes:
        cv2.rectangle(output, (face.x, face.y), (face.x + face.w, face.y + face.h), color, thickness)
        (tw, th), base = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
        top = max(0, face.y - th - base - 4)
        cv2.rectangle(output, (face.x, top), (face.x + tw + 8, top + th + base + 4), color, -1)
        cv2.putText(output, label, (face.x + 4, top + th + 2), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, (255, 255, 255), thickness, cv2.LINE_AA)
    return cv2.cvtColor(output, cv2.COLOR_BGR2RGB)


def process_image(
    name: str,
    data: bytes = None,
    path=None,
    min_confidence: float = config.DEFAULT_MIN_CONFIDENCE,
    min_size: int = config.DEFAULT_MIN_FACE_SIZE,
) -> ImageResult:
    """Analyze image bytes or an image file. Errors are reported in the result."""
    started = time.perf_counter()
    result = ImageResult(name=name)
    try:
        loaded = image_loader.load_from_path(path) if path is not None else image_loader.load_from_bytes(data)
        with _MODEL_LOCK:
            faces = face_detector.detect_faces(loaded.pixels, min_confidence, min_size)
            ages = [age_estimator.estimate_age(face.crop) for face in faces]
        back = 1 / loaded.scale
        for number, (face, age) in enumerate(zip(faces, ages), start=1):
            result.faces.append(FaceResult(
                number, age, age_estimator.age_group(age), round(face.confidence, 3),
                round(face.x * back), round(face.y * back), round(face.w * back), round(face.h * back)))
        labels = [(face, f"#{r.number} age {r.age}") for face, r in zip(faces, result.faces)]
        result.annotated = draw_faces(loaded.pixels, labels)
    except image_loader.ImageLoadError as exc:
        result.error = str(exc)
    except Exception:  # keep a batch running; the details go to the server log
        logger.exception("Processing failed for %r", name)
        result.error = ("تحلیل ناموفق بود. اگر اولین اجرا است، اتصال اینترنت را برای دانلود مدل‌ها "
                        "بررسی کنید و گزارش خطای سرور را ببینید.")
    result.seconds = round(time.perf_counter() - started, 2)
    return result
