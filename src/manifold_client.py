"""Minimal Manifold Markets client (public REST + optional order placement).

This client focuses on read-only market data that's publicly available and includes
an optional, best-effort order placement method that requires a session cookie.
Use `MANIFOLD_SESSION` environment variable to enable real trading.
"""
from typing import Optional, List, Dict
import requests

BASE = "https://manifold.markets"


class ManifoldClient:
    def __init__(self, session_cookie: Optional[str] = None, timeout: int = 10):
        self.session_cookie = session_cookie
        self.timeout = timeout
        self._s = requests.Session()

    def _headers(self):
        if not self.session_cookie:
            return {"User-Agent": "manifold-contest-bot/0.1"}
        # best-effort: accept a cookie string like 'session=...; other=...'
        return {"User-Agent": "manifold-contest-bot/0.1", "Cookie": self.session_cookie}

    def get_markets_by_creator(self, creator: str, limit: int = 50) -> List[Dict]:
        """Return a list of markets created by `creator`.

        Uses the public /api/v0/markets endpoint with `creator` query.
        """
        params = {"creator": creator, "limit": limit}
        url = f"{BASE}/api/v0/markets"
        r = self._s.get(url, params=params, headers=self._headers(), timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def get_market(self, market_id: str) -> Dict:
        url = f"{BASE}/api/v0/markets/{market_id}"
        r = self._s.get(url, headers=self._headers(), timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def place_order(self, market_id: str, outcome: int, price: float, size: float) -> Dict:
        """Best-effort order placement.

        NOTE: Manifold's private API surface may change. This method will only attempt
        to place an order when `session_cookie` was provided. It is intentionally
        conservative and raises RuntimeError otherwise.
        """
        if not self.session_cookie:
            raise RuntimeError("Real trading disabled: no MANIFOLD_SESSION provided")

        url = f"{BASE}/api/v0/orders"
        payload = {
            "marketId": market_id,
            "outcome": outcome,
            "price": price,
            "size": size,
        }
        r = self._s.post(url, json=payload, headers=self._headers(), timeout=self.timeout)
        # If the API doesn't accept this shape, bubble up the error so operator can inspect.
        r.raise_for_status()
        return r.json()
