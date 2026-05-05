# 🪙 HindustanCoin — Cryptocurrency Authenticity Checker & Price Prediction System

**B.Tech Final Year Project — AI & Data Science**
Velammal Institute of Technology, Chennai — Anna University, May 2026

**Authors:** Bharath Kumar K · Dhakshanamoorthy K · Poorna Prasad J
**Supervisor:** Dr. S. PadmaPriya, M.E, Ph.D — Professor, AI & Data Science

---

## ⚡ Run in One Command

```bash
python main.py
```

**Browser opens automatically at http://localhost:3000**

> `main.py` handles everything: creates virtual environment, installs all packages, starts both servers, opens browser.

---

## 📋 Prerequisites (install once)

| Tool | Min Version | Download |
|---|---|---|
| **Python** | 3.8+ | https://www.python.org/downloads/ |
| **Node.js** | 18+ | https://nodejs.org/ |

---

## 📁 Project Structure

```
HindustanCoin/
│
├── main.py                    ← ONE-CLICK LAUNCHER — run this!
├── requirements.txt           ← All Python packages (auto-installed)
├── .env                       ← API keys (optional — app works without them)
├── .gitignore
├── README.md
│
├── backend/                   ← Python Flask backend (port 5000)
│   ├── app.py                 ← All 8 REST API routes
│   ├── cache.db               ← SQLite API response cache (auto-created)
│   └── ml/                    ← Machine Learning models
│       ├── __init__.py
│       ├── lstm_model.py      ← LSTM (Keras LSTM-64/32 + NumPy fallback)
│       ├── rnn_model.py       ← RNN  (Keras SimpleRNN-64/32 + NumPy fallback)
│       ├── indicators.py      ← RSI, MACD, SMA (ta library + NumPy fallback)
│       └── sentiment.py       ← VADER NLP + TextBlob sentiment analysis
│
└── frontend/                  ← Next.js React frontend (port 3000)
    ├── app/
    │   ├── page.tsx            ← Root page with HindustanCoin logo
    │   ├── layout.tsx          ← Dark theme layout
    │   └── globals.css         ← Tailwind base styles
    ├── lib/
    │   └── api.ts              ← All HTTP calls to Python backend
    ├── components/
    │   ├── crypto-dashboard.tsx      ← Main dashboard with tabs
    │   ├── crypto-card.tsx           ← Coin price cards grid
    │   ├── crypto-chart.tsx          ← OHLC candlestick chart
    │   ├── crypto-news.tsx           ← Live news feed (CryptoCompare)
    │   ├── sentiment-analysis.tsx    ← Social sentiment (VADER + CoinGecko)
    │   ├── trading-signals.tsx       ← LSTM+RNN signals + RSI/MACD
    │   ├── volume-analysis.tsx       ← Volume analytics
    │   ├── portfolio-tracker.tsx     ← Portfolio P&L + risk score
    │   ├── portfolio-diversification.tsx ← Sector allocation chart
    │   ├── price-alerts.tsx          ← Price alert notifications
    │   ├── loading-dashboard.tsx     ← Loading skeleton
    │   └── ui/                       ← shadcn/ui component library
    ├── package.json
    └── next.config.mjs
```

---

## 🤖 Machine Learning Stack

### LSTM — Long Short-Term Memory (`backend/ml/lstm_model.py`)

Implements the architecture from the project report using **TensorFlow/Keras**:

```
Input (LOOKBACK=60 timesteps)
  → LSTM(64 units, return_sequences=True)
  → Dropout(0.2)
  → LSTM(32 units, return_sequences=False)
  → Dropout(0.2)
  → Dense(32, activation='relu')
  → Dense(1)              ← predicted next price (normalised)
```

- **Optimiser:** Adam (lr=0.001)
- **Loss:** Mean Squared Error (MSE)
- **Normalisation:** MinMaxScaler [0, 1]
- **Training data:** 90 days of hourly OHLCV from CoinGecko
- **Validation:** 80/20 split
- **Inference:** Recursive multi-step prediction (7-day horizon)
- **Fallback:** Pure-NumPy LSTM if TensorFlow is not installed

