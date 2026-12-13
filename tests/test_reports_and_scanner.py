import pytest

from modules import folder_scanner, report_generator
from modules.image_processor import FaceResult, ImageResult

RESULTS = [
    ImageResult("=evil.png", faces=[FaceResult(1, 30, "جوان", 0.99, 1, 2, 3, 4)]),
    ImageResult("empty.png"),
    ImageResult("bad.png", error="x"),
]


def test_rows_summary_and_csv(tmp_path):
    rows = report_generator.to_rows(RESULTS)
    assert report_generator.summarize(rows) == \
        {"images": 3, "faces": 1, "average_age": 30.0, "min_age": 30, "max_age": 30}
    assert "'=evil.png" in report_generator.to_csv_bytes(rows).decode("utf-8-sig")
    path = report_generator.save_report(rows, tmp_path)
    assert report_generator.list_reports(tmp_path) == [path]


def test_scan_stays_inside_base(tmp_path):
    base = tmp_path / "input"
    (base / "sub").mkdir(parents=True)
    for name in ("a.JPG", "sub/b.png", "note.txt", ".hidden.png"):
        (base / name).write_bytes(b"x")
    (tmp_path / "secret.png").write_bytes(b"x")
    (base / "link.png").symlink_to(tmp_path / "secret.png")
    assert [p.name for p in folder_scanner.scan_folder("", True, base)] == ["a.JPG", "b.png"]
    assert [p.name for p in folder_scanner.scan_folder("", False, base)] == ["a.JPG"]
    for bad in ("..", "/etc", "missing"):
        with pytest.raises(ValueError):
            folder_scanner.scan_folder(bad, True, base)
