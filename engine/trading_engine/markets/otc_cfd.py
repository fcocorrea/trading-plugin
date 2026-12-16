"""OTC contracts for difference (metals and FX/CFD symbols) on a retail broker feed.

Session: 24x5, from Sunday 22:00 UTC to Friday 21:00 UTC with a daily break 21:00-22:00 UTC, as
the Dukascopy XAUUSD feed and the MT5 cent-account symbols trade. Shorting allowed. Costs are
declared per experiment in bps (spread/slippage). Swap/financing is not modeled in v1: a run that
depends on it fails instead of ignoring it, as with crypto perpetual funding."""
from __future__ import annotations

from datetime import datetime, timezone

from ..core.errors import UnimplementedError

_MINUTES_PER_DAY = 24 * 60


def _minutes(hhmm: str) -> int:
    hour, minute = str(hhmm).split(":")
    return int(hour) * 60 + int(minute)


class OtcCfdRules:
    def __init__(self, market_cfg: dict, costs: dict):
        self.cfg = market_cfg
        self.fee_maker_bps = float(costs["fee_maker_bps"])
        self.fee_taker_bps = float(costs["fee_taker_bps"])
        weekly_open = market_cfg.get("weekly_open") or {"weekday": 6, "time": "22:00"}
        weekly_close = market_cfg.get("weekly_close") or {"weekday": 4, "time": "21:00"}
        self.open_minute = int(weekly_open["weekday"]) * _MINUTES_PER_DAY + _minutes(weekly_open["time"])
        self.close_minute = int(weekly_close["weekday"]) * _MINUTES_PER_DAY + _minutes(weekly_close["time"])
        daily_break = market_cfg.get("daily_break")
        self.break_window = None
        if daily_break:
            self.break_window = (_minutes(daily_break[0]), _minutes(daily_break[1]))

    def is_tradable(self, ts_us: int) -> bool:
        dt = datetime.fromtimestamp(ts_us / 1_000_000, tz=timezone.utc)
        minute_of_week = dt.weekday() * _MINUTES_PER_DAY + dt.hour * 60 + dt.minute
        if self.close_minute > self.open_minute:
            in_week = self.open_minute <= minute_of_week < self.close_minute
        else:  # the weekly session wraps around the end of the week
            in_week = minute_of_week >= self.open_minute or minute_of_week < self.close_minute
        if not in_week:
            return False
        if self.break_window is not None:
            minute_of_day = dt.hour * 60 + dt.minute
            start, end = self.break_window
            if start <= minute_of_day < end:
                return False
        return True

    def can_short(self, symbol: str, ts_us: int) -> bool:
        return bool(self.cfg.get("short_allowed", True))

    def fee(self, notional: float, side: str, liquidity: str) -> float:
        if liquidity not in ("maker", "taker"):
            raise ValueError(f"unknown liquidity: {liquidity}")
        bps = self.fee_maker_bps if liquidity == "maker" else self.fee_taker_bps
        return abs(notional) * bps / 10_000.0

    def settlement_events(self, start_us: int, end_us: int) -> list[dict]:
        raise UnimplementedError(
            "OTC CFD swap/financing is not modeled in v1. A run that depends on it cannot execute."
        )
