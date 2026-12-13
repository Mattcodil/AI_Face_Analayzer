import numpy as np

from tests.conftest import needs_models
from modules import face_detector, image_loader


@needs_models
def test_finds_one_face(face_photo):
    faces = face_detector.detect_faces(image_loader.load_from_bytes(face_photo).pixels)
    assert len(faces) == 1
    assert 150 < faces[0].x < 220 and faces[0].w > 60


@needs_models
def test_blank_image_has_no_face():
    assert face_detector.detect_faces(np.zeros((200, 200, 3), np.uint8)) == []


@needs_models
def test_min_size_filter(face_photo):
    pixels = image_loader.load_from_bytes(face_photo).pixels
    assert face_detector.detect_faces(pixels, min_size=500) == []
