"""Feature families of bos_fvg_retrace_15m (USTECc, 15m decision bars, US cash session).

Every column is causal: row t reads rows <= t. Bars are stamped with their close in UTC; the session day and the clock
are New York time. Cash bars are the bars of a regular US session that open 09:30 to 15:45 New York and traded; the
overnight book and closed hours carry no features.

Structure: swings are 5-bar fractals (PIVOT_BARS = 2 on each side) of the series of cash bars, across sessions, known
only once their right side has closed. A break of structure up (BOS) is the first cash close above the last confirmed
swing high; down mirrors it.

Fair value gap (FVG): three consecutive cash bars of the same session where the third bar's low is above the first
bar's high (bullish; the middle bar is the displacement that left the gap). A BOS FVG is one whose middle or third bar
made the BOS in the gap's direction, with the middle bar's tick volume above the mean of the previous 20 cash bars.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import polars as pl
from trading_engine import indicators

NEW_YORK = "America/New_York"
BAR_MINUTES = 15
FIRST_ENTRY_OPEN = 9 * 60 + 45
LAST_ENTRY_OPEN = 14 * 60 + 30
RETRACE_BARS = 12

# ---- Session calendar, cash-bar view, confirmed pivots and barrier emulation (shared by strategies 67-74) ----

OPEN_MINUTE = 9 * 60 + 30
LAST_CASH_OPEN = 16 * 60 - BAR_MINUTES
LAST_HOLD_OPEN = 15 * 60 + 45 - 2 * BAR_MINUTES
ATR_PERIOD = 14
VOLUME_BARS = 20
PIVOT_BARS = 2
SPECIAL_CLOSURES = (date(2025, 1, 9),)
# New Year's Eve sessions the Exness feed ended before 15:00 New York (2019-12-31 at 14:00, 2021-12-31 at 15:00).
FEED_SHORT_DAYS = (date(2019, 12, 31), date(2021, 12, 31))
# Mirrors of risk_profile.yaml (structural stop, 2026-12-17) and of costs.slippage_bps, used only to go flat after the
# engine's own barriers so that it does not re-enter: the engine places the real stop, target and break-even.
BUFFER_ATR = 0.25
REWARD_RISK = 2.0
BREAK_EVEN_TRIGGER_R = 1.0
COST_COVER = 2 * 0.5e-4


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


def base_view(bars: pl.DataFrame) -> pl.DataFrame:
    """Per row: OHLCV, the New York `day` and `open_minute` of the bar, `is_cash` (a bar of a regular US session that
    opens 09:30 to 15:55 New York and traded), the risk profile's ATR(14) of the decision cadence and, on cash bars, the
    mean tick volume of the previous VOLUME_BARS cash bars (across sessions, the overnight book left out)."""
    opened = (pl.col("ts") - pl.duration(minutes=BAR_MINUTES)).dt.convert_time_zone(NEW_YORK)
    years = bars["ts"].dt.convert_time_zone(NEW_YORK).dt.year()
    skipped = non_session_days(int(years.min()) - 1, int(years.max()) + 1)
    frame = bars.select("open", "high", "low", "close", "volume", opened.dt.date().alias("day"),
                        (opened.dt.hour().cast(pl.Int32) * 60 + opened.dt.minute()).alias("open_minute"))
    frame = frame.with_columns(
        ((pl.col("day").dt.weekday() <= 5) & ~pl.col("day").is_in(skipped)
         & pl.col("open_minute").is_between(OPEN_MINUTE, LAST_CASH_OPEN) & (pl.col("volume") > 0)).alias("is_cash"),
    ).with_columns(indicators.atr(bars, ATR_PERIOD).alias("atr")).with_row_index("row")
    cash = frame.filter(pl.col("is_cash")).select(
        "row", pl.col("volume").shift(1).rolling_mean(VOLUME_BARS).alias("volume_mean"))
    return frame.join(cash, on="row", how="left", maintain_order="left").drop("row")


def last_confirmed_pivots(high: np.ndarray, low: np.ndarray, k: int = PIVOT_BARS) -> dict[str, np.ndarray]:
    """On a sequence of bars, at each position i: the price and position of the last swing high and swing low known at
    the close of i. A swing high at p is a high strictly above the highs of the k bars on each side; it is known only at
    the close of p + k, once its right side has closed (never a centered window). Swing lows mirror it. NaN and -1
    before the first one."""
    n = len(high)
    out = {"swing_high": np.full(n, np.nan), "swing_high_pos": np.full(n, -1, dtype=np.int64),
           "swing_low": np.full(n, np.nan), "swing_low_pos": np.full(n, -1, dtype=np.int64)}
    sh, shp, sl, slp = np.nan, -1, np.nan, -1
    for i in range(n):
        p = i - k
        if p >= k:
            if high[p] > high[p - k:p].max() and high[p] > high[p + 1:i + 1].max():
                sh, shp = high[p], p
            if low[p] < low[p - k:p].min() and low[p] < low[p + 1:i + 1].min():
                sl, slp = low[p], p
        out["swing_high"][i], out["swing_high_pos"][i] = sh, shp
        out["swing_low"][i], out["swing_low_pos"][i] = sl, slp
    return out


def confirmed_swings(values: np.ndarray, sign: int, k: int = PIVOT_BARS) -> list[tuple[int, int]]:
    """(confirmation position, pivot position) of every swing of a sequence, in order of confirmation: swing highs for
    sign +1 (values are highs), swing lows for sign -1 (values are lows). Same definition as last_confirmed_pivots."""
    x = sign * values
    return [(p + k, p) for p in range(k, len(x) - k)
            if x[p] > x[p - k:p].max() and x[p] > x[p + 1:p + 1 + k].max()]


def last_swing_before(swings: list[tuple[int, int]], now: int, before: int) -> int:
    """Position of the last swing confirmed at or before `now` whose pivot sits before position `before`; -1 if none."""
    best = -1
    for confirm, pivot in swings:
        if confirm > now:
            break
        if pivot < before:
            best = pivot
    return best


def one_entry_a_day(side: np.ndarray, days: np.ndarray) -> np.ndarray:
    """Keep only the first non-zero trigger of each New York day."""
    side = side.copy()
    traded = set()
    for t in np.flatnonzero(side):
        if days[t] in traded:
            side[t] = 0
        else:
            traded.add(days[t])
    return side


def hold_until_barriers(trigger: np.ndarray, levels: np.ndarray, view: pl.DataFrame) -> pl.DataFrame:
    """`side` and `invalidation` for the engine: from each trigger bar, hold the side until the bar in which the stop
    (BUFFER_ATR ATR beyond the level), the REWARD_RISK target or the break-even stop is touched, or until the last bar
    that opens at or before LAST_HOLD_OPEN, and be flat after. R is measured from the next bar's open (the fill), which
    every held row t + 1 onward has already seen; the break-even stop is the cost-covering level once 1R is reached.
    An entry whose fill has gapped through the stop is skipped by the engine; the side is then held on the trigger bar
    only."""
    atr = view["atr"].fill_null(float("nan")).to_numpy()
    minute, days = view["open_minute"].to_numpy(), view["day"].to_numpy()
    opens, high, low = (view[c].to_numpy() for c in ("open", "high", "low"))
    n = view.height
    side = np.zeros(n, dtype=np.int64)
    invalidation = np.full(n, np.nan)
    for t in np.flatnonzero(trigger):
        direction = int(trigger[t])
        level = float(levels[t])
        side[t], invalidation[t] = direction, level
        if t + 1 >= n:
            continue
        entry = opens[t + 1]
        stop = level - direction * BUFFER_ATR * atr[t]
        risk = direction * (entry - stop)
        if not risk > 0:
            continue
        target = entry + direction * REWARD_RISK * risk
        break_even_trigger = entry + direction * BREAK_EVEN_TRIGGER_R * risk
        break_even_stop = entry * (1 + direction * COST_COVER)
        j = t + 1
        while j < n and days[j] == days[t] and minute[j] <= LAST_HOLD_OPEN:
            if direction > 0:
                touched = low[j] <= stop or high[j] >= target
                reached = high[j] >= break_even_trigger
            else:
                touched = high[j] >= stop or low[j] <= target
                reached = low[j] <= break_even_trigger
            if touched:
                break
            side[j], invalidation[j] = direction, level
            if reached:
                stop = break_even_stop
            j += 1
    return pl.DataFrame({"side": side, "invalidation": invalidation})


def cash_ratio(view: pl.DataFrame, values: np.ndarray, name: str) -> pl.DataFrame:
    """A feature column that is null outside cash bars and where the value is not finite."""
    values = np.where(view["is_cash"].to_numpy(), values, np.nan)
    return pl.DataFrame({name: values}).fill_nan(None)


def volume_ratio(bars: pl.DataFrame) -> pl.DataFrame:
    view = base_view(bars)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = view["volume"].to_numpy() / view["volume_mean"].fill_null(float("nan")).to_numpy()
    return cash_ratio(view, ratio, f"{BAR_MINUTES}m_volume_ratio_{VOLUME_BARS}")


# ---- Strategy-specific view ----

def session_view(bars: pl.DataFrame) -> pl.DataFrame:
    return base_view(bars)


def breaks_of_structure(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """+1 on the first close above the last confirmed swing high (each swing is broken once), -1 on the first close
    below the last confirmed swing low, 0 otherwise. On a sequence of cash bars."""
    n = len(close)
    highs, lows = confirmed_swings(high, 1), confirmed_swings(low, -1)
    by_confirm_high = {c: p for c, p in highs}
    by_confirm_low = {c: p for c, p in lows}
    bos = np.zeros(n, dtype=np.int64)
    sh = sl = np.nan
    sh_open = sl_open = False
    for i in range(n):
        if i in by_confirm_high:
            sh, sh_open = high[by_confirm_high[i]], True
        if i in by_confirm_low:
            sl, sl_open = low[by_confirm_low[i]], True
        if sh_open and close[i] > sh:
            bos[i], sh_open = 1, False
        elif sl_open and close[i] < sl:
            bos[i], sl_open = -1, False
    return bos


def setups(view: pl.DataFrame) -> dict[str, np.ndarray]:
    """Per row: the active BOS FVG (direction, zone edges, invalidation) and the raw trigger before the
    one-entry-a-day rule.

    A bullish BOS FVG forms at the close of cash bar i (bars i-2, i-1, i of one session, low[i] > high[i-2], BOS up on
    bar i-1 or i, tick volume of bar i-1 above its 20-bar mean). It stays active for RETRACE_BARS cash bars of the same
    session, until a newer BOS FVG replaces it, a close below its bottom (high[i-2]) cancels it, or it triggers once.
    Long trigger at the close of a later cash bar that opens FIRST_ENTRY_OPEN to LAST_ENTRY_OPEN, trades down into the
    gap (low <= top = low[i]) and closes at or above its bottom. Invalidation: low[i-2], the bar that launched the
    displacement. Bearish mirrors it."""
    n = view.height
    out = {name: np.full(n, np.nan) for name in ("direction", "top", "bottom", "level", "gap_atr")}
    out["trigger"] = np.zeros(n, dtype=np.int64)
    cash = view.with_row_index("row").filter(pl.col("is_cash"))
    rows = cash["row"].to_numpy()
    high, low, close = (cash[c].to_numpy() for c in ("high", "low", "close"))
    volume, mean = cash["volume"].to_numpy(), cash["volume_mean"].fill_null(float("nan")).to_numpy()
    atr, minute, days = cash["atr"].fill_null(float("nan")).to_numpy(), cash["open_minute"].to_numpy(), cash["day"].to_numpy()
    bos = breaks_of_structure(high, low, close)
    active = None
    for i in range(len(rows)):
        if active is not None:
            direction, top, bottom, level, born = active
            if days[i] != days[born] or i - born > RETRACE_BARS:
                active = None
            elif direction * (close[i] - bottom) < 0:
                active = None
            elif (direction * (top - (low[i] if direction > 0 else high[i])) >= 0
                  and FIRST_ENTRY_OPEN <= minute[i] <= LAST_ENTRY_OPEN):
                out["trigger"][rows[i]], out["level"][rows[i]] = direction, level
                active = None
        if i >= 2 and days[i - 2] == days[i] and volume[i - 1] > mean[i - 1]:
            if low[i] > high[i - 2] and (bos[i - 1] > 0 or bos[i] > 0):
                active = (1, low[i], high[i - 2], low[i - 2], i)
            elif high[i] < low[i - 2] and (bos[i - 1] < 0 or bos[i] < 0):
                active = (-1, high[i], low[i - 2], high[i - 2], i)
        if active is not None:
            direction, top, bottom, level, _ = active
            r = rows[i]
            out["direction"][r], out["top"][r], out["bottom"][r] = direction, top, bottom
            out["gap_atr"][r] = direction * abs(top - bottom) / atr[i]
    return out


# ---- Feature families ----

def fvg_retrace(bars: pl.DataFrame) -> pl.DataFrame:
    """While a BOS FVG is active: how far the close has retraced from the gap's far edge toward its bottom, in 15m ATR,
    signed by the gap's direction (positive above a bullish gap); and the gap size in ATR signed by direction."""
    view = session_view(bars)
    s = setups(view)
    close, atr = view["close"].to_numpy(), view["atr"].fill_null(float("nan")).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        distance = s["direction"] * (close - s["top"]) / atr
    return pl.concat([cash_ratio(view, distance, "15m_fvg_distance_atr"),
                      cash_ratio(view, s["gap_atr"], "15m_fvg_gap_atr")], how="horizontal")
