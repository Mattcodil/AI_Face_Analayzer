"""Face detection with RetinaFace (through DeepFace)."""
from dataclasses import dataclass

import numpy as np

from . import config


@dataclass
class Face:
    x: int
    y: int
    w: int
    h: int
    confidence: float
    crop: np.ndarray  # aligned face, RGB, float values 0..1


def detect_faces(
    image: np.ndarray,
    min_confidence: float = config.DEFAULT_MIN_CONFIDENCE,
    min_size: int = config.DEFAULT_MIN_FACE_SIZE,
) -> list:
    """Return the faces of a BGR image, ordered from left to right."""
    # Imported lazily: TensorFlow takes several seconds to load.
    from deepface import DeepFace
    from deepface.modules.exceptions import FaceNotDetected

    try:
        found = DeepFace.extract_faces(img_path=image, detector_backend="retinaface", align=True)
    except FaceNotDetected:
        return []

    faces = []
    for item in found:
        area = item["facial_area"]
        confidence = float(item.get("confidence") or 0.0)
        crop = item["face"]
        if confidence < min_confidence or min(area["w"], area["h"]) < min_size or crop.size == 0:
            continue
        faces.append(Face(int(area["x"]), int(area["y"]), int(area["w"]), int(area["h"]), confidence, crop))
    return sorted(faces, key=lambda f: (f.x, f.y))
