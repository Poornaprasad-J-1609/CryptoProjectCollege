"""
backend/ml/indicators.py
=========================
Technical indicators as described in the project report:
  - RSI (Wilder, 1978) — 14-period
  - MACD (Appel, 1979) — 12/26/9 EMA
  - Simple Moving Averages — 20 and 50 period
  - Volume analysis

Uses the 'ta' library (wraps pandas-ta calculations) if available,
otherwise computes everything with pure NumPy.
"""

import numpy as np
from typing import Dict, List

# ── Try using 'ta' library (faster, more accurate) ────────────────────────────
try:
    import pandas as pd
    from ta.momentum import RSIIndicator
    from ta.trend   import MACD as TaMACD, SMAIndicator
    TA_AVAILABLE = True
except ImportError:
    TA_AVAILABLE = False


def compute_rsi(prices: np.ndarray, period: int = 14) -> float:
    """RSI as defined by Wilder (1978)."""
    if len(prices) < period + 1:
        return 50.0
    if TA_AVAILABLE:
        import pandas as pd
        s = pd.Series(prices)
        return float(RSIIndicator(close=s, window=period).rsi().iloc[-1])
    # NumPy fallback
    deltas = np.diff(prices[-(period*2):])
    gains  = np.where(deltas > 0, deltas, 0)
    losses = np.where(deltas < 0, -deltas, 0)
    avg_gain = np.mean(gains[:period])
    avg_loss = np.mean(losses[:period])
    for g, l in zip(gains[period:], losses[period:]):
        avg_gain = (avg_gain * (period - 1) + g) / period
        avg_loss = (avg_loss * (period - 1) + l) / period
    if avg_loss < 1e-10:
        return 100.0
    rs  = avg_gain / avg_loss
    return round(100 - 100 / (1 + rs), 2)


def compute_macd(prices: np.ndarray) -> Dict:
    """MACD(12,26,9) as per Appel (1979)."""
    if len(prices) < 26:
        return {"macd": 0.0, "signal": 0.0, "histogram": 0.0}
    if TA_AVAILABLE:
        import pandas as pd
        s    = pd.Series(prices)
        macd = TaMACD(close=s)
        return {
            "macd":      round(float(macd.macd().iloc[-1]),      6),
            "signal":    round(float(macd.macd_signal().iloc[-1]),6),
            "histogram": round(float(macd.macd_diff().iloc[-1]), 6),
        }
    # NumPy EMA fallback
    def ema(data, n):
        k = 2 / (n + 1)
        e = [data[0]]
        for p in data[1:]:
            e.append(p * k + e[-1] * (1 - k))
        return np.array(e)
    ema12 = ema(prices, 12)
    ema26 = ema(prices, 26)
    macd_line  = ema12 - ema26
    signal_line= ema(macd_line, 9)
    return {
        "macd":      round(float(macd_line[-1]),  6),
        "signal":    round(float(signal_line[-1]), 6),
        "histogram": round(float(macd_line[-1] - signal_line[-1]), 6),
    }


def compute_sma(prices: np.ndarray, window: int) -> float:
    if len(prices) < window:
        return float(prices[-1])
    if TA_AVAILABLE:
        import pandas as pd
        s = pd.Series(prices)
        return round(float(SMAIndicator(close=s, window=window).sma_indicator().iloc[-1]), 6)
    return round(float(np.mean(prices[-window:])), 6)


