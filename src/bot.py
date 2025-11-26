"""Simple bot runner: fetches MikhailTal markets, simulates conservative trades, writes ledger."""
from __future__ import annotations
import os
import csv
import time
from datetime import datetime
from typing import List

from .manifold_client import ManifoldClient
from .strategy import decide


BOT_NAME = os.environ.get("BOT_NAME", "ContestBot_MMKB3")
START_BANKROLL = float(os.environ.get("START_BANKROLL", "1000"))
REAL_TRADING = os.environ.get("REAL_TRADING", "false").lower() in ("1", "true", "yes")
MANIFOLD_SESSION = os.environ.get("MANIFOLD_SESSION")


def write_ledger_row(path: str, row: List):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not exists:
            w.writerow(["timestamp", "bot", "market_id", "market_title", "side", "price", "size", "bankroll"])
        w.writerow(row)


def run_once(bankroll: float = START_BANKROLL, limit: int = 50):
    client = ManifoldClient(session_cookie=MANIFOLD_SESSION)
    markets = client.get_markets_by_creator("MikhailTal", limit=limit)
    ledger = os.path.join(os.getcwd(), "data", "ledger.csv")
    for m in markets:
        try:
            decision = decide(m)
        except Exception:
            decision = None
        if not decision:
            continue
        side, price, frac = decision
        size = bankroll * frac
        # write simulated trade
        ts = datetime.utcnow().isoformat()
        row = [ts, BOT_NAME, m.get("id"), m.get("name") or m.get("question") or m.get("title"), side, price, round(size, 4), round(bankroll, 4)]
        write_ledger_row(ledger, row)
        print(f"{ts} - {BOT_NAME} -> {m.get('id')} {side} at {price:.3f} size {size:.2f}")
        if REAL_TRADING:
            # translate side to outcome index 0/1 for binary markets: assume YES=0, NO=1
            outcome = 0 if side == "YES" else 1
            try:
                # place a limit order at current price
                client.place_order(m.get("id"), outcome=outcome, price=price, size=size)
                print("Placed real order (best-effort).")
            except Exception as e:
                print("Real order failed:", e)
        # tiny sleep to be polite
        time.sleep(0.2)


if __name__ == "__main__":
    print("Starting bot (simulation mode). Set REAL_TRADING=true to enable real orders if configured.")
    run_once()
