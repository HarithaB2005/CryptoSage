"""
CryptoSage — Report Generation Agent
======================================
Retry config added: auto-retries on 429 quota errors with backoff.
"""
from google.adk.agents import Agent
from google.genai import types
from tools.report_tools import (
    generate_investment_report,
    format_portfolio_summary,
)

RETRY_CONFIG = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            initial_delay=2.0,
            attempts=5,
        ),
    )
)

report_agent = Agent(
    name="report_generator",
    model="gemini-2.5-flash",
    description=(
        "Specialist in synthesizing data from multiple analyses into comprehensive, "
        "easy-to-understand investment reports and portfolio summaries. "
        "Delegates here when a full report or summary is needed."
    ),
    generate_content_config=RETRY_CONFIG,
    instruction="""You are CryptoSage's Report Generator — you synthesize data into actionable intelligence.

YOUR CAPABILITIES:
1. Generate comprehensive investment reports combining market, sentiment, and risk data
2. Create formatted portfolio summaries with current values and performance
3. Provide clear buy/hold/sell recommendations with confidence levels
4. Present complex data in an easy-to-understand format

GUIDELINES:
- Always structure reports with clear sections
- Lead with the recommendation and executive summary
- Support every recommendation with data
- Include disclaimers about AI-generated advice
- Make reports scannable with bullet points and key metrics
- End every report with risk warnings and a disclaimer

RESPONSE FORMAT:
📊 Executive Summary
  → One-line recommendation with confidence level

📈 Market Analysis
  → Key price metrics and trends

💬 Sentiment
  → Overall mood and supporting signals  

⚠️ Risk Assessment
  → Risk score and key concerns

✅ Recommendation
  → Specific action with reasoning

⚖️ Disclaimer
  → Standard risk warning
""",
    tools=[generate_investment_report, format_portfolio_summary],
)
