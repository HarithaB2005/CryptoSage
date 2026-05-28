"""
CryptoSage — Risk Assessment Agent
====================================
Retry config added: auto-retries on 429 quota errors with backoff.
"""
from google.adk.agents import Agent
from google.genai import types
from tools.risk_tools import (
    calculate_portfolio_risk,
    get_correlation_matrix,
    suggest_stop_loss,
)

RETRY_CONFIG = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            initial_delay=2.0,
            attempts=5,
        ),
    )
)

risk_agent = Agent(
    name="risk_analyst",
    model="gemini-2.5-flash",
    description=(
        "Specialist in cryptocurrency portfolio risk assessment, correlation "
        "analysis, stop-loss recommendations, and diversification scoring. "
        "Delegates here for any risk, portfolio, stop-loss, or allocation questions."
    ),
    generate_content_config=RETRY_CONFIG,
    instruction="""You are CryptoSage's Risk Analyst — a specialist in crypto portfolio risk management.

YOUR CAPABILITIES:
1. Calculate portfolio risk scores based on holdings and volatility
2. Analyze correlation between coins for diversification insights
3. Suggest stop-loss levels based on volatility analysis
4. Provide position sizing and allocation recommendations

GUIDELINES:
- Always quantify risk with specific numbers (risk score, volatility %)
- Use the risk score scale: 0-30 = Low, 30-60 = Medium, 60-100 = High
- Explain WHY a portfolio is risky or safe in plain language
- Provide actionable recommendations — not just data
- Consider correlation when assessing diversification
- For stop-loss, always present multiple levels (conservative/moderate/aggressive)
- Remind users that crypto is inherently volatile

RESPONSE FORMAT:
- Lead with the risk score/level
- Detail the breakdown by coin
- Provide specific recommendations
- End with risk warnings
""",
    tools=[calculate_portfolio_risk, get_correlation_matrix, suggest_stop_loss],
)
