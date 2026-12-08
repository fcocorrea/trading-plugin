"""Fetch a range of days, validate each one and store the accepted days as Parquet.

One bad day does not abort the range: it is reported, nothing is stored for it, and the next day
is tried. Every stored day is recorded in the manifest with the hash of the raw file it came from,
which is what the runner fingerprints and what makes an identical rerun reusable.
"""
from __future__ import annotations

import hashlib
from datetime import date, timedelta
from pathlib import Path

from .. import catalog
from ..core.errors import DataValidationError, TradingError
from ..core.timeutil import days_between
from ..sources import build_source
from . import store
from .validate import validate_quotes, validate_trades

STREAMS = ("trades", "quotes")


def _message(error: Exception) -> str:
    if isinstance(error, TradingError):
        return str(error)
    return f"{type(error).__name__}: {error}"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ingest(symbol: str, start: date, end: date, stream: str = "trades") -> dict:
    """Return {"ok": [...], "cached": [...], "failed": [...]} for the inclusive range of days."""
    if stream not in STREAMS:
        raise TradingError(f"unknown stream '{stream}': use one of {', '.join(STREAMS)}")
    res = catalog.resolve(symbol, requires=(stream,))
    source = build_source(res.source_id, res.source)
    manifest = store.manifest_path(res.source_id, res.market_id, symbol, stream)
    stored = store.manifest_by_day(manifest)
    raw = store.raw_dir(res.source_id, symbol, stream)

    ok, cached, failed = [], [], []
    for day in days_between(start, end):
        key = day.isoformat()
        target = store.day_path(res.source_id, res.market_id, symbol, stream, day)
        if key in stored and target.exists():
            cached.append(key)
            continue
        try:
            raw_file = source.fetch_raw(symbol, stream, day, raw)
            frame = source.to_trades(raw_file) if stream == "trades" else source.to_quotes(raw_file)
            if stream == "trades":
                previous = store.last_trade_id(
                    store.day_path(res.source_id, res.market_id, symbol, stream, day - timedelta(days=1))
                )
                report = validate_trades(frame, res.capabilities, day, prev_last_id=previous)
            else:
                report = validate_quotes(frame, res.capabilities, day)
            if not report.ok:
                raise DataValidationError("; ".join(report.errors))
            store.write_day(frame, target)
            store.append_jsonl(manifest, {
                "day": key,
                "rows": frame.height,
                "warnings": report.warnings,
                "raw_sha256": _sha256(raw_file),
            })
            ok.append({"day": key, "rows": frame.height, "warnings": report.warnings})
        except Exception as error:  # a failing day is that day's failure; the range continues
            failed.append({"day": key, "error": _message(error)})
    return {"ok": ok, "cached": cached, "failed": failed}
