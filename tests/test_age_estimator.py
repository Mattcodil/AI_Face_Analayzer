import numpy as np
import pytest

from tests.conftest import needs_models
from modules import age_estimator, image_processor


def test_rejects_empty_crop():
    with pytest.raises(ValueError):
        age_estimator.estimate_age(np.zeros((0, 0, 3)))


def test_age_groups():
    assert [age_estimator.age_group(a) for a in (5, 15, 25, 45, 70)] == \
        ["کودک", "نوجوان", "جوان", "میان‌سال", "سالمند"]


@needs_models
def test_full_pipeline_matches_deepface(face_photo):
    from deepface import DeepFace
    from modules import image_loader

    result = image_processor.process_image("a.png", data=face_photo)
    reference = DeepFace.analyze(image_loader.load_from_bytes(face_photo).pixels, actions=("age",),
                                 detector_backend="retinaface", silent=True)
    assert result.error is None
    assert abs(result.faces[0].age - reference[0]["age"]) <= 1
    assert result.annotated.shape == (512, 512, 3)


def test_processing_error_is_reported():
    result = image_processor.process_image("bad.png", data=b"xx")
    assert result.error and not result.faces
