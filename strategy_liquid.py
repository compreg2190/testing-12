"""
Strategy framework using liquid_trade MCP.
Works directly in this Claude Code session — no local install needed.
Call these functions by asking Claude to run them via the MCP tools.

Usage: tell Claude "run strategy scan on [tickers]" or "paper trade BUY AAPL"
"""

# ── Strategy definitions ────────────────────────────────────────────────────
# Each strategy is a dict describing signal logic Claude will apply
# using liquid_trade MCP tools: analyze_market, suggest_trade, execute_order

STRATEGIES = {
    "momentum": {
        "description": "Buy strength: trending up + positive positioning pulse",
        "entry": "price > 20d high AND positioning_pulse > 0",
        "exit": "price < 10d low OR positioning_pulse < -0.3",
        "sizing": "equal_weight",
    },
    "mean_reversion": {
        "description": "Buy dips: oversold RSI on quality names",
        "entry": "RSI < 35 AND 52w_high_pct < -15%",
        "exit": "RSI > 60 OR +8% from entry",
        "sizing": "equal_weight",
    },
    "breakout": {
        "description": "Buy confirmed breakouts above resistance",
        "entry": "price breaks 52w high on volume > 1.5x avg",
        "exit": "close below breakout level OR +20% target",
        "sizing": "equal_weight",
    },
}

WATCHLIST = [
    "AAPL", "MSFT", "NVDA", "TSLA", "AMZN",
    "META", "GOOGL", "SPY", "QQQ", "BTC-USD",
]

# ── Paper trading helpers ────────────────────────────────────────────────────
# These are called by Claude via liquid_trade MCP tools

def scan_instructions(strategy_name: str = "momentum") -> str:
    """Returns prompt instructions for Claude to run a strategy scan."""
    strat = STRATEGIES.get(strategy_name, STRATEGIES["momentum"])
    tickers = ", ".join(WATCHLIST)
    return f"""
Run a strategy scan using liquid_trade MCP:

Strategy: {strategy_name}
Logic: {strat['description']}
Entry condition: {strat['entry']}
Exit condition: {strat['exit']}

Steps:
1. Call mcp__liquid_trade__analyze_market for each ticker: {tickers}
2. Call mcp__liquid_trade__get_positioning_pulse for the market
3. Filter tickers matching entry condition
4. Call mcp__liquid_trade__suggest_trade on the top 3 matches
5. Report: ticker, current price, signal strength, suggested entry/stop/target
"""


def paper_trade_instructions(action: str, ticker: str, size_usd: float = 1000) -> str:
    """Returns prompt instructions for Claude to execute a paper trade."""
    return f"""
Execute a paper trade using liquid_trade MCP:

1. Call mcp__liquid_trade__paper_trading_status — confirm paper mode is ON
   If not, call mcp__liquid_trade__enable_paper_trading first
2. Call mcp__liquid_trade__analyze_market for {ticker} — confirm signal
3. Call mcp__liquid_trade__execute_order:
   - ticker: {ticker}
   - side: {action.upper()}
   - size_usd: {size_usd}
4. Report: fill price, position size, stop suggestion
"""


def portfolio_check_instructions() -> str:
    return """
Check paper portfolio using liquid_trade MCP:
1. mcp__liquid_trade__get_portfolio — current positions + PnL
2. mcp__liquid_trade__view_open_orders — any pending orders
3. mcp__liquid_trade__show_portfolio_chart — visual overview
Report: total value, top gainers/losers, open risk
"""


if __name__ == "__main__":
    print("=== STRATEGY SCAN INSTRUCTIONS ===")
    print(scan_instructions("momentum"))
    print("\n=== PAPER TRADE INSTRUCTIONS ===")
    print(paper_trade_instructions("BUY", "AAPL", 1000))
    print("\n=== PORTFOLIO CHECK INSTRUCTIONS ===")
    print(portfolio_check_instructions())
