import pytest
from PIL import Image

from tests.conftest import encode
from modules import config, image_loader
from modules.image_loader import ImageLoadError


def test_loads_as_bgr():
    loaded = image_loader.load_from_bytes(encode(Image.new("RGB", (30, 20), (255, 0, 0))))
    assert loaded.pixels.shape == (20, 30, 3)
    assert loaded.pixels[0, 0].tolist() == [0, 0, 255]


def test_large_image_is_downscaled():
    loaded = image_loader.load_from_bytes(encode(Image.new("RGB", (4000, 2000))), max_side=1000)
    assert loaded.pixels.shape[:2] == (500, 1000)
    assert (loaded.width, loaded.height, loaded.scale) == (4000, 2000, 0.25)


def test_transparency_becomes_white():
    loaded = image_loader.load_from_bytes(encode(Image.new("RGBA", (5, 5), (0, 0, 0, 0))))
    assert loaded.pixels[0, 0].tolist() == [255, 255, 255]


def test_exif_rotation_is_applied():
    exif = Image.Exif()
    exif[274] = 6  # rotate 90 degrees
    loaded = image_loader.load_from_bytes(encode(Image.new("RGB", (40, 20)), "JPEG", exif=exif))
    assert (loaded.width, loaded.height) == (20, 40)


@pytest.mark.parametrize("data", [b"", b"not an image", encode(Image.new("RGB", (9, 9)), "GIF")])
def test_rejects_bad_input(data):
    with pytest.raises(ImageLoadError):
        image_loader.load_from_bytes(data)


def test_rejects_too_many_pixels_and_bytes(monkeypatch):
    data = encode(Image.new("RGB", (20, 20)))
    monkeypatch.setattr(config, "MAX_PIXELS", 100)
    with pytest.raises(ImageLoadError):
        image_loader.load_from_bytes(data)
    monkeypatch.setattr(config, "MAX_FILE_BYTES", 10)
    with pytest.raises(ImageLoadError):
        image_loader.load_from_bytes(data)


def test_persian_file_name(tmp_path):
    path = tmp_path / "عکس من.png"
    path.write_bytes(encode(Image.new("RGB", (8, 8))))
    assert image_loader.load_from_path(path).width == 8
    with pytest.raises(ImageLoadError):
        image_loader.load_from_path(tmp_path / "missing.png")
