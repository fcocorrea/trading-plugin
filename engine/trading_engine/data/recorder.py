"""Live bookTicker (L1 quotes) recorder. Public data only: it never authenticates nor sends orders.

    data/raw/binance_um_futures/{SYMBOL}/quotes/{YYYY-MM-DD}.jsonl  one message per line
    data/raw/binance_um_futures/recorder_events.jsonl               connections and disconnections

The history of bookTicker is not verified for the historical adapter, so quotes are recorded live.
Each file is flushed on every message and rotated at UTC midnight: a killed process loses at most
the message it was writing, and a day of quotes cannot be recovered later.
"""
from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import TextIO

import websockets

from .. import catalog
from ..core.errors import CatalogError, TradingError
from . import store

SOURCE = "binance_um_futures"
WS_URL = "wss://fstream.binance.com/stream?streams="
MAX_BACKOFF_S = 60.0


def _now_us() -> int:
    return time.time_ns() // 1000


def _utc_day(ts_us: int) -> str:
    return datetime.fromtimestamp(ts_us / 1_000_000, tz=timezone.utc).date().isoformat()


def _log(path: Path, event: str, **detail) -> None:
    store.append_jsonl(path, {"ts_recv_us": _now_us(), "event": event, **detail})


class _DailyWriter:
    """One JSONL file per UTC day, rotated on its own so a recording never lands in the wrong day."""

    def __init__(self, symbol: str):
        self.directory = store.raw_dir(SOURCE, symbol, "quotes")
        self.day: str | None = None
        self._file: TextIO | None = None

    def write(self, record: dict) -> None:
        day = _utc_day(record["ts_recv_us"])
        if day != self.day:
            self.close()
            self.directory.mkdir(parents=True, exist_ok=True)
            self._file = (self.directory / f"{day}.jsonl").open("a", encoding="utf-8")
            self.day = day
        self._file.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._file.flush()

    def close(self) -> None:
        if self._file is not None:
            self._file.close()
        self._file = None
        self.day = None


def _normalize(payload: dict, ts_recv_us: int) -> dict | None:
    data = payload.get("data")
    if not isinstance(data, dict):
        return None
    try:
        return {
            "ts_recv_us": ts_recv_us,
            "symbol": str(data["s"]),
            "bid_px": float(data["b"]),
            "bid_sz": float(data["B"]),
            "ask_px": float(data["a"]),
            "ask_sz": float(data["A"]),
        }
    except (KeyError, TypeError, ValueError):
        return None


async def _record(symbols: list[str], events: Path) -> None:
    url = WS_URL + "/".join(f"{symbol.lower()}@bookTicker" for symbol in symbols)
    writers = {symbol: _DailyWriter(symbol) for symbol in symbols}
    backoff = 1.0
    while True:
        _log(events, "connecting", symbols=symbols)
        started = time.monotonic()
        try:
            async with websockets.connect(url, ping_interval=20, ping_timeout=20) as ws:
                _log(events, "connected")
                async for message in ws:
                    try:
                        payload = json.loads(message)
                    except json.JSONDecodeError:
                        _log(events, "ignored_message", reason="not json")
                        continue
                    record = _normalize(payload, _now_us())
                    if record is not None and record["symbol"] in writers:
                        writers[record["symbol"]].write(record)
        except asyncio.CancelledError:
            raise
        except Exception as error:  # network failure: reconnect, never lose the session silently
            _log(events, "disconnected", detail=f"{type(error).__name__}: {error}")
        finally:
            for writer in writers.values():
                writer.close()
        if time.monotonic() - started > 60:
            backoff = 1.0
        _log(events, "reconnecting", seconds=backoff)
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, MAX_BACKOFF_S)


def run(symbols: list[str]) -> int:
    """Record until interrupted (Ctrl+C). Symbols must be declared assets of the workspace."""
    wanted = sorted({symbol.strip().upper() for symbol in symbols if symbol.strip()})
    if not wanted:
        raise TradingError("no symbols to record")
    declared = catalog.load_assets()
    missing = [symbol for symbol in wanted if symbol not in declared]
    if missing:
        raise CatalogError(
            f"not declared in the workspace catalog: {', '.join(missing)}. Declare them first (/trading/add-asset)"
        )

    events = store.raw_base(SOURCE) / "recorder_events.jsonl"
    _log(events, "started", symbols=wanted)
    print(f"recording {', '.join(wanted)} -> data/raw/{SOURCE}/<symbol>/quotes/; Ctrl+C stops it")
    try:
        asyncio.run(_record(wanted, events))
    except KeyboardInterrupt:
        print("stopped")
    finally:
        _log(events, "stopped", symbols=wanted)
    return 0
