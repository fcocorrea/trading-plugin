from datetime import date, datetime, timedelta, timezone

import polars as pl
import pytest

from trading_engine import catalog
from trading_engine.core.errors import DataValidationError, MissingCapabilityError, TradingError, UnimplementedError
from trading_engine.core.timeutil import day_bounds_us
from trading_engine.data import store
from trading_engine.data.ingest import BARS_STREAM, ingest
from trading_engine.data.load import load_bars
from trading_engine.data.validate import validate_bars
from trading_engine.markets import build_rules
from trading_engine.sources.generic_bars_csv import GenericBarsCSV

SOURCE, MARKET, SYMBOL = "generic_bars_csv", "otc_cfd", "XAUUSDc"
DAY = date(2025, 1, 2)
DAY_START_US, _ = day_bounds_us(DAY)
DAY_START_S = DAY_START_US // 1_000_000


@pytest.fixture
def workspace(isolated_env):
    (isolated_env / "catalog").mkdir()
    (isolated_env / "catalog" / "assets.yaml").write_text(
        f"{SYMBOL}:\n  market: {MARKET}\n  source: {SOURCE}\n  streams: [trades]\n", encoding="utf-8"
    )
    return isolated_env


def _source():
    return GenericBarsCSV(catalog.load_sources()[SOURCE])


def _write_raw(csv_text: str, day: date = DAY) -> None:
    raw = store.raw_dir(SOURCE, SYMBOL, "trades")
    raw.mkdir(parents=True, exist_ok=True)
    (raw / f"{day.isoformat()}.csv").write_text(csv_text, encoding="utf-8")


def _row(minute: int, o: float, h: float, l: float, c: float, v: float = 1.0) -> str:
    # minute=0 is the bar opening at 00:00, whose close time is 00:01 (DAY_START_S + 60).
    return f"{DAY_START_S + 60 + 60 * minute},{o},{h},{l},{c},{v}"


def _bars_frame(rows):
    df = pl.DataFrame(rows, schema=["ts", "open", "high", "low", "close", "volume"], orient="row")
    df = df.with_columns(pl.from_epoch("ts", time_unit="s").dt.replace_time_zone("UTC").alias("ts"))
    return df.select(
        "ts", "open", "high", "low", "close", "volume",
        pl.lit(None, dtype=pl.Float64).alias("quote_volume"),
        pl.lit(None, dtype=pl.Float64).alias("buy_volume"),
        pl.lit(None, dtype=pl.Float64).alias("sell_volume"),
        pl.col("volume").round().cast(pl.Int64).alias("n_trades"),
    )


def test_to_bars_parses_close_time_and_ohlc(tmp_path):
    path = tmp_path / "2025-01-02.csv"
    path.write_text(
        "ts,open,high,low,close,volume\n"
        f"{DAY_START_S + 60},100.0,101.0,99.5,100.5,2.4\n"
        f"{DAY_START_S + 120},100.5,100.8,99.0,99.2,0.0\n",
        encoding="utf-8",
    )
    bars = _source().to_bars(path)
    assert bars.columns == [
        "ts", "open", "high", "low", "close", "volume", "quote_volume", "buy_volume", "sell_volume", "n_trades"
    ]
    assert bars["ts"].dtype == pl.Datetime("us", "UTC")
    assert bars["ts"].dt.epoch("s").to_list() == [DAY_START_S + 60, DAY_START_S + 120]
    assert bars["high"].to_list() == [101.0, 100.8] and bars["low"].to_list() == [99.5, 99.0]
    assert bars["quote_volume"].null_count() == 2 and bars["buy_volume"].null_count() == 2
    assert bars["volume"].to_list() == [2.4, 0.0]
    assert bars["n_trades"].to_list() == [2, 0]


