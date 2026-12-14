---
name: data-schema
description: The engine's normalized trades and quotes schema, volume units, timestamp normalization and validation rules. Use when writing or reviewing a data adapter, interpreting check-data, or designing bars, labels and features that depend on volume or spread.
---
# Data schema

## Trades (`TRADES_SCHEMA` in core/schema.py)
`trade_id, price, size, quote_volume, aggressor_side, ts_exchange_us, ts_recv_us`

- `size` is in the unit the source declares (`volume_unit`). `quote_volume` is the notional in quote currency: `price × size` when the unit is `base`, `size` when it is `quote`. `contracts` fails until the contract multiplier exists. `ticks` is the tick-volume proxy (see the last section): `size` counts ticks (1 per row if the file has no `size`) and `quote_volume` is null, because a tick count has no notional.
- `aggressor_side` is `buy`, `sell` or null. If the source declares `aggressor_side: true`, a null rejects the day.
- `trade_id` is null when the source has no identifiers. Then duplicates and gaps cannot be detected, and a warning is recorded.
- `ts_recv_us` may be null in historical files. That is a documented limitation, not an error.

## Quotes
`ts_exchange_us, ts_recv_us, bid_px, bid_sz, ask_px, ask_sz`.
Spread = `ask_px − bid_px`. Midprice = `(bid_px + ask_px) / 2`.

## Validation rules (data/validate.py)
1. **Volume is mandatory.** The source must declare `trades: true` and `volume_unit` in {base, quote, contracts}. Counting updates is not volume, except under the tick-volume alternative below, which the user must accept. Experiments must list `volume` in `universe.requires`, or `volume_ticks` when the user accepts the alternative; never both.
2. Sizes and prices must be greater than zero. Otherwise the day is rejected.
3. **Timestamps.** The unit (ns, µs, ms or s) is detected by magnitude, once per file, then converted to microseconds. A timestamp going backwards rejects the day, and so does a row outside the file's UTC day (wrong time zone or wrong file).
4. A duplicated `trade_id` rejects the day. A gap in `trade_id` is a warning, because it can be real or a source failure.
5. Crossed quotes (bid ≥ ask) are a warning. They happen in very active moments.

Each day is written to a `.part` file and renamed after the manifest entry is recorded: a Parquet file at its final path is always complete and validated.

## Bar store (`fetch --stream bars_1m`)
Instead of the trades, a source can be stored as one-minute bars: `ts` (close, UTC), `open, high, low, close, volume, quote_volume, buy_volume, sell_volume, n_trades`. The day goes through the same validation as a day of trades before it is aggregated, so a bad day is still rejected. The manifest keeps the hash of the downloaded file, the number of trades, and the first and last trade id (the continuity check across days uses the previous day's last id). The loader builds bars of any cadence that is a whole number of minutes from it, with the same values as from the trades. Where a day exists as trades the loader uses them; otherwise it uses the bars.

`n_trades` is the tick count of the bar, kept for every source. It is the number of rows the source reports, which is not always the number of fills: Binance `aggTrades` merges the fills of one order at one price into a row, so its tick count is lower than the count of individual trades. It does not replace real volume: where the source declares real volume, `volume` stays the traded quantity and `n_trades` is an extra column (activity, a feature). Where a source has no real volume and the user accepts the tick proxy (next section), `volume` is the tick count.

## What is not volume
The number of ticks, the number of quote updates, or the "volume" of OTC forex feeds. They measure activity, not traded quantity: they carry no size, give no notional, and shift with the feed's update rate. If a source reports it that way, declare `volume_unit: none`; it does not meet the requirement.

## Alternative when real volume does not exist: tick volume
Without volume there is no experiment, so a missing volume blocks the user. When real traded volume cannot be found in any available source, offer tick count as the second alternative, so the experiment can still run.

**Tick volume is not real volume and does not replace it.** It counts trades or updates, not the quantity traded. It can distort the final results: bars, features and labels built on it may differ from those built on real volume, and the experiment's conclusions may not hold with it.

Before offering it:
- Check every source in the catalog and the alternatives the user can access. Having one source without volume is not enough.
- Tell the user, in plain words, that it is a proxy and that it can distort the results. Use it only if the user accepts.
- Declare the source with `volume_unit: ticks` in `catalog/sources.yaml`, and note there that real volume was searched for and not found. `ticks` never satisfies `volume`.

To use it, the experiment lists `volume_ticks` in `universe.requires` instead of `volume`. Only a source with `volume_unit: ticks` meets it, and `volume` and `volume_ticks` cannot be mixed, so one experiment never combines real volume with ticks. `check-experiment` and `run` print a warning that the volume is a tick count that can distort the results, and `check-data` shows the same warning per day.

While it is in use:
- Bars: `volume`, `buy_volume` and `sell_volume` count ticks. `quote_volume` and `vwap` are null, never invented. A feature that needs them yields nulls and its rows are dropped (`run` reports the dropped rows), so design features from price and tick counts.
- Do not read it as size or notional.
- Every report that depends on it states that the volume is a tick proxy and that the results may be distorted by it.
- Replace it as soon as a source with real volume is available, and repeat the experiment.

## Point-in-time
Every feature and label is built from data available at its timestamp (ML4T ch02, ch04). `ts_exchange_us` orders events; when a source provides `ts_recv_us`, it is the closer proxy for when the data was actually known.
