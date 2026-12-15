# ICT-style research and paper bot

A configurable, explicitly defined interpretation—not a canonical definition of ICT 2022 and not a profitability claim.

## Defaults and setup
Python 3.11+, XAUUSD placeholder, CSV OHLCV, UTC, 1-minute base candles. Default operation is historical backtest; paper mode is offline replay. No live orders are supported. MT5 adapter is data-only and refuses order submission. Never put credentials in source, config, reports, or logs.

```bash
cd ict_bot
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ict-bot backtest --config config/backtest.yaml --data data/raw/XAUUSD_1m.csv
ict-bot paper --config config/paper_mt5.yaml --data data/raw/XAUUSD_1m.csv
ict-bot report --input reports/latest_trades.csv
```

CSV columns: `timestamp,open,high,low,close,volume`; timestamps are bar-open times and must be timezone-aware or interpreted using configured timezone.

## Rulebook (configurable interpretation)
- HTF bias: 4h AND 1h must agree. Each is bullish when its latest two confirmed pivot highs and lows both rise; bearish when both fall; otherwise neutral.
- Swing: unique local high/low with `swing_left` bars before and `swing_right` bars after. Only available after right-side bars close.
- MSS (15m): bullish close above latest confirmed swing high after a lower confirmed low; bearish inverse.
- Sweep (15m or 5m): bullish wick pierces latest confirmed swing low by `min_sweep_ticks*tick_size` and closes back above; bearish inverse.
- FVG (5m): bullish current low minus high two bars earlier meets minimum gap; bearish low two bars earlier minus current high meets minimum.
- Dealing range: latest confirmed 1h swing low-to-high. Long must be at/below discount fraction; short at/above premium fraction.
- Session: UTC windows, start-inclusive/end-exclusive, overnight supported. Defaults are illustrative and not DST-adjusted.
- 1m trigger: closed candle closes above previous 1m high for long, below previous low for short. Fill is next 1m open.
- Signal requires HTF agreement, dealing range, 1m trigger, and each optional MSS/sweep/FVG/session filter enabled in config. Audit CSV records pass/fail values.

## Data integrity and simulation
Bars are left-labeled/left-closed OHLC resamples. A resampled bar is valid only when all expected base bars exist. No OHLC forward-fill or synthetic missing bars. At decision time t, only bars with close time <= t are visible. Pivots are delayed until confirmation. Entry is next bar open. Stops/targets touched in one bar resolve stop-first. Spread, slippage, per-side fees and random order rejection are modeled. Position sizing uses fixed equity fraction; no martingale/recovery sizing.

Risk controls: per-trade risk, daily realized-loss limit, max positions, max trades/day, max drawdown kill switch, manual kill switch, stop distance and R-multiple target. Current simulator supports one open position at a time.

Reports include trade count, wins/losses, win rate, net profit, expectancy, profit factor and max drawdown; sample-size warning under configured threshold. A simple alternating-direction point baseline is included as a sanity check, not a directly comparable investment strategy.

## Limitations
This is a research scaffold, not investment advice. Candle OHLC cannot reconstruct intrabar path; stop-first is conservative but still an assumption. Contract sizing, tick size, session hours, fees and slippage must be calibrated to the broker/instrument. DST is not automatic. Missing data blocks affected higher-timeframe bars. Results depend on this particular operational definition and data quality. Backtests do not predict future results. No live execution is implemented.
