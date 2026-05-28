"""
CryptoSage — Configuration Settings
=====================================
Central configuration for all agents, APIs, and application settings.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Application ────────────────────────────────────────────────────────────────
APP_NAME        = "CryptoSage"
APP_VERSION     = "2.0.0"
APP_DESCRIPTION = "AI-Powered Multi-Agent Crypto Intelligence System"

# ── Google / Gemini ────────────────────────────────────────────────────────────
GOOGLE_API_KEY  = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL    = "gemini-2.5-flash"   # Fast model for real-time responses

# ── Server ─────────────────────────────────────────────────────────────────────
SERVER_HOST     = "0.0.0.0"
SERVER_PORT     = 8000
FRONTEND_DIR    = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

# ── CoinGecko API (free, no key needed) ───────────────────────────────────────
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
COINGECKO_TIMEOUT  = 10   # seconds

# ── Fear & Greed Index ─────────────────────────────────────────────────────────
FEAR_GREED_URL = "https://api.alternative.me/fng/?limit=1"

# ── Crypto News (using CryptoPanic free RSS via feedparser alternative) ────────
CRYPTO_NEWS_URL = "https://cryptonews.com/news/feed/"

# ── Portfolio defaults ─────────────────────────────────────────────────────────
DEFAULT_CURRENCY   = "usd"
DEFAULT_CHART_DAYS = 30

# ── Risk thresholds ───────────────────────────────────────────────────────────
RISK_LOW_THRESHOLD    = 30   # score 0-100
RISK_MEDIUM_THRESHOLD = 60
RISK_HIGH_THRESHOLD   = 80

# ── Supported coins (for validation) ─────────────────────────────────────────
COIN_ID_MAP = {
    "btc":      "bitcoin",
    "eth":      "ethereum",
    "sol":      "solana",
    "bnb":      "binancecoin",
    "xrp":      "ripple",
    "ada":      "cardano",
    "avax":     "avalanche-2",
    "doge":     "dogecoin",
    "dot":      "polkadot",
    "matic":    "matic-network",
    "link":     "chainlink",
    "uni":      "uniswap",
    "ltc":      "litecoin",
    "atom":     "cosmos",
    "near":     "near",
    "bitcoin":  "bitcoin",
    "ethereum": "ethereum",
    "solana":   "solana",
}
