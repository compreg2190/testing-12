"""
Local strategy framework using yfinance.
Run this on your own machine: pip install yfinance pandas numpy
"""

import yfinance as yf
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Signal:
    ticker: str
    action: str  # BUY / SELL / HOLD
    confidence: float  # 0-1
    reason: str
    price: float


@dataclass
class StrategyConfig:
    tickers: list[str]
    lookback_days: int = 90
    rsi_period: int = 14
    rsi_oversold: float = 30
    rsi_overbought: float = 70
    sma_fast: int = 20
    sma_slow: int = 50


def fetch(ticker: str, days: int) -> pd.DataFrame:
    return yf.download(ticker, period=f"{days}d", auto_adjust=True, progress=False)


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = -delta.clip(upper=0).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def analyze(ticker: str, cfg: StrategyConfig) -> Signal:
    df = fetch(ticker, cfg.lookback_days)
    if df.empty or len(df) < cfg.sma_slow:
        return Signal(ticker, "HOLD", 0.0, "insufficient data", 0.0)

    close = df["Close"].squeeze()
    price = float(close.iloc[-1])

    rsi_val = float(rsi(close, cfg.rsi_period).iloc[-1])
    sma_fast = float(close.rolling(cfg.sma_fast).mean().iloc[-1])
    sma_slow = float(close.rolling(cfg.sma_slow).mean().iloc[-1])

    bullish = (rsi_val < cfg.rsi_oversold) and (sma_fast > sma_slow)
    bearish = (rsi_val > cfg.rsi_overbought) and (sma_fast < sma_slow)

    if bullish:
        confidence = round((cfg.rsi_oversold - rsi_val) / cfg.rsi_oversold, 2)
        return Signal(ticker, "BUY", confidence,
                      f"RSI={rsi_val:.1f} oversold + golden cross", price)
    elif bearish:
        confidence = round((rsi_val - cfg.rsi_overbought) / (100 - cfg.rsi_overbought), 2)
        return Signal(ticker, "SELL", confidence,
                      f"RSI={rsi_val:.1f} overbought + death cross", price)
    else:
        return Signal(ticker, "HOLD", 0.5,
                      f"RSI={rsi_val:.1f}, SMA{cfg.sma_fast}={sma_fast:.2f} vs SMA{cfg.sma_slow}={sma_slow:.2f}", price)


def run(tickers: list[str], **kwargs) -> list[Signal]:
    cfg = StrategyConfig(tickers=tickers, **kwargs)
    signals = [analyze(t, cfg) for t in tickers]
    signals.sort(key=lambda s: s.confidence, reverse=True)
    return signals


def backtest(ticker: str, cfg: Optional[StrategyConfig] = None) -> dict:
    """Simple RSI+SMA backtest — long-only, no leverage."""
    cfg = cfg or StrategyConfig(tickers=[ticker])
    df = fetch(ticker, 365 * 3)
    if df.empty:
        return {}

    close = df["Close"].squeeze()
    df["rsi"] = rsi(close, cfg.rsi_period)
    df["sma_fast"] = close.rolling(cfg.sma_fast).mean()
    df["sma_slow"] = close.rolling(cfg.sma_slow).mean()
    df = df.dropna()

    position = 0
    cash = 10_000.0
    shares = 0.0
    trades = []

    for i, row in df.iterrows():
        p = float(row["Close"].squeeze() if hasattr(row["Close"], "squeeze") else row["Close"])
        buy_signal = row["rsi"] < cfg.rsi_oversold and row["sma_fast"] > row["sma_slow"]
        sell_signal = row["rsi"] > cfg.rsi_overbought and row["sma_fast"] < row["sma_slow"]

        if buy_signal and position == 0:
            shares = cash / p
            cash = 0.0
            position = 1
            trades.append(("BUY", i, p))
        elif sell_signal and position == 1:
            cash = shares * p
            shares = 0.0
            position = 0
            trades.append(("SELL", i, p))

    final_value = cash + shares * float(df["Close"].iloc[-1].squeeze() if hasattr(df["Close"].iloc[-1], "squeeze") else df["Close"].iloc[-1])
    total_return = (final_value - 10_000) / 10_000

    bh_return = (float(df["Close"].iloc[-1].squeeze() if hasattr(df["Close"].iloc[-1], "squeeze") else df["Close"].iloc[-1]) /
                 float(df["Close"].iloc[0].squeeze() if hasattr(df["Close"].iloc[0], "squeeze") else df["Close"].iloc[0])) - 1

    return {
        "ticker": ticker,
        "trades": len(trades),
        "strategy_return": f"{total_return:.1%}",
        "buy_hold_return": f"{bh_return:.1%}",
        "final_value": f"${final_value:,.0f}",
    }


if __name__ == "__main__":
    watchlist = ["AAPL", "MSFT", "NVDA", "TSLA", "SPY", "QQQ"]

    print("=== SIGNALS ===")
    signals = run(watchlist)
    for s in signals:
        print(f"{s.ticker:6} {s.action:4}  conf={s.confidence:.2f}  ${s.price:.2f}  {s.reason}")

    print("\n=== BACKTEST (3yr) ===")
    for ticker in watchlist[:3]:
        result = backtest(ticker)
        print(f"{result['ticker']:6}  strategy={result['strategy_return']}  B&H={result['buy_hold_return']}  trades={result['trades']}")
