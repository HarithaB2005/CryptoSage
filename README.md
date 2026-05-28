# 🧠 CryptoSage v2.0 — AI-Powered Multi-Agent Crypto Intelligence

> Built for **Google Skills Lab — Building AI Agents with ADK**
> Multi-Agent Systems Track | B. Haritha — 23BCE2085

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  🧠 ORCHESTRATOR AGENT                   │
│              (cryptosage_orchestrator)                   │
│        Routes queries · Coordinates agents · Synthesizes│
└──────┬──────────┬──────────┬──────────┬──────────┬──────┘
       │          │          │          │          │
   📊 Market  💬 Sentiment ⚠️ Risk   📋 Report  🐋 Whale
   Analyst    Analyst    Analyst   Generator  Monitor
       │          │          │          │          │
   CoinGecko  RSS Feeds  CoinGecko  Internal  Blockchain
   Free API   (4 sources) Live Vol   Synthesis  + Etherscan
```

**Pattern**: Multi-Agent Delegation (ADK `sub_agents`)
**Framework**: Google Agent Development Kit (ADK)
**LLM**: Gemini 2.0 Flash
**Total Agents**: 6 specialized
**Total Tools**: 15 FunctionTools

---

## ✨ What's Unique

### 1. 🐋 Proactive Whale Alert Monitor (NEW in v2.0)
Every other crypto AI agent is *reactive* — it answers when asked.
CryptoSage is the only system that **proactively monitors** on-chain activity
and **pushes alerts to the user WITHOUT them asking**.

When a whale moves $10M+ of Bitcoin, you get a notification automatically.
This transforms CryptoSage from a chatbot into an **intelligent monitoring system**.

### 2. ⚡ Live ADK Activity Feed
The sidebar shows exactly which agent is running at any moment — making
the multi-agent architecture visible and demonstrable to judges in real time.

### 3. 📰 Real News Headlines
The Sentiment Agent reads actual RSS feeds from CoinDesk, Cointelegraph,
and Decrypt — not fabricated descriptions. Real headlines, real sentiment.

### 4. 📊 Live Volatility Calculation
The Risk Agent calculates volatility from **actual 30-day price history**
via CoinGecko — not static hardcoded numbers from 2023.

### 5. 🌐 Universal Coin Support
Supports any of 10,000+ coins via CoinGecko search API fallback.
Not limited to a hardcoded list of 15 coins.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Google API key
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### 3. Run the web server
```bash
python server.py
# Open http://localhost:8000
```

### 4. Or run in terminal mode
```bash
python main.py
```

---

## 🛠️ All 15 Tools

| Agent | Tool | Data Source |
|-------|------|-------------|
| Market | `get_crypto_price` | CoinGecko (free) |
| Market | `get_price_history` | CoinGecko (free) |
| Market | `get_trending_coins` | CoinGecko (free) |
| Market | `get_market_overview` | CoinGecko (free) |
| Sentiment | `get_fear_greed_index` | Alternative.me (free) |
| Sentiment | `get_crypto_news` | CoinDesk/CT/Decrypt RSS (free) |
| Sentiment | `analyze_market_sentiment` | Composite |
| Risk | `calculate_portfolio_risk` | Live CoinGecko volatility |
| Risk | `get_correlation_matrix` | CoinGecko price history |
| Risk | `suggest_stop_loss` | Live 14-day volatility |
| Whale | `detect_whale_transactions` | Blockchain.info + Etherscan |
| Whale | `get_whale_activity_summary` | Cross-chain composite |
| Whale | `check_whale_alerts` | Proactive monitoring |
| Report | `generate_investment_report` | Internal synthesis |
| Report | `format_portfolio_summary` | Internal synthesis |

**All APIs are FREE — no paid subscriptions required.**

---

## 💬 Example Queries

```
"What's the price of PEPE?"              → Market Agent (universal lookup)
"What are whales doing with Bitcoin?"    → Whale Monitor Agent
"Is the market bullish today?"           → Sentiment Agent (real headlines)
"Analyze my portfolio: 60% BTC, 40% ETH" → Risk Agent (live volatility)
"Full investment analysis of Solana"     → All 5 agents → Report Generator
"Should I buy ETH right now?"           → Market + Sentiment + Risk + Whale → Report
```

---

## 📁 Project Structure

```
cryptosage/
├── agents/
│   ├── orchestrator.py      # Root multi-agent coordinator
│   ├── market_agent.py      # Market data specialist
│   ├── sentiment_agent.py   # News & sentiment specialist
│   ├── risk_agent.py        # Portfolio risk specialist
│   ├── report_agent.py      # Report synthesis specialist
│   └── whale_agent.py       # 🆕 On-chain whale monitoring
├── tools/
│   ├── market_tools.py      # CoinGecko market tools
│   ├── sentiment_tools.py   # Real RSS news + Fear/Greed
│   ├── risk_tools.py        # Live-volatility risk tools
│   └── whale_tools.py       # 🆕 Blockchain monitoring tools
├── frontend/
│   ├── index.html           # Dashboard with whale & activity panels
│   ├── style.css            # Premium dark theme
│   └── app.js               # WebSocket client + live feed
├── server.py                # FastAPI + WebSocket server
├── main.py                  # Terminal mode
└── requirements.txt
```

---

*CryptoSage © 2026 — Built with Google ADK + Gemini 2.0 Flash*
