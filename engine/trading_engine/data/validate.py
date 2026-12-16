"""Day validation. A day that breaks a rule here is rejected: no Parquet, no manifest entry.

The rules are the ones the `data-schema` skill documents: volume comes from the source's declared
unit, prices and sizes are positive, timestamps are inside the file's UTC day and never go
backwards, trade ids are unique, and a declared aggressor side cannot be missing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

import polars as pl

from ..core.interfaces import TICK_VOLUME_UNIT, VOLUME_UNITS, Capabilities
from ..core.timeutil import day_bounds_us

SIDES = ("buy", "sell")


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _check_time(frame: pl.DataFrame, day: date, report: ValidationReport) -> None:
    """Every timestamp inside [midnight, midnight + 24h) of the file's UTC day, in order."""
    start_us, end_us = day_bounds_us(day)
    outside = frame.filter((pl.col("ts_exchange_us") < start_us) | (pl.col("ts_exchange_us") >= end_us))
    if outside.height:
        first = int(outside["ts_exchange_us"].min())
        report.errors.append(
            f"{outside.height} rows outside the UTC day [{start_us}, {end_us}) "
            f"(first: {first}); the file belongs to {day.isoformat()} and every row must be inside it"
        )
    backwards = frame.filter(pl.col("ts_exchange_us").diff() < 0)
    if backwards.height:
        report.errors.append(f"{backwards.height} timestamps go backwards")


def _check_positive(frame: pl.DataFrame, columns: tuple[str, ...], report: ValidationReport) -> None:
    for column in columns:
        if frame[column].null_count():
            report.errors.append(f"{frame[column].null_count()} rows with a null {column}")
            continue
        bad = frame.filter(pl.col(column) <= 0)
        if bad.height:
            report.errors.append(f"{bad.height} rows with {column} <= 0")


def _check_volume(capabilities: Capabilities, report: ValidationReport) -> None:
    unit = capabilities.volume_unit
    if not capabilities.trades:
        report.errors.append("the source does not provide trades")
    elif unit == "none":
        report.errors.append(
            "the source declares no volume: a trade count or an update rate is not traded size, "
            "so it does not meet any volume requirement"
        )
    elif unit == TICK_VOLUME_UNIT:
        report.warnings.append(
            "volume is a tick count, not traded size: it meets volume_ticks only, it carries no "
            "notional, and the results may be distorted by it"
        )
    elif unit not in VOLUME_UNITS:
        report.errors.append(f"unknown volume_unit '{unit}'")


def _check_side(frame: pl.DataFrame, capabilities: Capabilities, report: ValidationReport) -> None:
    side = frame["aggressor_side"]
    unknown = sorted({v for v in side.drop_nulls().unique().to_list() if v not in SIDES})
    if unknown:
        report.errors.append(f"unknown aggressor_side values {unknown}: expected 'buy' or 'sell'")
    missing = side.null_count()
    if missing and capabilities.aggressor_side:
        report.errors.append(f"{missing} rows without aggressor_side, which the source declares it delivers")


def _check_trade_ids(frame: pl.DataFrame, report: ValidationReport, prev_last_id: int | None) -> None:
    ids = frame["trade_id"]
    missing = ids.null_count()
    if missing == frame.height:
        report.warnings.append("no trade_id: duplicates and gaps cannot be detected")
        return
    if missing:
        report.errors.append(f"{missing} rows without trade_id while others have one")
        return
    if ids.n_unique() != frame.height:
        report.errors.append(f"duplicated trade_id: {frame.height - ids.n_unique()} repeats")
    diffs = ids.sort().diff().drop_nulls()
    gaps = diffs.filter(diffs > 1).len()
    if gaps:
        report.warnings.append(f"{gaps} gaps in trade_id")
    if prev_last_id is not None:
        first = int(ids.min())
        if first <= prev_last_id:
            report.errors.append(
                f"trade_id overlaps the previous day (previous last {prev_last_id}, first {first})"
            )
        elif first > prev_last_id + 1:
            report.warnings.append("gap at the boundary with the previous day")


