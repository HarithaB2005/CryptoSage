"""
CryptoSage — Report Generation Tools
======================================
ADK Function Tools for synthesizing multi-agent data into structured reports.
"""
import json
from datetime import datetime


# ── Tool 1: Generate Investment Report ────────────────────────────────────────
def generate_investment_report(
    coin: str,
    market_data: str,
    sentiment_data: str,
    risk_data: str,
) -> dict:
    """
    Generates a comprehensive investment report by synthesizing data from
    market, sentiment, and risk analyses.
    
    Args:
        coin: Cryptocurrency name (e.g., 'bitcoin')
        market_data: JSON string with market analysis results
        sentiment_data: JSON string with sentiment analysis results
        risk_data: JSON string with risk assessment results
    
    Returns:
        dict with structured investment report
    """
    try:
        # Parse input data (handle both JSON strings and plain text)
        market = _safe_parse(market_data)
        sentiment = _safe_parse(sentiment_data)
        risk = _safe_parse(risk_data)

        # Extract key metrics
        price = market.get("price", "N/A") if isinstance(market, dict) else "N/A"
        change_24h = market.get("change_24h_pct", "N/A") if isinstance(market, dict) else "N/A"
        
        sentiment_score = sentiment.get("composite_score", 50) if isinstance(sentiment, dict) else 50
        sentiment_verdict = sentiment.get("verdict", "NEUTRAL") if isinstance(sentiment, dict) else "NEUTRAL"
        
        risk_score = risk.get("risk_score", 50) if isinstance(risk, dict) else 50
        risk_level = risk.get("risk_level", "MEDIUM") if isinstance(risk, dict) else "MEDIUM"

        # Calculate overall recommendation
        if isinstance(sentiment_score, (int, float)) and isinstance(risk_score, (int, float)):
            overall_score = (sentiment_score * 0.6) + ((100 - risk_score) * 0.4)
        else:
            overall_score = 50

        if overall_score >= 70:
            action = "BUY"
            confidence = "HIGH"
            summary = f"{coin.title()} shows strong bullish signals with manageable risk."
        elif overall_score >= 55:
            action = "ACCUMULATE"
            confidence = "MEDIUM"
            summary = f"{coin.title()} has moderate upside potential. Consider DCA strategy."
        elif overall_score >= 40:
            action = "HOLD"
            confidence = "MEDIUM"
            summary = f"{coin.title()} market is neutral. Hold current positions."
        elif overall_score >= 25:
            action = "REDUCE"
            confidence = "MEDIUM"
            summary = f"{coin.title()} shows bearish signals. Consider reducing exposure."
        else:
            action = "SELL"
            confidence = "HIGH"
            summary = f"{coin.title()} is in high-risk territory. Consider exiting positions."

        report = {
            "title": f"CryptoSage Investment Report: {coin.upper()}",
            "generated_at": datetime.now().isoformat(),
            "summary": summary,
            "recommendation": {
                "action": action,
                "confidence": confidence,
                "overall_score": round(overall_score, 1),
            },
            "sections": {
                "market_analysis": {
                    "current_price": price,
                    "24h_change": change_24h,
                    "raw_data": market if isinstance(market, dict) else {"info": str(market)},
                },
                "sentiment_analysis": {
                    "score": sentiment_score,
                    "verdict": sentiment_verdict,
                    "raw_data": sentiment if isinstance(sentiment, dict) else {"info": str(sentiment)},
                },
                "risk_assessment": {
                    "risk_score": risk_score,
                    "risk_level": risk_level,
                    "raw_data": risk if isinstance(risk, dict) else {"info": str(risk)},
                },
            },
            "disclaimer": "This report is AI-generated and for informational purposes only. Not financial advice.",
            "status": "success",
        }

        return report
    except Exception as e:
        return {"error": f"Report generation failed: {str(e)}"}


# ── Tool 2: Format Portfolio Summary ──────────────────────────────────────────
def format_portfolio_summary(holdings: str) -> dict:
    """
    Creates a formatted portfolio overview with current values, 
    allocation breakdown, and performance metrics.
    
    Args:
        holdings: JSON string or natural language description of holdings.
                  e.g., '60% BTC, 30% ETH, 10% SOL' or 
                  '[{"coin":"bitcoin","allocation_pct":60,"amount":0.5}]'
    
    Returns:
        dict with formatted portfolio summary
    """
    try:
        import re

        # Parse holdings
        parsed = []
        try:
            parsed = json.loads(holdings)
        except (json.JSONDecodeError, TypeError):
            # Natural language parsing
            parts = re.split(r'[,;]', holdings)
            for part in parts:
                part = part.strip()
                match = re.search(r'(\d+(?:\.\d+)?)\s*%?\s*(\w+)', part)
                if match:
                    parsed.append({
                        "coin": match.group(2).lower(),
                        "allocation_pct": float(match.group(1)),
                    })

        if not parsed:
            return {"error": "Could not parse holdings. Use: '60% BTC, 30% ETH, 10% SOL'"}

        # Fetch current prices
        import httpx
        coin_map = {
            "btc": "bitcoin", "eth": "ethereum", "sol": "solana",
            "bnb": "binancecoin", "xrp": "ripple", "ada": "cardano",
            "doge": "dogecoin", "bitcoin": "bitcoin", "ethereum": "ethereum",
            "solana": "solana",
        }

        coin_ids = [coin_map.get(h["coin"].lower(), h["coin"].lower()) for h in parsed]
        ids_str = ",".join(set(coin_ids))

        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": ids_str,
            "vs_currencies": "usd",
            "include_24hr_change": "true",
        }

        prices = {}
        try:
            with httpx.Client(timeout=10) as client:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                prices = resp.json()
        except Exception:
            pass

        # Build portfolio items
        portfolio_items = []
        for h in parsed:
            coin_id = coin_map.get(h["coin"].lower(), h["coin"].lower())
            price_info = prices.get(coin_id, {})
            current_price = price_info.get("usd", 0)
            change_24h = price_info.get("usd_24h_change", 0)

            portfolio_items.append({
                "coin": coin_id,
                "symbol": h["coin"].upper(),
                "allocation_pct": h["allocation_pct"],
                "current_price_usd": current_price,
                "24h_change_pct": round(change_24h, 2) if change_24h else 0,
            })

        # Portfolio-level metrics
        total_alloc = sum(i["allocation_pct"] for i in portfolio_items)
        weighted_change = sum(
            (i["allocation_pct"] / total_alloc) * i["24h_change_pct"]
            for i in portfolio_items
            if total_alloc > 0
        )

        return {
            "title": "📊 Portfolio Summary",
            "generated_at": datetime.now().isoformat(),
            "holdings": portfolio_items,
            "total_allocation_pct": total_alloc,
            "portfolio_24h_change_pct": round(weighted_change, 2),
            "num_assets": len(portfolio_items),
            "top_holding": max(portfolio_items, key=lambda x: x["allocation_pct"])["coin"],
            "status": "success",
        }
    except Exception as e:
        return {"error": f"Portfolio summary failed: {str(e)}"}


# ── Helper: Safe JSON parse ──────────────────────────────────────────────────
def _safe_parse(data_str):
    """Safely parse a JSON string, returning the original string on failure."""
    if isinstance(data_str, dict):
        return data_str
    try:
        return json.loads(data_str)
    except (json.JSONDecodeError, TypeError):
        return {"raw": str(data_str)}
