import io
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from deepface.commons import folder_utils  # noqa: E402

WEIGHTS = Path(folder_utils.get_deepface_home()) / ".deepface" / "weights"
HAS_MODELS = all((WEIGHTS / n).is_file() for n in ("retinaface.h5", "age_model_weights.h5"))
needs_models = pytest.mark.skipif(not HAS_MODELS, reason="model weights are not downloaded")


def encode(image: Image.Image, fmt: str = "PNG", **kwargs) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, fmt, **kwargs)
    return buffer.getvalue()


@pytest.fixture
def face_photo() -> bytes:
    """Public-domain NASA portrait shipped with scikit-image."""
    data = pytest.importorskip("skimage.data")
    return encode(Image.fromarray(data.astronaut()))