**LSTM Cell Equations (Hochreiter & Schmidhuber, 1997):**
```
f_t = σ(W_f · [h_{t-1}, x_t] + b_f)     Forget gate
i_t = σ(W_i · [h_{t-1}, x_t] + b_i)     Input gate
g_t = tanh(W_g · [h_{t-1}, x_t] + b_g)  Candidate values
o_t = σ(W_o · [h_{t-1}, x_t] + b_o)     Output gate
C_t = f_t ⊙ C_{t-1} + i_t ⊙ g_t        Cell state
h_t = o_t ⊙ tanh(C_t)                   Hidden state
```

### RNN — Vanilla Recurrent Neural Network (`backend/ml/rnn_model.py`)

```
Input (LOOKBACK=30 timesteps)
  → SimpleRNN(64 units, return_sequences=True)
  → Dropout(0.2)
  → SimpleRNN(32 units)
  → Dense(1)
```

- Used as secondary model; ensemble = LSTM(60%) + RNN(40%)
- **Fallback:** Pure-NumPy Vanilla RNN with AdaGrad optimiser

**RNN Recurrence:**
```
h_t = tanh(W_hh · h_{t-1} + W_xh · x_t + b_h)
y_t = W_hy · h_t + b_y
```

### NLP — Sentiment Analysis (`backend/ml/sentiment.py`)

- **Primary:** VADER `SentimentIntensityAnalyzer` — compound score ∈ [-1, +1]
  - Optimised for social media text (emojis, caps, slang)
  - Positive: compound ≥ 0.05 | Negative: ≤ -0.05 | Neutral: otherwise
- **Secondary:** TextBlob polarity validation
- **Community data:** CoinGecko `sentiment_votes_up_percentage`, Twitter followers, Reddit subscribers

### Technical Indicators (`backend/ml/indicators.py`)

| Indicator | Specification | Source |
|---|---|---|
| RSI | 14-period, oversold<30, overbought>70 | Wilder (1978) |
| MACD | 12/26 EMA, 9-period signal line | Appel (1979) |
| SMA | 20-period and 50-period | Standard |
| Volume | Derived from 24h price change proxy | CoinGecko |

Uses the `ta` library (wraps pandas calculations) with NumPy fallback.

---

## 🏗️ Backend API (`backend/app.py`)

All routes cache responses in **SQLite** (`backend/cache.db`) to respect API rate limits.

| Method | Endpoint | Description | Cache TTL |
|---|---|---|---|
| GET | `/api/health` | Server status + ML feature flags | — |
| GET | `/api/crypto/markets` | Top 30 coins by market cap | 60 s |
| GET | `/api/crypto/history?id=&days=` | OHLC candlestick data | 5 min |
| GET | `/api/crypto/news?id=` | Latest crypto news articles | 10 min |
| GET | `/api/crypto/sentiment?id=` | VADER NLP + CoinGecko community | 5 min |
| GET | `/api/crypto/signals?id=` | LSTM + RNN + RSI + MACD + SMA | 10 min |
| GET | `/api/crypto/authenticity?id=` | 7-factor legitimacy score | 10 min |
| POST | `/api/portfolio/analyze` | Risk score + diversification | — |

### Authenticity Checker — 7 Factors

| Factor | Weight | Pass Threshold |
|---|---|---|
| CoinGecko Trust Score | 20% | Score > 40 |
| Market Capitalisation | 20% | > $1M USD |
| Daily Trading Volume | 15% | > $10K USD |
| Exchange Listings | 15% | Listed on ≥ 3 exchanges |
| Community Presence | 10% | Twitter > 1K or Reddit > 500 |
| Developer Activity | 10% | Commits in last 4 weeks |
| Official Website | 10% | URL confirmed |

**Score → Verdict:** ≥80 Legitimate | 60–79 Caution | 40–59 High Risk | <40 Avoid

---

## 🖥️ Frontend (Original — Unchanged)

The frontend code is exactly as provided. Only `frontend/lib/api.ts` was updated to point to the Python backend instead of using simulated data.

