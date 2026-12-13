"""Apparent-age estimation with DeepFace's pre-trained age model."""
import numpy as np


def estimate_age(face_crop: np.ndarray) -> int:
    """Estimate the age of an aligned RGB face crop (float values 0..1)."""
    if face_crop is None or face_crop.ndim != 3 or face_crop.size == 0:
        raise ValueError("face_crop must be a non-empty color image")

    from deepface.modules import modeling, preprocessing

    # Same preprocessing DeepFace.analyze applies: BGR, padded to 224x224.
    model_input = preprocessing.resize_image(img=face_crop[:, :, ::-1], target_size=(224, 224))
    model = modeling.build_model(task="facial_attribute", model_name="Age")
    return int(round(float(model.predict(model_input))))


def age_group(age: int) -> str:
    if age < 13:
        return "کودک"
    if age < 20:
        return "نوجوان"
    if age < 35:
        return "جوان"
    if age < 60:
        return "میان‌سال"
    return "سالمند"
