"""Your own one-minute OHLCV bar files in data/raw/generic_bars_csv/{SYMBOL}/trades/{YYYY-MM-DD}.csv.

One row per one-minute bar, stamped with its CLOSE time in UTC (the convention of the bar store:
a bar stamped t covers [t - 1 minute, t)). Required columns: `ts, open, high, low, close, volume`.
`ts` is numeric (ns, us, ms or s, detected by magnitude). The file belongs to the UTC day of the
bar's opening minute: its first close can be 00:01 of that day and its last close can be 00:00 of
the next day.

The source is declared with `volume_unit: ticks` in sources.yaml: `volume` is the feed's
activity/tick-volume proxy, not traded size. It meets `volume_ticks` only, `quote_volume` and
`vwap` stay null, and no buy/sell split is invented. Fetch it with `--stream bars_1m`; each row is
a bar, not a tick.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl

from ..bars import STORED_BAR_COLUMNS
from ..core.errors import DataValidationError, UnimplementedError
from ..core.interfaces import Capabilities
from ..core.timeutil import days_between, detect_unit, to_us

REQUIRED = ("ts", "open", "high", "low", "close", "volume")


class GenericBarsCSV:
    """Adapter for already-downloaded 1-minute bar CSVs (see the module docstring)."""

    delivers_bars = True

    def __init__(self, config: dict):
        self.name = "generic_bars_csv"
        self.capabilities = Capabilities(**config["capabilities"])

    def list_days(self, symbol: str, start: date, end: date) -> list[date]:
        return days_between(start, end)

    def fetch_raw(self, symbol: str, stream: str, day: date, raw_dir: Path) -> Path:
        # The CSV files are already on disk: "fetch" only locates the file.
        return raw_dir / f"{day.isoformat()}.csv"

    def to_trades(self, raw: Path) -> pl.DataFrame:
        raise UnimplementedError(
            "generic_bars_csv delivers one-minute bars only: use `trading-engine fetch ... --stream bars_1m`"
        )

    def to_quotes(self, raw: Path) -> pl.DataFrame:
        raise UnimplementedError("generic_bars_csv does not deliver quotes")

    def to_bars(self, raw: Path) -> pl.DataFrame:
        if not raw.exists():
            raise DataValidationError(
                f"missing file {raw}. Put it at that path (see the add-source skill)"
            )
        df = pl.read_csv(raw, infer_schema_length=10_000)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise DataValidationError(f"{raw.name}: missing columns {missing}")
        if df.height == 0:
            raise DataValidationError(f"{raw.name}: file without rows")
        unit = detect_unit(int(df["ts"].cast(pl.Int64).max()))
        ts = to_us(pl.col("ts").cast(pl.Int64), unit)
        volume = pl.col("volume").cast(pl.Float64)
        return df.select(
            pl.from_epoch(ts, time_unit="us").dt.replace_time_zone("UTC").alias("ts"),
            pl.col("open").cast(pl.Float64),
            pl.col("high").cast(pl.Float64),
            pl.col("low").cast(pl.Float64),
            pl.col("close").cast(pl.Float64),
            volume.alias("volume"),
            pl.lit(None, dtype=pl.Float64).alias("quote_volume"),
            pl.lit(None, dtype=pl.Float64).alias("buy_volume"),
            pl.lit(None, dtype=pl.Float64).alias("sell_volume"),
            volume.round().cast(pl.Int64).alias("n_trades"),
        ).select(STORED_BAR_COLUMNS)
