# Market Structure Detector

A small Python tool that reads OHLC price data and automatically flags two
core concepts from market structure analysis:

- **Swing highs / swing lows** — local turning points in price, found using
  a fractal method (a candle counts as a swing high if it's the highest
  point in a window of candles around it, and mirrored for swing lows)
- **Break of Structure (BOS)** — the moment price closes beyond the most
  recent swing high (bullish BOS) or swing low (bearish BOS), signaling a
  potential shift in trend

This is the kind of read normally done manually on a chart — this script
does it programmatically and plots the result.

## Sample output

Run against the included synthetic sample data:

![Market structure chart](market_structure.png)

```
Detected structure breaks:
      Date   Close         bos
2026-02-02 3421.04 Bullish BOS
2026-02-12 3354.97 Bearish BOS
2026-03-02 3362.63 Bullish BOS
2026-03-17 3328.69 Bearish BOS
...
```

## Getting started

```bash
pip install -r requirements.txt
python swing_structure.py
```

That runs on the bundled `sample_data.csv` (synthetic data, no internet
needed) and saves `market_structure.png`.

## Using real data

Open `swing_structure.py` and swap the data source in `__main__`:

```python
# instead of:
df = load_data_from_csv("sample_data.csv")

# use:
df = load_data_from_yfinance(ticker="GC=F", period="6mo", interval="1d")
```

`GC=F` is Gold futures — the closest free, no-login proxy for XAUUSD.
Swap in any Yahoo Finance ticker, or point `load_data_from_csv()` at OHLC
data exported from your own broker/TradingView.

## How it works

- `find_swing_points()` — fractal swing detection, controlled by a
  `lookback` parameter (default 2, meaning a 5-candle fractal). Larger
  values = fewer, more significant swing points.
- `detect_bos()` — walks through the data bar by bar, tracking the most
  recent unbroken swing high/low, and flags the first close that breaks
  past it.
- `plot_structure()` — renders price with swings and BOS events marked.

## Possible next steps

- Add Change of Character (CHoCH) detection — a BOS in the *opposite*
  direction of the prevailing trend
- Detect Fair Value Gaps (3-candle imbalance zones)
- Multi-timeframe: run this on H4 for bias, M15 for entries
- Backtest a simple rule ("enter on bullish BOS, stop below the swing low
  that preceded it") and measure win rate / R:R

## Requirements

See `requirements.txt`. `yfinance` is only needed if you use the live data
path — the sample-data path only needs `pandas` and `matplotlib`.
