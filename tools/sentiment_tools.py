"""
CryptoSage — Sentiment Analysis Tools (UPGRADED)
=================================================
Fix 1: Real news from free RSS feeds (no API key needed)
Fix 2: Actual headlines instead of coin description text
"""
import httpx
import json
import re
from datetime import datetime
from urllib.request import urlopen
from urllib.parse import quote


# ── Tool 1: Fear & Greed Index ────────────────────────────────────────────────
def get_fear_greed_index() -> dict:
    """
    Fetches the current Crypto Fear & Greed Index from alternative.me.
    Scale: 0 = Extreme Fear, 100 = Extreme Greed.

    Returns:
        dict with fear/greed value, classification, and timestamp
    """
    try:
        url = "https://api.alternative.me/fng/?limit=1"
        with httpx.Client(timeout=10) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()

        fng = data.get("data", [{}])[0]
        value = int(fng.get("value", 50))

        return {
            "value": value,
            "classification": fng.get("value_classification", "Neutral"),
            "interpretation": _interpret_fear_greed(value),
            "timestamp": fng.get("timestamp", ""),
            "time_until_update": fng.get("time_until_update", ""),
            "status": "success",
        }
    except Exception as e:
        return {"error": f"Failed to fetch Fear & Greed Index: {str(e)}"}


# ── Tool 2: Real Crypto News from RSS Feeds ───────────────────────────────────
def get_crypto_news(query: str = "bitcoin") -> dict:
    """
    Fetches REAL cryptocurrency news headlines from free RSS feeds.
    Sources: CoinDesk RSS, Cointelegraph RSS, Decrypt RSS — all free, no key.

    Args:
        query: Search term (e.g., 'bitcoin', 'ethereum', 'btc')

    Returns:
        dict with list of real news headlines and overall sentiment
    """
    try:
        # Normalize coin name for search
        coin_name_map = {
            "btc": "bitcoin", "eth": "ethereum", "sol": "solana",
            "bnb": "binance", "xrp": "ripple", "ada": "cardano",
            "doge": "dogecoin", "dot": "polkadot", "avax": "avalanche",
            "link": "chainlink", "matic": "polygon", "atom": "cosmos",
            "bitcoin": "bitcoin", "ethereum": "ethereum", "solana": "solana",
        }
        search_term = coin_name_map.get(query.lower().strip(), query.lower().strip())

        # Free RSS feeds — no API key required
        rss_feeds = [
            f"https://feeds.feedburner.com/CoinDesk",
            "https://cointelegraph.com/rss",
            "https://decrypt.co/feed",
        ]

        news_items = []
        headers = {"User-Agent": "CryptoSage/1.0 (educational project)"}

        for feed_url in rss_feeds:
            if len(news_items) >= 8:
                break
            try:
                with httpx.Client(timeout=8, follow_redirects=True) as client:
                    resp = client.get(feed_url, headers=headers)
                    if resp.status_code != 200:
                        continue
                    content = resp.text

                # Parse RSS items with simple regex (no extra libs needed)
                items = re.findall(r'<item>(.*?)</item>', content, re.DOTALL)
                source = "CoinDesk" if "coindesk" in feed_url else \
                         "Cointelegraph" if "cointelegraph" in feed_url else "Decrypt"

                for item in items[:6]:
                    title_match = re.search(r'<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', item, re.DOTALL)
                    date_match = re.search(r'<pubDate>(.*?)</pubDate>', item, re.DOTALL)

                    if not title_match:
                        continue

                    headline = title_match.group(1).strip()
                    # Clean HTML entities
                    headline = headline.replace('&amp;', '&').replace('&lt;', '<') \
                                       .replace('&gt;', '>').replace('&#8217;', "'") \
                                       .replace('&#8220;', '"').replace('&#8221;', '"')
                    pub_date = date_match.group(1).strip() if date_match else ""

                    # Only include if relevant to the searched coin
                    if search_term.lower() in headline.lower() or \
                       query.upper() in headline or \
                       search_term == "bitcoin":  # BTC is in most crypto news
                        sentiment = _score_headline_sentiment(headline)
                        news_items.append({
                            "headline": headline,
                            "sentiment": sentiment,
                            "source": source,
                            "published": pub_date,
                        })

            except Exception:
                continue  # Try next feed

        # Fallback: if no RSS news found, use CoinGecko market data signals
        if not news_items:
            news_items = _get_market_signal_news(search_term)

        # Calculate overall sentiment
        if news_items:
            bullish = sum(1 for n in news_items if n["sentiment"] == "bullish")
            bearish = sum(1 for n in news_items if n["sentiment"] == "bearish")
            if bullish > bearish:
                overall = "bullish"
            elif bearish > bullish:
                overall = "bearish"
            else:
                overall = "neutral"
        else:
            overall = "neutral"

        return {
            "coin": search_term,
            "news_items": news_items[:6],  # Top 6 headlines
            "overall_sentiment": overall,
            "headlines_count": len(news_items),
            "sources": list(set(n["source"] for n in news_items)),
            "status": "success",
        }

    except Exception as e:
        return {"error": f"Failed to fetch news: {str(e)}"}