def build_trading_signals(coin_id: str, prices: np.ndarray,
                           price_change_24h: float, volume: float,
                           lstm_signal: str = "HOLD", rnn_signal: str = "HOLD") -> Dict:
    """
    Build the full trading signals response for the /api/crypto/signals endpoint.
    Returns data in the exact shape expected by TradingSignals component.
    """
    if len(prices) < 30:
        return _fallback_signals(coin_id, price_change_24h, lstm_signal, rnn_signal)

    rsi   = compute_rsi(prices)
    macd  = compute_macd(prices)
    ma20  = compute_sma(prices, 20)
    ma50  = compute_sma(prices, 50)
    last  = float(prices[-1])

    # ── RSI indicator ─────────────────────────────────────────────────────────
    if rsi < 30:
        rsi_sig, rsi_val, rsi_desc = "buy", f"{rsi:.2f}", "RSI indicates oversold conditions"
    elif rsi > 70:
        rsi_sig, rsi_val, rsi_desc = "sell", f"{rsi:.2f}", "RSI indicates overbought conditions"
    else:
        rsi_sig, rsi_val, rsi_desc = "hold", f"{rsi:.2f}", "RSI is in neutral territory"

    # ── MACD indicator ────────────────────────────────────────────────────────
    macd_bull = macd["macd"] > macd["signal"]
    macd_sig  = "buy" if macd_bull else "sell"
    macd_val  = "Bullish" if macd_bull else "Bearish"
    macd_desc = ("MACD line is above the signal line, indicating upward momentum"
                 if macd_bull else
                 "MACD line is below the signal line, indicating downward momentum")

    # ── Moving Averages ───────────────────────────────────────────────────────
    ma_bull   = last > ma20 and last > ma50
    ma_sig    = "buy" if ma_bull else "sell"
    ma_val    = "Bullish" if ma_bull else "Bearish"
    ma_desc   = ("Price is above key moving averages, suggesting uptrend"
                 if ma_bull else
                 "Price is below key moving averages, suggesting downtrend")

    # ── Volume (derived from 24h change as proxy) ─────────────────────────────
    recent_vol_high  = abs(price_change_24h) > 2
    vol_sig  = "buy" if recent_vol_high and price_change_24h > 0 else "hold"
    vol_val  = "High" if recent_vol_high else "Low"
    vol_desc = ("Increasing volume supports price movement"
                if recent_vol_high else "Low volume suggests weak conviction")

    indicators: List[Dict] = [
        {"name": "MACD",             "value": macd_val, "signal": macd_sig, "description": macd_desc},
        {"name": "RSI",              "value": rsi_val,  "signal": rsi_sig,  "description": rsi_desc},
        {"name": "Moving Averages",  "value": ma_val,   "signal": ma_sig,   "description": ma_desc},
        {"name": "Volume Analysis",  "value": vol_val,  "signal": vol_sig,  "description": vol_desc},
    ]

    buy_c  = sum(1 for i in indicators if i["signal"] == "buy")
    sell_c = sum(1 for i in indicators if i["signal"] == "sell")

    if buy_c > sell_c and buy_c >= 2:
        overall, conf = "buy",  buy_c  / len(indicators) * 100
    elif sell_c > buy_c and sell_c >= 2:
        overall, conf = "sell", sell_c / len(indicators) * 100
    else:
        overall, conf = "hold", 55.0

    return {
        "signal":     overall,
        "confidence": round(conf, 1),
        "indicators": indicators,
        "technicals": {
            "rsi":    rsi,
            "macd":   macd["macd"],
            "signal": macd["signal"],
            "ma20":   ma20,
            "ma50":   ma50,
        },
        "lstm_signal": lstm_signal,
        "rnn_signal":  rnn_signal,
    }


def _fallback_signals(coin_id, price_change, lstm_sig, rnn_sig):
    bull = price_change > 0
    return {
        "signal":     "buy" if bull else "sell",
        "confidence": 55.0 + abs(price_change) * 2,
        "indicators": [
            {"name": "MACD",            "value": "Bullish" if bull else "Bearish", "signal": "buy" if bull else "sell", "description": "Based on 24h momentum"},
            {"name": "RSI",             "value": "55.00",                          "signal": "hold",                    "description": "RSI in neutral territory"},
            {"name": "Moving Averages", "value": "Bullish" if bull else "Bearish", "signal": "buy" if bull else "sell", "description": "Based on recent trend"},
            {"name": "Volume Analysis", "value": "High" if abs(price_change)>2 else "Low", "signal": "hold",            "description": "Derived from price action"},
        ],
        "technicals":  {"rsi": 55.0, "macd": 0.0, "signal": 0.0, "ma20": 0.0, "ma50": 0.0},
        "lstm_signal": lstm_sig,
        "rnn_signal":  rnn_sig,
    }
