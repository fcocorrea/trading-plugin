from datetime import date, timedelta

import numpy as np
import polars as pl
import pytest
from polars.testing import assert_frame_equal

from trading_engine import catalog
from trading_engine.bars import minute_bars, regroup_bars, complete_time_bars, time_bars
from trading_engine.core.schema import TRADES_SCHEMA, conform
from trading_engine.core.timeutil import day_bounds_us
from trading_engine.data.load import load_bars, load_trades
from trading_engine.data import store
from trading_engine.data import ingest as ingest_module
from trading_engine.data.ingest import BARS_STREAM, ingest

SOURCE, MARKET, SYMBOL = "generic_csv", "crypto_perp_usdt", "TESTUSDT"
D1, D2, D3 = date(2025, 1, 1), date(2025, 1, 2), date(2025, 1, 3)


@pytest.fixture
def workspace(isolated_env):
    (isolated_env / "catalog").mkdir()
    (isolated_env / "catalog" / "assets.yaml").write_text(
        f"{SYMBOL}:\n  market: {MARKET}\n  source: {SOURCE}\n  streams: [trades]\n", encoding="utf-8"
    )
    return isolated_env


def _write_day(day: date, body_rows: list[str]) -> None:
    raw = store.raw_dir(SOURCE, SYMBOL, "trades")
    raw.mkdir(parents=True, exist_ok=True)
    (raw / f"{day.isoformat()}.csv").write_text("ts,price,size\n" + "\n".join(body_rows) + "\n")


def _ms(day: date, offset: int = 0) -> int:
    return day_bounds_us(day)[0] // 1000 + offset


