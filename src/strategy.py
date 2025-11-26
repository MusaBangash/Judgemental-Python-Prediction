"""Forecasting and sizing strategy.

This module exposes a simple, extensible strategy that (a) optionally calls an LLM
to produce a forecast, and (b) computes a small position size using a conservative
Kelly-like approach for simulated trading.
"""
from typing import Dict, Optional, Tuple
import os
import math

OPENAI_KEY = os.environ.get("OPENAI_API_KEY")


def llm_forecast_question(question: str) -> Optional[float]:
    """If an OpenAI key is set, ask a short prompt for a probability (0-1).

    This is intentionally small and robust: if anything fails, return None
    so the caller can use the fallback heuristic.
    """
    if not OPENAI_KEY:
        return None
    try:
        import openai

        openai.api_key = OPENAI_KEY
        prompt = f"Provide a single-number probability (0-100) that the following statement is true: {question}\nRespond with only a single number."
        resp = openai.Completion.create(model="text-davinci-003", prompt=prompt, max_tokens=10, temperature=0.0)
        text = resp.choices[0].text.strip()
        # try to parse number
        num = float(text.split()[0].replace('%', ''))
        return max(0.0, min(1.0, num / 100.0))
    except Exception:
        return None


def heuristic_forecast(market: Dict) -> Optional[float]:
    """Simple fallback forecast using the market probability if present."""
    p = market.get("probability")
    if p is None:
        return None
    try:
        # manifold probabilities often are in [0,1]
        return float(p)
    except Exception:
        return None


def forecast(market: Dict) -> Optional[float]:
    # Try LLM first (if configured), else fallback to heuristic.
    q = market.get("question") or market.get("name") or market.get("title") or ""
    p = llm_forecast_question(q)
    if p is not None:
        return p
    return heuristic_forecast(market)


def kelly_fraction(edge: float, price: float) -> float:
    """Conservative Kelly fraction for binary bets at `price` (market price in [0,1]).

    edge = forecast - price
    This routine returns a small fraction (usually << 1).
    """
    # protect
    if price <= 0 or price >= 1:
        return 0.0
    # approximate fair odds for price p: b = (1-p)/p
    b = (1.0 - price) / price
    # standard Kelly: f* = edge / b
    if b <= 0:
        return 0.0
    f = edge / b
    # scale down aggressively for safety
    return max(0.0, min(0.2, f * 0.25))


def decide(market: Dict, price: Optional[float] = None) -> Optional[Tuple[str, float, float]]:
    """Return (side, price, fraction_of_bankroll) or None.

    side: 'YES' or 'NO'
    price: the current market probability used
    fraction_of_bankroll: fraction to risk
    """
    p = forecast(market)
    if p is None:
        return None
    current = price if price is not None else market.get("probability")
    if current is None:
        return None
    try:
        current = float(current)
    except Exception:
        return None

    edge = p - current
    # require a minimum edge
    if abs(edge) < 0.03:
        return None

    # side determination
    side = "YES" if edge > 0 else "NO"

    frac = kelly_fraction(edge, current)
    if frac <= 0:
        return None
    return side, current, frac
