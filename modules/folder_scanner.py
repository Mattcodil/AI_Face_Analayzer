"""Find images inside the allowed input folder (and nowhere else)."""
from pathlib import Path

from . import config


def resolve_inside(subfolder: str, base: Path = None) -> Path:
    """Resolve a user-given subfolder, refusing anything outside the base folder."""
    base = Path(base or config.INPUT_DIR).resolve()
    target = (base / (subfolder or "").strip()).resolve()
    if not target.is_relative_to(base):
        raise ValueError("دسترسی به بیرون از پوشه‌ی ورودی مجاز نیست.")
    if not target.is_dir():
        raise ValueError("چنین پوشه‌ای وجود ندارد.")
    return target


def scan_folder(subfolder: str = "", recursive: bool = True, base: Path = None) -> list:
    base = Path(base or config.INPUT_DIR).resolve()
    folder = resolve_inside(subfolder, base)
    candidates = folder.rglob("*") if recursive else folder.glob("*")
    images = []
    for path in candidates:
        if path.suffix.lower() not in config.ALLOWED_EXTENSIONS or not path.is_file():
            continue
        if any(part.startswith(".") for part in path.relative_to(folder).parts):
            continue
        if not path.resolve().is_relative_to(base):  # symlink pointing elsewhere
            continue
        images.append(path)
    return sorted(images)
