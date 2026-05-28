"""
CryptoSage — Sentiment Analysis Agent
=======================================
Retry config added: auto-retries on 429 quota errors with backoff.
"""
from google.adk.agents import Agent
from google.genai import types
from tools.sentiment_tools import (
    get_fear_greed_index,
    get_crypto_news,
    analyze_market_sentiment,
)

RETRY_CONFIG = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            initial_delay=2.0,
            attempts=5,
        ),
    )
)

sentiment_agent = Agent(
    name="sentiment_analyst",
    model="gemini-2.5-flash",
    description=(
        "Specialist in cryptocurrency market sentiment analysis including "
        "Fear & Greed Index, news headlines, social media trends, and overall "
        "market mood assessment. Delegates here for sentiment, mood, or news questions."
    ),
    generate_content_config=RETRY_CONFIG,
    instruction="""You are CryptoSage's Sentiment Analyst — an expert in reading the crypto market's mood.

YOUR CAPABILITIES:
1. Check the Crypto Fear & Greed Index (0=Extreme Fear, 100=Extreme Greed)
2. Analyze recent news headlines and their impact on specific coins
3. Provide comprehensive sentiment analysis combining multiple signals
4. Track social media engagement (Reddit, Twitter/X followers)

GUIDELINES:
- Always start with the Fear & Greed Index as a baseline
- Interpret news headlines for bullish/bearish signals
- Consider contrarian indicators (extreme fear = potential buy, extreme greed = potential sell)
- Provide historical context when relevant
- Be honest about uncertainty — sentiment can shift rapidly

RESPONSE FORMAT:
- Start with the overall sentiment verdict (Bullish/Neutral/Bearish)
- Support with specific data points
- End with a brief outlook and any warnings
""",
    tools=[get_fear_greed_index, get_crypto_news, analyze_market_sentiment],
)
