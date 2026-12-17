"""Feature families of ema_cross_trend_volume_15m (USTECc, 15m decision bars, US cash session).

Every column is causal: row t reads rows <= t. Bars are stamped with their close in UTC; the session day and the clock
are New York time. The moving averages run on the series of cash bars of regular sessions (bars that open between 09:30
and 15:45 New York and traded), across sessions: the overnight book and the flat bars of closed hours are left out, so
the averages measure the cash market. Other rows carry no features.

EMAs: exponential moving averages of the cash closes with spans FAST, SLOW and TREND bars (adjust=False). TREND = 80 cash
bars is about three sessions: the macro view of the trend, on the same timeframe.
"""
from __future__ import annotations

from datetime import date, timedelta

import polars as pl
from trading_engine import indicators

NEW_YORK = "America/New_York"
BAR_MINUTES = 15
OPEN_MINUTE = 9 * 60 + 30
LAST_CASH_OPEN = 15 * 60 + 45
FIRST_ENTRY_OPEN = 9 * 60 + 45
LAST_ENTRY_OPEN = 14 * 60 + 30
LAST_HOLD_OPEN = 15 * 60 + 15
ATR_PERIOD = 14
FAST, SLOW, TREND = 9, 21, 80
SLOPE_BARS = 4
VOLUME_BARS = 20
SWING_BARS = 5
SPECIAL_CLOSURES = (date(2025, 1, 9),)
# New Year's Eve sessions the Exness feed ended before 15:00 New York (2019-12-31 at 14:00, 2021-12-31 at 15:00).
FEED_SHORT_DAYS = (date(2019, 12, 31), date(2021, 12, 31))


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    following = date(year + (month == 12), month % 12 + 1, 1)
    last = following - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _easter(year: int) -> date:
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _observed(holiday: date) -> date:
    if holiday.weekday() == 5:
        return holiday - timedelta(days=1)
    if holiday.weekday() == 6:
        return holiday + timedelta(days=1)
    return holiday


def nyse_closed_days(year: int) -> set[date]:
    """Full-day NYSE closures of a year (rules in force 2019-2026, plus the one-off closures)."""
    days = {
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _easter(year) - timedelta(days=2),
        _last_weekday(year, 5, 0),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        _observed(date(year, 7, 4)),
        _observed(date(year, 12, 25)),
    }
    new_year = date(year, 1, 1)
    if new_year.weekday() != 5:
        days.add(_observed(new_year))
    if year >= 2022:
        days.add(_observed(date(year, 6, 19)))
    days.update(d for d in SPECIAL_CLOSURES if d.year == year)
    return days


def nyse_early_close_days(year: int) -> set[date]:
    """Days the NYSE closes at 13:00 New York time."""
    candidates = {_nth_weekday(year, 11, 3, 4) + timedelta(days=1), date(year, 7, 3), date(year, 12, 24)}
    closed = nyse_closed_days(year)
    return {d for d in candidates if d.weekday() < 5 and d not in closed and (d.month != 7 or d.weekday() < 4)}


def non_session_days(first_year: int, last_year: int) -> list[date]:
    days: set[date] = set()
    for year in range(first_year, last_year + 1):
        days |= nyse_closed_days(year) | nyse_early_close_days(year) | {d for d in FEED_SHORT_DAYS if d.year == year}
    return sorted(days)


def session_view(bars: pl.DataFrame) -> pl.DataFrame:
    """Per row: New York `day` and `open_minute`, whether the bar is a cash bar of a regular session, and on cash bars
    the three EMAs, the previous cash bar's fast-minus-slow spread, the trend EMA's change over SLOPE_BARS cash bars,
    the mean tick volume of the previous VOLUME_BARS cash bars, the lowest low and highest high of the last SWING_BARS
    cash bars of the same session (fewer early in the session; never across the night), and the ATR of the risk profile."""
    opened = (pl.col("ts") - pl.duration(minutes=BAR_MINUTES)).dt.convert_time_zone(NEW_YORK)
    years = bars["ts"].dt.convert_time_zone(NEW_YORK).dt.year()
    skipped = non_session_days(int(years.min()) - 1, int(years.max()) + 1)
    frame = bars.select("high", "low", "close", "volume", opened.dt.date().alias("day"),
                        (opened.dt.hour().cast(pl.Int32) * 60 + opened.dt.minute()).alias("open_minute"))
    frame = frame.with_columns(
        ((pl.col("day").dt.weekday() <= 5) & ~pl.col("day").is_in(skipped)
         & pl.col("open_minute").is_between(OPEN_MINUTE, LAST_CASH_OPEN) & (pl.col("volume") > 0)).alias("is_cash"),
    ).with_columns(indicators.atr(bars, ATR_PERIOD).alias("atr")).with_row_index("row")

    def ema(span: int) -> pl.Expr:
        return pl.col("close").ewm_mean(span=span, adjust=False, min_samples=span)

    cash = frame.filter(pl.col("is_cash")).with_columns(
        ema(FAST).alias("ema_fast"), ema(SLOW).alias("ema_slow"), ema(TREND).alias("ema_trend"),
    ).with_columns(
        (pl.col("ema_fast") - pl.col("ema_slow")).shift(1).alias("previous_spread"),
        (pl.col("ema_trend") - pl.col("ema_trend").shift(SLOPE_BARS)).alias("trend_change"),
        pl.col("volume").shift(1).rolling_mean(VOLUME_BARS).alias("volume_mean"),
        pl.col("low").rolling_min(SWING_BARS, min_samples=1).over("day").alias("swing_low"),
        pl.col("high").rolling_max(SWING_BARS, min_samples=1).over("day").alias("swing_high"),
    ).select("row", "ema_fast", "ema_slow", "ema_trend", "previous_spread", "trend_change", "volume_mean",
             "swing_low", "swing_high")
    return frame.join(cash, on="row", how="left", maintain_order="left").drop("row")


def spread() -> pl.Expr:
    return pl.col("ema_fast") - pl.col("ema_slow")


def ema_spread(bars: pl.DataFrame) -> pl.DataFrame:
    v = session_view(bars)
    return v.select(
        pl.when(pl.col("is_cash")).then(spread() / pl.col("atr")).alias("15m_ema_9_21_spread_atr"),
        pl.when(pl.col("is_cash")).then((spread() - pl.col("previous_spread")) / pl.col("atr"))
        .alias("15m_ema_9_21_spread_change_atr"),
    ).fill_nan(None)


def trend_slope(bars: pl.DataFrame) -> pl.DataFrame:
    v = session_view(bars)
    return v.select(pl.when(pl.col("is_cash")).then(pl.col("trend_change") / pl.col("atr"))
                    .alias("15m_ema_80_slope_4_atr")).fill_nan(None)


def volume_ratio(bars: pl.DataFrame) -> pl.DataFrame:
    v = session_view(bars)
    return v.select(pl.when(pl.col("is_cash")).then(pl.col("volume") / pl.col("volume_mean"))
                    .alias("15m_volume_ratio_20")).fill_nan(None)