**Dashboard Tabs:**
- **Market** — Live coin cards + OHLC chart + Timeframe selector (24h/7d/30d/1Y)
- **Volume** — Volume analysis panels
- **Trading Signals** — AI BUY/SELL/HOLD + MACD + RSI + Moving Averages (now real)
- **Sentiment** — Social sentiment bars + VADER-classified posts (now real)
- **News** — Live articles from CryptoCompare (now real)
- **Portfolio** — Holdings tracker + P&L + Pie chart + Diversification + Price Alerts

---

## 🔑 API Keys (All Optional)

| Variable | Service | Get Free Key | Unlocks |
|---|---|---|---|
| `COINGECKO_API_KEY` | CoinGecko | https://www.coingecko.com/en/api | Higher rate limits |
| `CRYPTOCOMPARE_API_KEY` | CryptoCompare | https://www.cryptocompare.com/cryptopian/api-keys | Live news feed |
| `TWITTER_BEARER_TOKEN` | X/Twitter | https://developer.x.com/ | Live tweet sentiment |

Add keys to the `.env` file. **Without any keys the app works perfectly** using CoinGecko's free public API and intelligent fallback data.

---

## 📦 Python Packages

| Package | Version | Purpose |
|---|---|---|
| `flask` | 3.0.3 | REST API web framework |
| `flask-cors` | 4.0.1 | Cross-Origin headers for Next.js |
| `requests` | 2.32.3 | HTTP calls to external APIs |
| `python-dotenv` | 1.0.1 | Load `.env` file |
| `numpy` | 1.26.4 | LSTM/RNN matrix math |
| `pandas` | 2.2.2 | Data manipulation |
| `ta` | 0.11.0 | RSI, MACD, SMA indicators |
| `vaderSentiment` | 3.3.2 | Social media NLP sentiment |
| `textblob` | 0.18.0 | Secondary NLP validation |
| `scikit-learn` | 1.4.2 | MinMaxScaler + RandomForest |
| `tensorflow` | 2.16.1 | LSTM + RNN deep learning |

> **Note:** TensorFlow is ~600 MB. If the download is slow or fails, comment out `tensorflow` in `requirements.txt`. The app will use the built-in pure-NumPy LSTM/RNN fallback automatically.

---

## 🛑 Troubleshooting

| Problem | Solution |
|---|---|
| `python` not recognised | Install Python 3.8+ and add to PATH |
| `node` not recognised | Install Node.js 18+ from nodejs.org |
| Frontend shows no data | Check terminal for `[BACKEND]` lines. Visit http://localhost:5000/api/health |
| TensorFlow install fails | Comment out `tensorflow` line in `requirements.txt` — NumPy LSTM is used automatically |
| Port already in use | Edit `.env` → `BACKEND_PORT=5001`, then update `BACKEND` in `frontend/lib/api.ts` |
| `npm install` fails | Run manually: `cd frontend && npm install` |
| First load slow | LSTM + RNN train on first request (~10–30s per coin). Cached for 10 min after. |

---

## 🔬 System Requirements (from Report)

- **CPU:** Intel Core i5 or equivalent (i7 recommended)
- **RAM:** 8 GB minimum (16 GB recommended for simultaneous model inference)
- **Storage:** 50 GB free (500 MB for model weights, 2 GB for cache)
- **Network:** 5 Mbps broadband for API calls
- **OS:** Windows 10+, macOS 12+, Ubuntu 20.04+
- **Browser:** Google Chrome (recommended)

---

## 📚 References

- Hochreiter, S. & Schmidhuber, J. (1997) Long Short-Term Memory. Neural Computation 9(8)
- Appel, G. (1979) Moving Average Convergence-Divergence Trading Method
- Wilder, J.W. (1978) New Concepts in Technical Trading Systems
- Bollen, J., Mao, H. & Zeng, X. (2011) Twitter Mood Predicts the Stock Market
- McNally, S., Roche, J. & Caton, S. (2018) Predicting Bitcoin Price Using Machine Learning
- CoinGecko API v3: https://www.coingecko.com/en/api/documentation
- CryptoCompare API: https://min-api.cryptocompare.com/