def test_bad_day_does_not_abort_the_range(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1"])
    _write_day(D2, ["not-a-timestamp,100,1"])
    _write_day(D3, [f"{_ms(D3)},100,1"])

    summary = ingest(SYMBOL, D1, D3)

    assert [d["day"] for d in summary["ok"]] == ["2025-01-01", "2025-01-03"]
    assert [d["day"] for d in summary["failed"]] == ["2025-01-02"]
    assert not store.day_path(SOURCE, MARKET, SYMBOL, "trades", D2).exists()


def test_file_with_rows_from_another_day_fails(workspace):
    _write_day(D1, [f"{_ms(D2)},100,1"])
    summary = ingest(SYMBOL, D1, D1)
    assert summary["failed"] and "outside the UTC day" in summary["failed"][0]["error"]


def test_parquet_without_manifest_entry_is_reingested(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1"])
    out = store.day_path(SOURCE, MARKET, SYMBOL, "trades", D1)
    out.parent.mkdir(parents=True)
    out.write_bytes(b"half-written parquet")

    summary = ingest(SYMBOL, D1, D1)

    assert [d["day"] for d in summary["ok"]] == ["2025-01-01"]
    assert store.manifest_days(store.manifest_path(SOURCE, MARKET, SYMBOL, "trades")) == {"2025-01-01"}


def test_second_run_uses_cache_and_leaves_no_part_files(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1"])
    ingest(SYMBOL, D1, D1)
    summary = ingest(SYMBOL, D1, D1)
    assert summary["cached"] == ["2025-01-01"]
    assert not list(store.data_dir(SOURCE, MARKET, SYMBOL, "trades").glob("*.part"))


def test_torn_manifest_line_does_not_hide_the_stored_days(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1"])
    _write_day(D2, [f"{_ms(D2)},100,1"])
    ingest(SYMBOL, D1, D1)
    manifest = store.manifest_path(SOURCE, MARKET, SYMBOL, "trades")
    with manifest.open("a", encoding="utf-8") as f:
        f.write('{"day": "2025-01-02", "rows": 1\n')  # a crash in the middle of an append

    summary = ingest(SYMBOL, D1, D2)

    assert summary["cached"] == ["2025-01-01"]
    assert [d["day"] for d in summary["ok"]] == ["2025-01-02"]
    assert store.manifest_days(manifest) == {"2025-01-01", "2025-01-02"}


class _FakeSource:
    """Writes a raw file per day and returns the trades of that day, like an adapter that downloads."""

    def __init__(self, trades_of_day):
        self._trades_of_day = trades_of_day

    def fetch_raw(self, symbol, stream, day, raw_dir):
        raw_dir.mkdir(parents=True, exist_ok=True)
        path = raw_dir / f"{day.isoformat()}.fake"
        path.write_text("downloaded")
        return path

    def to_trades(self, raw):
        return self._trades_of_day(date.fromisoformat(raw.stem))


def _synthetic_trades(day: date, first_id: int = 1, n: int = 400, seed: int = 0) -> pl.DataFrame:
    rng = np.random.default_rng(seed + day.toordinal())
    start_us, _ = day_bounds_us(day)
    ts = np.sort(rng.integers(start_us, start_us + 86_400_000_000, n))
    price = 100.0 + np.cumsum(rng.normal(0, 0.05, n))
    size = rng.uniform(0.1, 2.0, n)
    frame = pl.DataFrame({
        "trade_id": np.arange(first_id, first_id + n), "price": price, "size": size, "quote_volume": price * size,
        "aggressor_side": rng.choice(["buy", "sell"], n), "ts_exchange_us": ts,
    })
    return conform(frame, TRADES_SCHEMA)


@pytest.mark.parametrize("cadence", [timedelta(minutes=1), timedelta(minutes=5), timedelta(hours=1), timedelta(hours=4), timedelta(days=1)])
def test_bars_regrouped_from_minute_bars_equal_bars_of_the_trades(cadence):
    days = [D1, D2, D3]
    trades = pl.concat([_synthetic_trades(day) for day in days])
    stored = pl.concat([minute_bars(_synthetic_trades(day)) for day in days])
    regrouped = complete_time_bars(regroup_bars(stored, cadence), "X", cadence, True)
    assert_frame_equal(regrouped, time_bars(trades, "X", cadence), rtol=1e-12, atol=0)


def test_minute_bars_keep_the_tick_count_and_do_not_invent_a_notional():
    trades = _synthetic_trades(D1, n=50)
    minutes = minute_bars(trades)
    assert minutes["n_trades"].sum() == 50
    assert minutes["volume"].sum() == pytest.approx(trades["size"].sum())
    ticks = trades.with_columns(pl.lit(None, dtype=pl.Float64).alias("quote_volume"))
    assert minute_bars(ticks)["quote_volume"].null_count() == minute_bars(ticks).height


def test_bars_stream_stores_minute_bars_and_no_trades(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1", f"{_ms(D1, 30_000)},101,2", f"{_ms(D1, 90_000)},102,3"])

    summary = ingest(SYMBOL, D1, D1, stream=BARS_STREAM)

    assert [d["day"] for d in summary["ok"]] == ["2025-01-01"]
    assert store.day_path(SOURCE, MARKET, SYMBOL, BARS_STREAM, D1).exists()
    assert not store.day_path(SOURCE, MARKET, SYMBOL, "trades", D1).exists()
    entry = store.manifest_by_day(store.manifest_path(SOURCE, MARKET, SYMBOL, BARS_STREAM))["2025-01-01"]
    assert entry["rows"] == 2 and entry["trades"] == 3 and entry["raw_sha256"]
    assert summary["ok"][0]["rows"] == 2
    assert ingest(SYMBOL, D1, D1, stream=BARS_STREAM)["cached"] == ["2025-01-01"]


def test_bars_are_loaded_from_the_minute_store_when_there_are_no_trades(workspace):
    _write_day(D1, [f"{_ms(D1)},100,1", f"{_ms(D1, 30_000)},101,2", f"{_ms(D1, 3_700_000)},102,3"])
    _write_day(D2, [f"{_ms(D2)},102,1"])
    ingest(SYMBOL, D1, D2, stream=BARS_STREAM)
    res = catalog.resolve(SYMBOL, requires=["trades", "volume"])

    bars, entries, ticks = load_bars(res, D1, date(2025, 1, 3), "time", timedelta(hours=1))
    assert ticks == 4 and [e["day"] for e in entries] == ["2025-01-01", "2025-01-02"]
    assert bars["volume"].sum() == 7 and bars["n_trades"].sum() == 4
    assert bars["close"][0] == 101

    with pytest.raises(Exception, match="bars_1m store does not cover it either"):
        load_bars(res, D1, date(2025, 1, 4), "time", timedelta(hours=1))


def test_bars_stream_deletes_what_it_downloaded_unless_asked_to_keep_it(workspace, monkeypatch):
    monkeypatch.setattr(ingest_module, "build_source", lambda *_: _FakeSource(_synthetic_trades))
    raw = store.raw_dir(SOURCE, SYMBOL, "trades")

    ingest(SYMBOL, D1, D1, stream=BARS_STREAM)
    ingest(SYMBOL, D2, D2, stream=BARS_STREAM, keep_raw=True)

    assert not (raw / "2025-01-01.fake").exists()
    assert (raw / "2025-01-02.fake").exists()
    assert store.day_path(SOURCE, MARKET, SYMBOL, BARS_STREAM, D1).exists()


def test_bars_stream_keeps_the_trade_id_continuity_check_across_days(workspace, monkeypatch):
    firsts = {D1: 1, D2: 401, D3: 900}
    monkeypatch.setattr(ingest_module, "build_source",
                        lambda *_: _FakeSource(lambda day: _synthetic_trades(day, first_id=firsts[day])))

    summary = ingest(SYMBOL, D1, D3, stream=BARS_STREAM)

    warnings = {d["day"]: d["warnings"] for d in summary["ok"]}
    assert warnings["2025-01-02"] == []
    assert any("gap at the boundary" in w for w in warnings["2025-01-03"])
    entry = store.manifest_by_day(store.manifest_path(SOURCE, MARKET, SYMBOL, BARS_STREAM))["2025-01-02"]
    assert entry["first_trade_id"] == 401 and entry["last_trade_id"] == 800
