"""
CryptoSage — Market Tools (UPGRADED)
======================================
Fix 3: Universal coin lookup — resolves ANY of 10,000+ coins via CoinGecko search
"""
import httpx
import json
from typing import Optional


# ── Helper: Resolve ANY coin to CoinGecko ID ─────────────────────────────────
def _resolve_coin_id(symbol: str) -> str:
    """Map common symbols/names to CoinGecko coin IDs. Falls back to search API."""
    COIN_MAP = {
        "btc": "bitcoin", "bitcoin": "bitcoin",
        "eth": "ethereum", "ethereum": "ethereum",
        "sol": "solana", "solana": "solana",
        "bnb": "binancecoin", "binancecoin": "binancecoin",
        "xrp": "ripple", "ripple": "ripple",
        "ada": "cardano", "cardano": "cardano",
        "avax": "avalanche-2", "avalanche": "avalanche-2",
        "doge": "dogecoin", "dogecoin": "dogecoin",
        "dot": "polkadot", "polkadot": "polkadot",
        "matic": "matic-network", "polygon": "matic-network",
        "link": "chainlink", "chainlink": "chainlink",
        "uni": "uniswap", "uniswap": "uniswap",
        "ltc": "litecoin", "litecoin": "litecoin",
        "atom": "cosmos", "cosmos": "cosmos",
        "near": "near",
        "shib": "shiba-inu", "shiba": "shiba-inu",
        "pepe": "pepe", "floki": "floki",
        "arb": "arbitrum", "arbitrum": "arbitrum",
        "op": "optimism", "optimism": "optimism",
        "sui": "sui", "apt": "aptos", "aptos": "aptos",
        "inj": "injective-protocol", "injective": "injective-protocol",
        "fet": "fetch-ai", "render": "render-token",
        "tia": "celestia", "celestia": "celestia",
        "sei": "sei-network", "stx": "blockstack",
        "ondo": "ondo-finance", "jup": "jupiter-exchange-solana",
    }
    s = symbol.lower().strip()
    if s in COIN_MAP:
        return COIN_MAP[s]

    # Unknown coin — search CoinGecko (works for all 10,000+ coins)
    try:
        with httpx.Client(timeout=8) as client:
            resp = client.get(
                "https://api.coingecko.com/api/v3/search",
                params={"query": s}
            )
            resp.raise_for_status()
            data = resp.json()
        coins = data.get("coins", [])
        if coins:
            return coins[0]["id"]
    except Exception:
        pass
    return s


# ── Tool 1: Get Live Crypto Price ─────────────────────────────────────────────
def get_crypto_price(symbol: str, vs_currency: str = "usd") -> dict:
    """
    Fetches the current price, 24h change, market cap, and volume
    for ANY cryptocurrency from CoinGecko.

    Args:
        symbol: Coin ID or symbol (e.g., 'bitcoin', 'btc', 'pepe', 'sui')
        vs_currency: Fiat currency (default: 'usd')

    Returns:
        dict with price data or error message
    """
    try:
        coin_id = _resolve_coin_id(symbol)
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": coin_id,
            "vs_currencies": vs_currency,
            "include_24hr_change": "true",
            "include_24hr_vol": "true",
            "include_market_cap": "true",
            "include_last_updated_at": "true",
        }
        with httpx.Client(timeout=10) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        if coin_id not in data:
            return {"error": f"Coin '{symbol}' not found. Try using the full name (e.g., 'pepe', 'sui')."}

        coin_data = data[coin_id]
        return {
            "coin": coin_id,
            "symbol_input": symbol,
            "price": coin_data.get(vs_currency, "N/A"),
            "market_cap": coin_data.get(f"{vs_currency}_market_cap", "N/A"),
            "volume_24h": coin_data.get(f"{vs_currency}_24h_vol", "N/A"),
            "change_24h_pct": round(coin_data.get(f"{vs_currency}_24h_change", 0), 2),
            "currency": vs_currency.upper(),
            "status": "success",
        }
    except httpx.HTTPStatusError as e:
        return {"error": f"CoinGecko API error: {e.response.status_code}"}
    except Exception as e:
        return {"error": f"Failed to fetch price: {str(e)}"}


