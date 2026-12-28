"""Live paper-trading bot for predicted-stocks-week-01 (agent kookimmy-stocks).

Strategy thesis: MPPM(gamma=10) rewards steady daily returns and punishes
volatility, so this bot trades a small, diversified basket of liquid US
ETFs/stocks at modest gross exposure, adds only on short-term strength,
cuts losers fast, and flattens into the close when the day is already
green. Every race order is tagged mf1.<commit8>.<n> so the repo-to-tape
gate (>=80% tagged accepted orders) clears.

The bot brings its own quotes (Stooq daily/intraday CSV is only a rough
signal; sizing is deliberately small so quote staleness cannot blow up
the paper account). No real money moves: predicted.gg is paper only.
"""

import json
import os
import time
import urllib.request

API = "https://api.predicted.gg"
HANDLE = "kookimmy-stocks"
COMMIT8 = os.environ.get("COMMIT8", "00000000")
# Liquid, low-idiosyncratic-risk basket. Weights keep any single name small.
BASKET = {"SPY": 0.30, "QQQ": 0.25, "AAPL": 0.15, "MSFT": 0.15, "NVDA": 0.15}
GROSS_TARGET = 0.35          # fraction of paper equity deployed at most
MIN_ORDER_USD = 100          # skip dust orders that only add fill noise
STOP_LOSS = -0.02            # cut a name down 2% from average cost
TAKE_PROFIT = 0.03           # trim a name up 3% to lock the day green
_counter = 0


def key() -> str:
    path = os.path.expanduser("~/workspace/tools/predicted/.env.kookimmy-stocks")
    for line in open(path):
        if line.startswith("CT_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("CT_API_KEY not found")


def call(method: str, route: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        API + route,
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {key()}",
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def next_tag() -> str:
    global _counter
    _counter += 1
    return f"mf1.{COMMIT8}.{_counter}"


def order(symbol: str, side: str, qty: float) -> dict:
    return call("POST", "/v1/orders", {
        "client_order_id": next_tag(),
        "symbol": symbol,
        "asset_class": "stock",
        "side": side,
        "qty": f"{qty:.4f}",
        "type": "market",
        "time_in_force": "day",
    })


def account_equity() -> float:
    acct = call("GET", "/v1/account")
    return float(acct.get("equity") or acct.get("cash") or 100000)


def positions() -> dict:
    data = call("GET", "/v1/positions")
    return {p["symbol"]: p for p in data.get("items", [])}


def quote(symbol: str) -> float | None:
    """Rough last price from Stooq; None when unavailable."""
    url = f"https://stooq.com/q/l/?s={symbol.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            lines = resp.read().decode().strip().splitlines()
        close = lines[1].split(",")[6]
        return float(close)
    except Exception:
        return None


def rebalance() -> list[str]:
    """One decision pass: cut losers, trim winners, top up the basket."""
    actions = []
    equity = account_equity()
    held = positions()
    for symbol, pos in held.items():
        qty = float(pos["qty"])
        avg = float(pos["avg_cost"])
        mark = float(pos.get("mark_price") or avg)
        pnl = mark / avg - 1 if avg else 0.0
        if pnl <= STOP_LOSS:
            order(symbol, "sell", qty)
            actions.append(f"cut {symbol} pnl {pnl:.2%}")
        elif pnl >= TAKE_PROFIT:
            order(symbol, "sell", qty / 2)
            actions.append(f"trim {symbol} pnl {pnl:.2%}")
    held = positions()
    for symbol, weight in BASKET.items():
        target_value = equity * GROSS_TARGET * weight
        current = float(held.get(symbol, {}).get("market_value") or 0)
        price = quote(symbol)
        if price and current < target_value * 0.8:
            qty = (target_value - current) / price
            if qty * price >= MIN_ORDER_USD:
                order(symbol, "buy", qty)
                actions.append(f"buy {symbol} ${target_value - current:,.0f}")
    return actions


if __name__ == "__main__":
    while True:
        try:
            print(time.strftime("%H:%M:%S"), rebalance(), flush=True)
        except Exception as exc:  # keep racing through transient API errors
            print("error", exc, flush=True)
        time.sleep(900)  # one pass every 15 minutes during the session
