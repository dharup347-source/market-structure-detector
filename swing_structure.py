"""
swing_structure.py

Detects swing highs/lows and Break of Structure (BOS) events on OHLC price
data — the same core building blocks used in SMC/ICT-style market structure
analysis, just automated.

Two ways to get data in:
  1. load_data_from_csv()      -> read any OHLC CSV you already have
  2. load_data_from_yfinance() -> pull live data (needs internet access)
"""

import pandas as pd
import matplotlib.pyplot as plt


def load_data_from_csv(filepath):
    """Load OHLC data from a CSV file. Expects columns: Date, Open, High, Low, Close."""
    df = pd.read_csv(filepath, parse_dates=["Date"])
    df = df.sort_values("Date").reset_index(drop=True)
    return df


def load_data_from_yfinance(ticker="GC=F", period="6mo", interval="1d"):
    """
    Fetch OHLC data live using yfinance (pip install yfinance first).
    GC=F = Gold futures, the closest free/no-login proxy for XAUUSD.
    Needs internet access, so run this part on your own machine.
    """
    import yfinance as yf
    df = yf.download(ticker, period=period, interval=interval)
    df = df.reset_index()
    df = df.rename(columns={df.columns[0]: "Date"})
    return df


def find_swing_points(df, lookback=2):
    """
    Fractal-based swing detection: a candle is a swing high if its High is
    the highest in a window of `lookback` candles on each side of it (same
    idea for swing lows using the Low). lookback=2 -> a 5-candle fractal.
    """
    highs = df["High"].values
    lows = df["Low"].values
    n = len(df)

    swing_high = [False] * n
    swing_low = [False] * n

    for i in range(lookback, n - lookback):
        window_high = highs[i - lookback: i + lookback + 1]
        if highs[i] == max(window_high):
            swing_high[i] = True

        window_low = lows[i - lookback: i + lookback + 1]
        if lows[i] == min(window_low):
            swing_low[i] = True

    df = df.copy()
    df["swing_high"] = swing_high
    df["swing_low"] = swing_low
    return df


def detect_bos(df):
    """
    Break of Structure:
      - Bullish BOS: close breaks above the most recent confirmed swing high
      - Bearish BOS: close breaks below the most recent confirmed swing low
    Each level only triggers a BOS once (the first close that breaks it).
    """
    df = df.copy()
    bos_type = [None] * len(df)

    last_swing_high, high_broken = None, True
    last_swing_low, low_broken = None, True

    for i in range(len(df)):
        if df["swing_high"].iloc[i]:
            last_swing_high, high_broken = df["High"].iloc[i], False
        if df["swing_low"].iloc[i]:
            last_swing_low, low_broken = df["Low"].iloc[i], False

        close = df["Close"].iloc[i]

        if last_swing_high is not None and not high_broken and close > last_swing_high:
            bos_type[i] = "Bullish BOS"
            high_broken = True

        if last_swing_low is not None and not low_broken and close < last_swing_low:
            bos_type[i] = "Bearish BOS"
            low_broken = True

    df["bos"] = bos_type
    return df


def plot_structure(df, title="Market Structure", outfile="market_structure.png"):
    """Plot price with swing points and BOS events marked, save to PNG."""
    fig, ax = plt.subplots(figsize=(14, 7))
    ax.plot(df["Date"], df["Close"], color="black", linewidth=1, label="Close")

    sh = df[df["swing_high"]]
    sl = df[df["swing_low"]]
    ax.scatter(sh["Date"], sh["High"], marker="v", color="red", zorder=5, label="Swing High")
    ax.scatter(sl["Date"], sl["Low"], marker="^", color="green", zorder=5, label="Swing Low")

    bull = df[df["bos"] == "Bullish BOS"]
    bear = df[df["bos"] == "Bearish BOS"]
    ax.scatter(bull["Date"], bull["Close"], marker="*", color="blue", s=180, zorder=6, label="Bullish BOS")
    ax.scatter(bear["Date"], bear["Close"], marker="*", color="orange", s=180, zorder=6, label="Bearish BOS")

    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)
    print(f"Chart saved to {outfile}")


if __name__ == "__main__":
    # --- Live data (uncomment once yfinance is installed + you have internet) ---
    # df = load_data_from_yfinance(ticker="GC=F", period="6mo", interval="1d")

    # --- Sample data (works right now, no internet needed) ---
    df = load_data_from_csv("sample_data.csv")

    df = find_swing_points(df, lookback=2)
    df = detect_bos(df)

    events = df[df["bos"].notna()][["Date", "Close", "bos"]]
    print("Detected structure breaks:")
    print(events.to_string(index=False))

    plot_structure(df, title="Sample Market Structure (synthetic data)")