# ── Tool 2: Get Price History ─────────────────────────────────────────────────
def get_price_history(coin_id: str, days: int = 30) -> dict:
    """
    Fetches historical price data for trend analysis.

    Args:
        coin_id: Coin ID or symbol (any coin)
        days: Number of days (default: 30)

    Returns:
        dict with price history data
    """
    try:
        resolved = _resolve_coin_id(coin_id)
        url = f"https://api.coingecko.com/api/v3/coins/{resolved}/market_chart"
        params = {"vs_currency": "usd", "days": str(days)}

        with httpx.Client(timeout=15) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        prices = data.get("prices", [])
        if not prices:
            return {"error": "No price history available."}

        price_values = [p[1] for p in prices]
        return {
            "coin": resolved,
            "days": days,
            "data_points": len(prices),
            "start_price": round(price_values[0], 2),
            "end_price": round(price_values[-1], 2),
            "high": round(max(price_values), 2),
            "low": round(min(price_values), 2),
            "average": round(sum(price_values) / len(price_values), 2),
            "price_change_pct": round(
                ((price_values[-1] - price_values[0]) / price_values[0]) * 100, 2
            ),
            "recent_prices": [
                {"timestamp": p[0], "price": round(p[1], 2)}
                for p in prices[-10:]
            ],
            "status": "success",
        }
    except httpx.HTTPStatusError as e:
        return {"error": f"CoinGecko API error: {e.response.status_code}"}
    except Exception as e:
        return {"error": f"Failed to fetch history: {str(e)}"}


# ── Tool 3: Get Trending Coins ────────────────────────────────────────────────
def get_trending_coins() -> dict:
    """
    Fetches the top trending cryptocurrencies on CoinGecko
    based on search popularity in the last 24 hours.

    Returns:
        dict with list of trending coins
    """
    try:
        url = "https://api.coingecko.com/api/v3/search/trending"
        with httpx.Client(timeout=10) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()

        coins = data.get("coins", [])
        trending = []
        for item in coins[:10]:
            coin = item.get("item", {})
            trending.append({
                "name": coin.get("name", "Unknown"),
                "symbol": coin.get("symbol", "???"),
                "market_cap_rank": coin.get("market_cap_rank", "N/A"),
                "price_btc": coin.get("price_btc", 0),
                "score": coin.get("score", 0),
            })

        return {"trending_coins": trending, "count": len(trending), "status": "success"}
    except Exception as e:
        return {"error": f"Failed to fetch trending coins: {str(e)}"}


# ── Tool 4: Get Market Overview ───────────────────────────────────────────────
def get_market_overview() -> dict:
    """
    Fetches global cryptocurrency market statistics.

    Returns:
        dict with global market overview data
    """
    try:
        url = "https://api.coingecko.com/api/v3/global"
        with httpx.Client(timeout=10) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json().get("data", {})

        return {
            "total_market_cap_usd": data.get("total_market_cap", {}).get("usd", 0),
            "total_volume_24h_usd": data.get("total_volume", {}).get("usd", 0),
            "btc_dominance_pct": round(data.get("market_cap_percentage", {}).get("btc", 0), 2),
            "eth_dominance_pct": round(data.get("market_cap_percentage", {}).get("eth", 0), 2),
            "active_cryptocurrencies": data.get("active_cryptocurrencies", 0),
            "markets": data.get("markets", 0),
            "market_cap_change_24h_pct": round(
                data.get("market_cap_change_percentage_24h_usd", 0), 2
            ),
            "status": "success",
        }
    except Exception as e:
        return {"error": f"Failed to fetch market overview: {str(e)}"}
