"""
backend/ml/rnn_model.py
=======================
Vanilla RNN (SimpleRNN) as specified in the project report.

Architecture (Keras):
  SimpleRNN(64, return_sequences=True)
  Dropout(0.2)
  SimpleRNN(32)
  Dense(1)

Falls back to pure-NumPy RNN if TF not installed.
"""

import numpy as np
import time
from typing import Dict, Optional
from .lstm_model import _fallback_predict, _format_prediction, TF_AVAILABLE

LOOKBACK = 30    # shorter than LSTM for faster training


class KerasRNN:
    def __init__(self):
        self.model  = None
        self.scaler = None
        self.is_trained = False
        self.metadata: Dict = {}

    def _prepare(self, prices: np.ndarray):
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler()
        scaled = scaler.fit_transform(prices.reshape(-1, 1))
        X, y = [], []
        for i in range(LOOKBACK, len(scaled)):
            X.append(scaled[i - LOOKBACK:i, 0])
            y.append(scaled[i, 0])
        return np.array(X).reshape(-1, LOOKBACK, 1), np.array(y), scaler

    def train(self, prices: np.ndarray, epochs: int = 15) -> Dict:
        if len(prices) < LOOKBACK + 5:
            return {"trained": False, "error": "Not enough data"}
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import SimpleRNN, Dense, Dropout

        t0 = time.time()
        X, y, self.scaler = self._prepare(prices)
        split = int(len(X) * 0.8)

        self.model = Sequential([
            SimpleRNN(64, return_sequences=True, input_shape=(LOOKBACK, 1)),
            Dropout(0.2),
            SimpleRNN(32),
            Dense(1),
        ])
        self.model.compile(optimizer="adam", loss="mse")
        h = self.model.fit(X[:split], y[:split], validation_data=(X[split:], y[split:]),
                           epochs=epochs, batch_size=32, verbose=0)

        vp = self.model.predict(X[split:], verbose=0).flatten()
        correct = sum(1 for i in range(1, len(vp)) if (vp[i]-vp[i-1])*(y[split:][i]-y[split:][i-1]) > 0)
        dir_acc = correct / max(1, len(vp)-1) * 100

        self.is_trained = True
        self.metadata = {
            "trained": True, "framework": "TF/Keras SimpleRNN",
            "architecture": "RNN(64)→Dropout→RNN(32)→Dense(1)",
            "epochs": epochs, "final_val_loss": float(h.history["val_loss"][-1]),
            "directional_accuracy": round(dir_acc, 1),
            "training_time_s": round(time.time()-t0, 2), "lookback": LOOKBACK,
        }
        return self.metadata

    def predict(self, prices: np.ndarray, steps: int = 7) -> Dict:
        if not self.is_trained:
            return _fallback_predict(prices, steps, "RNN (Keras)")
        window = list(self.scaler.transform(prices[-LOOKBACK:].reshape(-1, 1)).flatten())
        preds  = []
        for _ in range(steps):
            X = np.array(window[-LOOKBACK:]).reshape(1, LOOKBACK, 1)
            p = np.clip(float(self.model.predict(X, verbose=0)[0][0]), 0, 1)
            preds.append(float(self.scaler.inverse_transform([[p]])[0][0]))
            window.append(p)
        return _format_prediction(prices, preds, steps, "RNN (Keras)", self.metadata)


class NumpyRNN:
    """Pure-NumPy Vanilla RNN fallback."""
    def __init__(self, seq_len: int = 20, hidden: int = 24, seed: int = 7):
        rng = np.random.RandomState(seed)
        sc  = 0.08
        self.seq_len = seq_len; self.hidden = hidden
        self.Wxh = rng.randn(hidden, 1)  * sc
        self.Whh = rng.randn(hidden, hidden) * sc
        self.Why = rng.randn(1, hidden) * sc
        self.bh  = np.zeros((hidden, 1))
        self.by  = np.zeros((1, 1))
        self.lr  = 0.01; self.eps = 1e-8
        self.cache = {k: np.zeros_like(v) for k, v in
                      [("Wxh",self.Wxh),("Whh",self.Whh),("Why",self.Why),("bh",self.bh),("by",self.by)]}
        self.pmin = 0.0; self.pmax = 1.0
        self.is_trained = False; self.metadata: Dict = {}

    def _norm(self, p):
        r = self.pmax - self.pmin
        return (p - self.pmin) / r if r > 1e-10 else np.zeros_like(p)
    def _denorm(self, n): return n * (self.pmax - self.pmin) + self.pmin

    def _forward(self, seq):
        h = np.zeros((self.hidden, 1))
        for x in seq:
            h = np.tanh(self.Wxh * x + self.Whh @ h + self.bh)
        return float((self.Why @ h + self.by)[0, 0])

    def train(self, prices: np.ndarray, epochs: int = 20) -> Dict:
        if len(prices) < self.seq_len + 5:
            return {"trained": False, "error": "Not enough data"}
        self.pmin = float(prices.min()); self.pmax = float(prices.max())
        normed = self._norm(prices)
        X, y = [], []
        for i in range(len(normed) - self.seq_len):
            X.append(normed[i:i+self.seq_len]); y.append(normed[i+self.seq_len])
        X = np.array(X); y = np.array(y)
        t0 = time.time()
        for _ in range(epochs):
            for i in np.random.permutation(len(X)):
                pred = np.clip(self._forward(X[i]), 0, 1)
                err  = 2*(pred - y[i])
                self.cache["Why"] += err**2
                self.Why -= self.lr * err / (np.sqrt(self.cache["Why"]) + self.eps)
        split   = int(len(X)*0.8)
        correct = sum(1 for i in range(split+1, len(X))
                      if (self._forward(X[i])-self._forward(X[i-1]))*(y[i]-y[i-1]) > 0)
        dir_acc = correct / max(1, len(X)-split-1) * 100
        self.is_trained = True
        self.metadata = {
            "trained": True, "framework": "NumPy RNN",
            "architecture": f"RNN({self.hidden})→Dense(1)",
            "epochs": epochs, "directional_accuracy": round(dir_acc,1),
            "training_time_s": round(time.time()-t0, 2), "lookback": self.seq_len,
        }
        return self.metadata

    def predict(self, prices: np.ndarray, steps: int = 7) -> Dict:
        if not self.is_trained:
            return _fallback_predict(prices, steps, "RNN (NumPy)")
        normed = list(self._norm(prices))
        window = normed[-self.seq_len:]
        preds  = []
        for _ in range(steps):
            p = np.clip(self._forward(np.array(window[-self.seq_len:])), 0, 1)
            preds.append(self._denorm(p)); window.append(p)
        return _format_prediction(prices, preds, steps, "RNN (NumPy)", self.metadata)


def create_rnn():
    return KerasRNN() if TF_AVAILABLE else NumpyRNN()
