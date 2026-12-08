"""Workspace layout of the data, and the small file primitives around it.

    data/raw/{source}/{symbol}/{stream}/...                 original downloads and recordings
    data/{source}/{market}/{symbol}/{stream}/{day}.parquet  validated days
    data/{source}/{market}/{symbol}/{stream}/manifest.jsonl one line per accepted day

A Parquet file is written to `.part` and renamed at its final path, and only then does its
manifest entry exist. So a file at the final path is always complete and validated, and a day
whose entry is missing is fetched again.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import polars as pl

from ..core.paths import workspace_root

MANIFEST_NAME = "manifest.jsonl"


def data_root() -> Path:
    return workspace_root() / "data"


def raw_base(source_id: str) -> Path:
    return data_root() / "raw" / source_id


def raw_dir(source_id: str, symbol: str, stream: str) -> Path:
    return raw_base(source_id) / symbol / stream


def data_dir(source_id: str, market_id: str, symbol: str, stream: str) -> Path:
    return data_root() / source_id / market_id / symbol / stream


def day_path(source_id: str, market_id: str, symbol: str, stream: str, day: date) -> Path:
    return data_dir(source_id, market_id, symbol, stream) / f"{day.isoformat()}.parquet"


def manifest_path(source_id: str, market_id: str, symbol: str, stream: str) -> Path:
    return data_dir(source_id, market_id, symbol, stream) / MANIFEST_NAME


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_manifest(path: Path) -> list[dict]:
    """Entries in file order. A torn line left by a crash is skipped: its day has no entry and is
    fetched again, which is exactly the recovery the write order is designed for."""
    if not path.exists():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def manifest_by_day(path: Path) -> dict[str, dict]:
    """The last entry for a day wins, so a re-ingested day replaces the earlier one."""
    by_day: dict[str, dict] = {}
    for entry in read_manifest(path):
        by_day[str(entry.get("day"))] = entry
    return by_day


def manifest_days(path: Path) -> set[str]:
    return set(manifest_by_day(path))


def write_day(frame: pl.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    try:
        frame.write_parquet(part)
        part.replace(path)
    finally:
        if part.exists():
            part.unlink()


def read_day(path: Path) -> pl.DataFrame:
    return pl.read_parquet(path)


def last_trade_id(path: Path) -> int | None:
    """Greatest trade id of a stored day, or None when the day is absent or has no ids."""
    if not path.exists():
        return None
    ids = pl.read_parquet(path, columns=["trade_id"])["trade_id"]
    return None if ids.null_count() == ids.len() else int(ids.max())
