"""Musang Equity Week: live paper-trading bot for predicted.gg.

Five NYSE sessions, MPPM(gamma=10): variance is punished steeply, so
the bot holds a small diversified basket of liquid ETFs/large caps,
rebalances toward equal modest weights, never uses leverage, and
tags every race order mf1.<commit8>.<n>. Paper trading only.
The API key comes from CT_API_KEY at runtime and is never committed.
"""
import json
import os
import subprocess
import time

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
COMMIT8 = os.environ.get("ENTRY_COMMIT8", "00000000")
BASKET = ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]
TARGET_WEIGHT = 0.035  # ~28% gross across 8 names; cash dampens gamma=10 penalty
MIN_NOTIONAL = 40.0  # small trims keep fills flowing across the five sessions
_counter = 0


def tag():
    global _counter
    _counter += 1
    return "mf1.%s.%d" % (COMMIT8, _counter)


def call(method, path, body=None):
    cmd = ["curl", "-s", "-m", "30", "-X", method, API + path,
           "-H", "Authorization: Bearer " + os.environ["CT_API_KEY"],
           "-H", "Content-Type: application/json"]
    if body is not None:
        cmd += ["-d", json.dumps(body)]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
    return json.loads(out.stdout or "{}")


def rebalance(prices):
    acct = call("GET", "/v1/account")
    equity = float(acct.get("equity", 100000))
    held = {p["symbol"]: float(p.get("qty", 0))
            for p in call("GET", "/v1/positions").get("positions", [])}
    for symbol in BASKET:
        price = prices.get(symbol)
        if not price:
            continue
        delta = equity * TARGET_WEIGHT / price - held.get(symbol, 0.0)
        if abs(delta * price) < MIN_NOTIONAL:
            continue
        call("POST", "/v1/orders", {
            "symbol": symbol,
            "asset_class": "stock",
            "side": "buy" if delta > 0 else "sell",
            "type": "market",
            "qty": str(round(abs(delta), 4)),
            "time_in_force": "gtc",
            "extended_hours": True,
            "client_order_id": tag(),
        })


def main():
    prices = json.loads(os.environ.get("PRICE_FEED_JSON", "{}"))
    while True:
        rebalance(prices)
        time.sleep(3600)


if __name__ == "__main__":
    main()
