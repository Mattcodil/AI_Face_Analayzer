"""Turn results into tables, CSV and JSON reports."""
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from . import config

COLUMNS = ["file", "status", "face", "age", "group", "confidence", "x", "y", "w", "h"]


def to_rows(results: list) -> list:
    rows = []
    for result in results:
        if result.error:
            rows.append({"file": result.name, "status": f"خطا: {result.error}"})
        elif not result.faces:
            rows.append({"file": result.name, "status": "بدون چهره"})
        for face in result.faces:
            rows.append({"file": result.name, "status": "موفق", "face": face.number, "age": face.age,
                         "group": face.group, "confidence": face.confidence,
                         "x": face.x, "y": face.y, "w": face.w, "h": face.h})
    return rows


def to_dataframe(rows: list) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=COLUMNS)
    for column in ("face", "age", "x", "y", "w", "h"):
        frame[column] = frame[column].astype("Int64")
    return frame


def summarize(rows: list) -> dict:
    ages = [int(r["age"]) for r in rows if r.get("age") is not None]
    return {
        "images": len({r["file"] for r in rows}),
        "faces": len(ages),
        "average_age": round(sum(ages) / len(ages), 1) if ages else None,
        "min_age": min(ages) if ages else None,
        "max_age": max(ages) if ages else None,
    }


def _neutralize(value):
    # A file name such as "=cmd()" must not run as a formula in Excel.
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def to_csv_bytes(rows: list) -> bytes:
    frame = to_dataframe(rows)
    for column in ("file", "status", "group"):
        frame[column] = frame[column].map(_neutralize)
    return frame.to_csv(index=False).encode("utf-8-sig")  # BOM: Persian text in Excel


def to_json_bytes(rows: list) -> bytes:
    payload = {"summary": summarize(rows), "rows": rows}
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def save_report(rows: list, directory: Path = None) -> Path:
    directory = Path(directory or config.OUTPUT_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"report_{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
    path.write_bytes(to_csv_bytes(rows))
    return path


def list_reports(directory: Path = None) -> list:
    directory = Path(directory or config.OUTPUT_DIR)
    return sorted(directory.glob("report_*.csv"), reverse=True) if directory.is_dir() else []
