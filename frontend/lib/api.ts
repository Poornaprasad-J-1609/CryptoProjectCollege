/**
 * HindustanCoin — Frontend API Service
 * Connects to the Python Flask backend on http://localhost:5000
 * All UI components remain unchanged; only this file is updated.
 */

const BACKEND = "http://localhost:5000"

// ─── Market Data ──────────────────────────────────────────────────────────────
export async function fetchCryptoData(): Promise<any[]> {
  try {
    const res = await fetch(`${BACKEND}/api/crypto/markets`, { cache: "no-store" })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] fetchCryptoData:", e)
    return []
  }
}

// ─── OHLC History ─────────────────────────────────────────────────────────────
export async function fetchCryptoHistory(id: string, days = 7): Promise<any[]> {
  try {
    const res = await fetch(`${BACKEND}/api/crypto/history?id=${id}&days=${days}`, { cache: "no-store" })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] fetchCryptoHistory:", e)
    return []
  }
}

// ─── News ─────────────────────────────────────────────────────────────────────
export async function fetchCryptoNews(cryptoId: string): Promise<any[]> {
  try {
    const res = await fetch(`${BACKEND}/api/crypto/news?id=${cryptoId}`, { cache: "no-store" })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] fetchCryptoNews:", e)
    return []
  }
}

// ─── Sentiment ────────────────────────────────────────────────────────────────
export async function fetchCryptoSentiment(cryptoId: string): Promise<any> {
  try {
    const res = await fetch(`${BACKEND}/api/crypto/sentiment?id=${cryptoId}`, { cache: "no-store" })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] fetchCryptoSentiment:", e)
    return { score: 0, positive: 33, neutral: 34, negative: 33, posts: [] }
  }
}

// ─── Trading Signals (LSTM + RNN + Technical Indicators) ─────────────────────
export async function fetchTradingSignals(cryptoId: string): Promise<any> {
  try {
    const res = await fetch(`${BACKEND}/api/crypto/signals?id=${cryptoId}`, { cache: "no-store" })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] fetchTradingSignals:", e)
    return null
  }
}

// ─── Portfolio Analyze ───────────────────────────────────────────────────────
export async function analyzePortfolio(holdings: any[]): Promise<any> {
  try {
    const res = await fetch(`${BACKEND}/api/portfolio/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ holdings }),
    })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  } catch (e) {
    console.error("[api] analyzePortfolio:", e)
    return null
  }
}
