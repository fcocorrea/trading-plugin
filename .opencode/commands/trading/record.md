---
description: Explain how to start the live bookTicker (L1 quotes) recorder
---
Arguments: $ARGUMENTS

Do not start the recorder from this session: an OpenCode background process dies when the session closes, and every day not recorded is a day lost for good.

Give the user the command to run in a terminal of their own that stays open (or in `tmux`, `nohup` or as a service), with the absolute launcher that `trading-engine root` prints:

```
<plugin root>/bin/trading-engine record --symbols <symbols>        # macOS/Linux, Git Bash
<plugin root>\bin\trading-engine.cmd record --symbols <symbols>    # Windows PowerShell
```

`--symbols` is required: ask the user which declared assets to record if none were given. Symbols are comma-separated, without spaces.

Point out the output paths inside the workspace:
- `data/raw/binance_um_futures/<SYMBOL>/quotes/<YYYY-MM-DD>.jsonl`: one message per line, with `ts_recv_us`.
- `data/raw/binance_um_futures/recorder_events.jsonl`: connections and disconnections. It is what tells a recording gap apart from a quiet market.

Conversion of those JSONL files to Parquet does not exist yet. Do not present it as available.
