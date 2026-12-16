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
from ..bars import minute_bars
from ..sources import build_source
from . import store
from .validate import validate_bars, validate_quotes, validate_trades

BARS_STREAM = "bars_1m"
STREAMS = ("trades", "quotes", BARS_STREAM)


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


def _bars_entry(frame, minutes, report, raw_file: Path) -> dict:
    """Manifest entry of a stored day of bars: `rows` counts bars, `trades` the ticks they came from."""
    ids = frame["trade_id"]
    has_ids = ids.null_count() < ids.len()
    return {
        "rows": minutes.height,
        "trades": frame.height,
        "first_trade_id": int(ids.min()) if has_ids else None,
        "last_trade_id": int(ids.max()) if has_ids else None,
        "warnings": report.warnings,
        "raw_sha256": _sha256(raw_file),
    }


def ingest(symbol: str, start: date, end: date, stream: str = "trades", keep_raw: bool = False) -> dict:
    """Return {"ok": [...], "cached": [...], "failed": [...]} for the inclusive range of days.

    Stream `bars_1m` stores one-minute bars (with the tick count of each) instead of the trades: the
    day is downloaded and validated exactly like a day of trades, aggregated, and the raw file is
    deleted unless `keep_raw` is set or it was already there. The manifest keeps the raw file's hash
    and the first and last trade id, so the continuity check across days still works."""
    if stream not in STREAMS:
        raise TradingError(f"unknown stream '{stream}': use one of {', '.join(STREAMS)}")
    source_stream = "trades" if stream == BARS_STREAM else stream
    res = catalog.resolve(symbol, requires=(source_stream,))
    source = build_source(res.source_id, res.source)
    delivers_bars = bool(getattr(source, "delivers_bars", False))
    if delivers_bars and stream != BARS_STREAM:
        raise TradingError(
            f"source {res.source_id} delivers one-minute bars only: fetch with --stream {BARS_STREAM}"
        )
    manifest = store.manifest_path(res.source_id, res.market_id, symbol, stream)
    stored = store.manifest_by_day(manifest)
    raw = store.raw_dir(res.source_id, symbol, source_stream)

    ok, cached, failed = [], [], []
    for day in days_between(start, end):
        key = day.isoformat()
        target = store.day_path(res.source_id, res.market_id, symbol, stream, day)
        if key in stored and target.exists():
            cached.append(key)
            continue
        try:
            already_there = set(raw.iterdir()) if raw.exists() else set()
            raw_file = source.fetch_raw(symbol, source_stream, day, raw)
            if delivers_bars:
                frame = source.to_bars(raw_file)
                report = validate_bars(frame, res.capabilities, day)
            else:
                frame = source.to_trades(raw_file) if source_stream == "trades" else source.to_quotes(raw_file)
                if stream == "quotes":
                    report = validate_quotes(frame, res.capabilities, day)
                elif stream == BARS_STREAM:
                    previous_day = stored.get((day - timedelta(days=1)).isoformat()) or {}
                    report = validate_trades(
                        frame, res.capabilities, day, prev_last_id=previous_day.get("last_trade_id")
                    )
                else:
                    previous = store.last_trade_id(
                        store.day_path(res.source_id, res.market_id, symbol, stream, day - timedelta(days=1))
                    )
                    report = validate_trades(frame, res.capabilities, day, prev_last_id=previous)
            if not report.ok:
                raise DataValidationError("; ".join(report.errors))
            if stream == BARS_STREAM:
                minutes = frame if delivers_bars else minute_bars(frame)
                store.write_day(minutes, target)
                if delivers_bars:
                    entry = {"day": key, "rows": minutes.height, "trades": int(minutes["volume"].sum()),
                             "warnings": report.warnings, "raw_sha256": _sha256(raw_file)}
                else:
                    entry = {"day": key, **_bars_entry(frame, minutes, report, raw_file)}
            else:
                store.write_day(frame, target)
                entry = {"day": key, "rows": frame.height, "warnings": report.warnings,
                         "raw_sha256": _sha256(raw_file)}
            store.append_jsonl(manifest, entry)
            stored[key] = entry
            if stream == BARS_STREAM and not keep_raw and raw_file not in already_there:
                raw_file.unlink(missing_ok=True)
            ok.append({"day": key, "rows": entry["rows"], "warnings": report.warnings})
        except Exception as error:  # a failing day is that day's failure; the range continues
            failed.append({"day": key, "error": _message(error)})
    return {"ok": ok, "cached": cached, "failed": failed}