# ── Tool 3: Comprehensive Sentiment Analysis ───────────────────────────────────
def analyze_market_sentiment(coin: str) -> dict:
    """
    Provides a comprehensive sentiment analysis combining Fear & Greed Index,
    real news headlines, and market momentum indicators.

    Args:
        coin: Cryptocurrency name or symbol (e.g., 'bitcoin', 'btc')

    Returns:
        dict with composite sentiment score and breakdown
    """
    try:
        fng = get_fear_greed_index()
        news = get_crypto_news(coin)

        fng_value = fng.get("value", 50) if fng.get("status") == "success" else 50
        news_sentiment = news.get("overall_sentiment", "neutral")

        fng_score = fng_value
        sentiment_map = {"bullish": 75, "neutral": 50, "bearish": 25}
        news_score = sentiment_map.get(news_sentiment, 50)

        composite = round(fng_score * 0.5 + news_score * 0.5)

        if composite >= 70:
            verdict = "STRONGLY BULLISH"
            recommendation = "Market conditions favor buying. Consider gradual entry."
        elif composite >= 55:
            verdict = "SLIGHTLY BULLISH"
            recommendation = "Cautiously optimistic. DCA (Dollar Cost Average) recommended."
        elif composite >= 45:
            verdict = "NEUTRAL"
            recommendation = "Market is indecisive. Hold current positions, wait for clarity."
        elif composite >= 30:
            verdict = "SLIGHTLY BEARISH"
            recommendation = "Exercise caution. Tighten stop-losses and reduce exposure."
        else:
            verdict = "STRONGLY BEARISH"
            recommendation = "High risk environment. Consider reducing positions or hedging."

        return {
            "coin": coin,
            "composite_score": composite,
            "verdict": verdict,
            "recommendation": recommendation,
            "breakdown": {
                "fear_greed_index": {
                    "value": fng_value,
                    "classification": fng.get("classification", "N/A"),
                    "weight": "50%",
                },
                "news_sentiment": {
                    "overall": news_sentiment,
                    "score": news_score,
                    "weight": "50%",
                    "headlines_analyzed": len(news.get("news_items", [])),
                    "sources": news.get("sources", []),
                },
            },
            "status": "success",
        }
    except Exception as e:
        return {"error": f"Sentiment analysis failed: {str(e)}"}


# ── Helpers ───────────────────────────────────────────────────────────────────
def _score_headline_sentiment(headline: str) -> str:
    """Score a news headline as bullish, bearish, or neutral."""
    h = headline.lower()

    bullish_words = [
        "surge", "surges", "rally", "rallies", "gain", "gains", "rise", "rises",
        "bull", "bullish", "high", "record", "breakout", "adoption", "launch",
        "approve", "approved", "approval", "partnership", "upgrade", "growth",
        "buy", "invest", "moon", "soar", "soars", "hit", "milestone", "ath",
        "all-time", "positive", "boost", "boom", "jump", "jumps",
    ]
    bearish_words = [
        "crash", "crashes", "drop", "drops", "fall", "falls", "plunge", "plunges",
        "bear", "bearish", "low", "hack", "hacked", "scam", "fraud", "ban", "banned",
        "regulation", "sec", "lawsuit", "concern", "warning", "risk", "lose", "loss",
        "sell", "selloff", "dump", "dumps", "decline", "declines", "fear", "crisis",
        "collapse", "collapses", "penalty", "fine", "investigation",
    ]

    bull_count = sum(1 for w in bullish_words if w in h)
    bear_count = sum(1 for w in bearish_words if w in h)

    if bull_count > bear_count:
        return "bullish"
    elif bear_count > bull_count:
        return "bearish"
    return "neutral"


def _get_market_signal_news(coin_id: str) -> list:
    """Fallback: generate news signals from CoinGecko market data."""
    try:
        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
        params = {"localization": "false", "tickers": "false",
                  "market_data": "true", "community_data": "false",
                  "developer_data": "false"}
        with httpx.Client(timeout=12) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        market = data.get("market_data", {})
        name = data.get("name", coin_id.capitalize())
        items = []

        price_change_24h = market.get("price_change_percentage_24h", 0) or 0
        price_change_7d = market.get("price_change_percentage_7d", 0) or 0

        if price_change_24h:
            direction = "surges" if price_change_24h > 0 else "drops"
            items.append({
                "headline": f"{name} {direction} {abs(round(price_change_24h, 1))}% in 24 hours",
                "sentiment": "bullish" if price_change_24h > 2 else "bearish" if price_change_24h < -2 else "neutral",
                "source": "Market Data",
                "published": "",
            })

        if price_change_7d:
            trend = "weekly uptrend" if price_change_7d > 0 else "weekly downtrend"
            items.append({
                "headline": f"{name} in {trend}: {round(price_change_7d, 1)}% over 7 days",
                "sentiment": "bullish" if price_change_7d > 5 else "bearish" if price_change_7d < -5 else "neutral",
                "source": "Trend Analysis",
                "published": "",
            })

        return items
    except Exception:
        return []


def _interpret_fear_greed(value: int) -> str:
    if value <= 20:
        return "Extreme Fear — Market is very scared. Historically a good buying opportunity."
    elif value <= 40:
        return "Fear — Investors are worried. Prices may be undervalued."
    elif value <= 60:
        return "Neutral — Market is indecisive. No strong signal in either direction."
    elif value <= 80:
        return "Greed — Investors are getting greedy. Be cautious of overvaluation."
    else:
        return "Extreme Greed — Market is euphoric. High risk of correction. Consider taking profits."