def validate_trades(
    frame: pl.DataFrame,
    capabilities: Capabilities,
    day: date,
    prev_last_id: int | None = None,
) -> ValidationReport:
    """Validate one day of normalized trades. `prev_last_id` is the last trade id of the day before,
    used to spot an overlap or a hole at the day boundary."""
    report = ValidationReport()
    if frame.height == 0:
        report.errors.append("no rows")
        return report
    _check_volume(capabilities, report)
    _check_positive(frame, ("price", "size"), report)
    _check_time(frame, day, report)
    _check_side(frame, capabilities, report)
    _check_trade_ids(frame, report, prev_last_id)
    return report


def validate_bars(frame: pl.DataFrame, capabilities: Capabilities, day: date) -> ValidationReport:
    """Validate one day of normalized one-minute bars (`ts` is the bar close time, in UTC).

    A bar file belongs to the UTC day of the bar's opening minute: closes lie in
    (day start, day end], so the last bar of the day closes at the next midnight. `volume` is the
    source's activity/tick proxy (negative values rejected; a flat closed-market day may have zero
    volume and is accepted with a warning). OHLC must be internally consistent."""
    report = ValidationReport()
    if frame.height == 0:
        report.errors.append("no rows")
        return report
    _check_volume(capabilities, report)
    _check_positive(frame, ("open", "high", "low", "close"), report)
    volume = frame["volume"]
    if volume.null_count():
        report.errors.append(f"{volume.null_count()} rows with a null volume")
    else:
        bad_volume = frame.filter(pl.col("volume") < 0)
        if bad_volume.height:
            report.errors.append(f"{bad_volume.height} rows with volume < 0")
        elif float(volume.max()) == 0.0:
            report.warnings.append("zero volume for the whole day (closed session?); no bar can be traded")
    inconsistent = frame.filter(
        (pl.col("high") < pl.max_horizontal("open", "close"))
        | (pl.col("low") > pl.min_horizontal("open", "close"))
        | (pl.col("high") < pl.col("low"))
    )
    if inconsistent.height:
        report.errors.append(f"{inconsistent.height} bars with inconsistent OHLC (high/low vs open/close)")
    if frame["ts"].dtype != pl.Datetime("us", "UTC"):
        report.errors.append(f"ts must be a UTC microsecond datetime, not {frame['ts'].dtype}")
        return report
    start_us, end_us = day_bounds_us(day)
    ts = frame["ts"].dt.epoch("us")
    outside = frame.filter((ts <= start_us) | (ts > end_us))
    if outside.height:
        first = int(outside["ts"].dt.epoch("us").min())
        report.errors.append(
            f"{outside.height} bars outside the UTC day ({day.isoformat()}] close times "
            f"(first: {first} us); a bar file belongs to the day of its opening minute"
        )
    not_increasing = frame.filter((ts.diff() <= 0).fill_null(False))
    if not_increasing.height:
        report.errors.append(f"{not_increasing.height} bar timestamps duplicate or go backwards")
    return report


def validate_quotes(frame: pl.DataFrame, capabilities: Capabilities, day: date) -> ValidationReport:
    """Validate one day of normalized quotes. Crossed quotes are a warning: they happen in very
    active moments, and rejecting the whole day for them would lose real data."""
    report = ValidationReport()
    if frame.height == 0:
        report.errors.append("no rows")
        return report
    if not capabilities.quotes:
        report.errors.append("the source does not provide quotes")
    _check_positive(frame, ("bid_px", "ask_px", "bid_sz", "ask_sz"), report)
    _check_time(frame, day, report)
    crossed = frame.filter(pl.col("bid_px") >= pl.col("ask_px"))
    if crossed.height:
        report.warnings.append(f"{crossed.height} crossed quotes (bid >= ask)")
    return report