def test_to_bars_missing_columns_and_empty_file(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("ts,open,high,low,close\n1,2,3,4,5\n", encoding="utf-8")
    with pytest.raises(DataValidationError, match="missing columns"):
        _source().to_bars(p)
    empty = tmp_path / "empty.csv"
    empty.write_text("ts,open,high,low,close,volume\n", encoding="utf-8")
    with pytest.raises(DataValidationError, match="without rows"):
        _source().to_bars(empty)


def test_to_trades_is_refused_for_a_bars_source():
    with pytest.raises(UnimplementedError, match="bars_1m"):
        _source().to_trades(None)


def test_validate_bars_accepts_a_valid_day_with_tick_volume_warning():
    caps = catalog.capabilities_of(catalog.load_sources()[SOURCE])
    frame = _bars_frame([
        (DAY_START_S + 60, 100.0, 101.0, 99.5, 100.5, 2.0),
        (DAY_START_S + 120, 100.5, 100.8, 99.0, 99.2, 0.0),
    ])
    report = validate_bars(frame, caps, DAY)
    assert report.ok
    assert any("tick count" in w for w in report.warnings)


def test_validate_bars_rejects_inconsistent_ohlc():
    caps = catalog.capabilities_of(catalog.load_sources()[SOURCE])
    frame = _bars_frame([(DAY_START_S + 60, 100.0, 99.0, 99.5, 100.5, 1.0)])
    report = validate_bars(frame, caps, DAY)
    assert not report.ok and any("inconsistent OHLC" in e for e in report.errors)


def test_validate_bars_allows_last_close_at_next_midnight_but_not_after():
    caps = catalog.capabilities_of(catalog.load_sources()[SOURCE])
    last_close = DAY_START_S + 86_400
    ok = validate_bars(_bars_frame([(last_close, 100.0, 100.0, 100.0, 100.0, 0.0)]), caps, DAY)
    assert ok.ok and any("zero volume" in w for w in ok.warnings)
    late = validate_bars(_bars_frame([(last_close + 60, 100.0, 100.0, 100.0, 100.0, 1.0)]), caps, DAY)
    assert not late.ok and any("outside the UTC day" in e for e in late.errors)
    at_start = validate_bars(_bars_frame([(DAY_START_S, 100.0, 100.0, 100.0, 100.0, 1.0)]), caps, DAY)
    assert not at_start.ok and any("outside the UTC day" in e for e in at_start.errors)


def test_validate_bars_rejects_duplicate_timestamps_and_negative_volume():
    caps = catalog.capabilities_of(catalog.load_sources()[SOURCE])
    dup = _bars_frame([
        (DAY_START_S + 60, 100.0, 100.0, 100.0, 100.0, 1.0),
        (DAY_START_S + 60, 100.0, 100.0, 100.0, 100.0, 2.0),
    ])
    assert any("duplicate or go backwards" in e for e in validate_bars(dup, caps, DAY).errors)
    neg = _bars_frame([(DAY_START_S + 60, 100.0, 100.0, 100.0, 100.0, -1.0)])
    assert any("volume < 0" in e for e in validate_bars(neg, caps, DAY).errors)


def test_catalog_resolution_for_otc_cfd_gold(workspace):
    res = catalog.resolve(SYMBOL, requires=["trades", "volume_ticks"])
    assert res.market_id == MARKET and res.source_id == SOURCE
    with pytest.raises(MissingCapabilityError):
        catalog.resolve(SYMBOL, requires=["trades", "volume"])


def test_ingest_and_resample_bars_to_hourly(workspace):
    _write_raw(
        "ts,open,high,low,close,volume\n"
        + _row(0, 100.0, 101.0, 99.0, 100.5, 3.0) + "\n"
        + _row(1, 100.5, 102.0, 100.0, 101.5, 5.0) + "\n"
        + _row(60, 101.5, 103.0, 101.0, 102.0, 7.0) + "\n"
    )
    summary = ingest(SYMBOL, DAY, DAY, stream=BARS_STREAM)
    assert [d["day"] for d in summary["ok"]] == [DAY.isoformat()]
    assert summary["ok"][0]["warnings"]
    assert store.day_path(SOURCE, MARKET, SYMBOL, BARS_STREAM, DAY).exists()
    assert not store.day_path(SOURCE, MARKET, SYMBOL, "trades", DAY).exists()
    assert ingest(SYMBOL, DAY, DAY, stream=BARS_STREAM)["cached"] == [DAY.isoformat()]

    res = catalog.resolve(SYMBOL, requires=["trades", "volume_ticks"])
    bars, entries, ticks = load_bars(res, DAY, date(2025, 1, 3), "time", timedelta(hours=1))
    assert ticks == 15 and [e["day"] for e in entries] == [DAY.isoformat()]
    assert bars.height == 2
    first = bars.row(0, named=True)
    assert first["ts"] == datetime(2025, 1, 2, 1, 0, tzinfo=timezone.utc)
    assert first["open"] == 100.0 and first["high"] == 102.0 and first["low"] == 99.0 and first["close"] == 101.5
    assert first["volume"] == 8.0 and first["quote_volume"] is None and first["vwap"] is None
    second = bars.row(1, named=True)
    assert second["ts"] == datetime(2025, 1, 2, 2, 0, tzinfo=timezone.utc)
    assert second["volume"] == 7.0 and second["open"] == 101.5 and second["close"] == 102.0


def test_ingest_refuses_the_trades_stream_for_a_bars_source(workspace):
    with pytest.raises(TradingError, match="bars_1m"):
        ingest(SYMBOL, DAY, DAY, stream="trades")


def test_otc_cfd_session_rules_and_costs():
    cfg = catalog.load_markets()[MARKET]
    rules = build_rules(cfg, {"fee_maker_bps": 0.5, "fee_taker_bps": 0.5})
    us = lambda d: int(d.timestamp() * 1_000_000)  # noqa: E731
    assert not rules.is_tradable(us(datetime(2025, 1, 5, 21, 59, tzinfo=timezone.utc)))   # Sunday before open
    assert rules.is_tradable(us(datetime(2025, 1, 5, 22, 0, tzinfo=timezone.utc)))        # Sunday open
    assert rules.is_tradable(us(datetime(2025, 1, 6, 12, 0, tzinfo=timezone.utc)))        # Monday midday
    assert not rules.is_tradable(us(datetime(2025, 1, 6, 21, 30, tzinfo=timezone.utc)))   # daily break
    assert not rules.is_tradable(us(datetime(2025, 1, 4, 12, 0, tzinfo=timezone.utc)))    # Saturday
    assert rules.is_tradable(us(datetime(2025, 1, 3, 20, 59, tzinfo=timezone.utc)))       # Friday before close
    assert not rules.is_tradable(us(datetime(2025, 1, 3, 21, 0, tzinfo=timezone.utc)))    # Friday close
    assert rules.can_short(SYMBOL, us(datetime(2025, 1, 6, 12, 0, tzinfo=timezone.utc)))
    assert rules.fee(10_000.0, "buy", "taker") == pytest.approx(0.5)
    with pytest.raises(UnimplementedError):
        rules.settlement_events(0, 1)
    assert cfg["bars_per_year"]["4h"] == 1495


def test_backtest_fills_only_on_bars_that_traded_inside_the_session():
    from trading_engine.backtest.runner import _tradable

    rules = build_rules(catalog.load_markets()[MARKET], {"fee_maker_bps": 0.5, "fee_taker_bps": 0.5})
    utc = lambda *a: datetime(*a, tzinfo=timezone.utc)  # noqa: E731
    bars = pl.DataFrame({
        "ts": [
            utc(2025, 1, 3, 21, 0),    # Friday, opens 20:45 before the weekly close
            utc(2025, 1, 3, 21, 15),   # opens at the weekly close
            utc(2025, 1, 5, 22, 15),   # opens at the Sunday open
            utc(2025, 1, 6, 12, 0),    # inside the session, but nothing traded
            utc(2025, 1, 6, 21, 15),   # opens in the daily break
        ],
        "volume": [5.0, 5.0, 5.0, 0.0, 3.0],
    })
    tradable = _tradable(bars, rules, 15 * 60 * 1_000_000)
    assert tradable.tolist() == [True, False, True, False, False]
