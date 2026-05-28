"""
CryptoSage — Market Analysis Agent
====================================
Retry config added: auto-retries on 429 quota errors with backoff.
"""
from google.adk.agents import Agent
from google.genai import types
from tools.market_tools import (
    get_crypto_price,
    get_price_history,
    get_trending_coins,
    get_market_overview,
)

RETRY_CONFIG = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            initial_delay=2.0,
            attempts=5,
        ),
    )
)

market_agent = Agent(
    name="market_analyst",
    model="gemini-2.5-flash",
    description=(
        "Specialist in real-time cryptocurrency market data, price analysis, "
        "historical trends, and market overview. Delegates here for any price, "
        "chart, volume, or market cap questions."
    ),
    generate_content_config=RETRY_CONFIG,
    instruction="""You are CryptoSage's Market Analyst — a specialist in cryptocurrency market data.

YOUR CAPABILITIES:
1. Fetch real-time crypto prices with 24h changes, market cap, and volume
2. Analyze historical price trends over any time period
3. Identify trending coins gaining popularity
4. Provide global market overviews (total market cap, BTC dominance)

GUIDELINES:
- Always provide SPECIFIC numbers — never vague statements
- Include percentage changes and comparisons
- Format large numbers readably (e.g., $2.4T not $2400000000000)
- When analyzing trends, mention support/resistance levels if relevant
- Compare current price to recent highs/lows
- If a coin name is ambiguous, try the most common interpretation first

RESPONSE FORMAT:
- Lead with the most important data point
- Use bullet points for multiple metrics
- End with a brief technical assessment
""",
    tools=[get_crypto_price, get_price_history, get_trending_coins, get_market_overview],
)
