"""Project-wide settings."""
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = Path(os.getenv("FACE_INPUT_DIR", ROOT_DIR / "data" / "input")).resolve()
OUTPUT_DIR = Path(os.getenv("FACE_OUTPUT_DIR", ROOT_DIR / "data" / "output")).resolve()

# In public mode nothing is read from or written to the server disk, so one
# visitor can never see another visitor's files.
PUBLIC_MODE = os.getenv("FACE_PUBLIC_MODE", "0").strip().lower() in {"1", "true", "yes"}

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
ALLOWED_FORMATS = {"JPEG", "PNG", "BMP", "WEBP", "MPO"}  # MPO: many phone JPEGs
MAX_FILE_BYTES = 15 * 1024 * 1024
MAX_PIXELS = 40_000_000
MAX_SIDE = 1600
MAX_BATCH_FILES = 100

DEFAULT_MIN_CONFIDENCE = 0.90
DEFAULT_MIN_FACE_SIZE = 40
