"""
CryptoSage — FastAPI + WebSocket Server (UPGRADED)
===================================================
Fix 5: ADK Activity Feed — live agent status visible in the UI
+ Proactive Whale Alert push notifications via WebSocket
"""
import asyncio
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agents.orchestrator import orchestrator


# ── App Setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="CryptoSage API",
    description="AI-Powered Multi-Agent Crypto Intelligence",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_service = InMemorySessionService()
runner = Runner(
    agent=orchestrator,
    app_name="CryptoSage",
    session_service=session_service,
)

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")

# Track all active WebSocket connections for whale push notifications
active_connections: list[WebSocket] = []


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
async def serve_frontend():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({"error": "Frontend not found"}, status_code=404)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app": "CryptoSage",
        "version": "2.0.0",
        "agents": [
            "orchestrator", "market_analyst", "sentiment_analyst",
            "risk_analyst", "report_generator", "whale_alert_monitor"
        ],
        "timestamp": datetime.now().isoformat(),
    }


@app.post("/api/chat")
async def chat_endpoint(request: dict):
    """REST endpoint for chat queries."""
    try:
        message = request.get("message", "").strip()
        user_id = request.get("user_id", "web_user")
        session_id = request.get("session_id")

        if not message:
            return JSONResponse({"error": "Empty message"}, status_code=400)

        if not session_id:
            session = await session_service.create_session(
                app_name="CryptoSage", user_id=user_id,
            )
            session_id = session.id

        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=message)],
        )

        final_response = ""
        agent_name = "orchestrator"
        async for event in runner.run_async(
            user_id=user_id, session_id=session_id, new_message=content,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            final_response += part.text
                if hasattr(event, 'author') and event.author:
                    agent_name = event.author

        return {
            "response": final_response,
            "agent": agent_name,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        return JSONResponse(
            {"error": str(e), "hint": "Make sure GOOGLE_API_KEY is set"},
            status_code=500,
        )


# ── WebSocket ─────────────────────────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint with:
    - Real-time streaming agent responses
    - Fix 5: Live ADK Activity Feed (which agent is running, when)
    - Proactive whale alert push notifications
    """
    await websocket.accept()
    active_connections.append(websocket)
    user_id = "ws_user"
    session_id = None

    try:
        session = await session_service.create_session(
            app_name="CryptoSage", user_id=user_id,
        )
        session_id = session.id

        await websocket.send_json({
            "type": "connected",
            "session_id": session_id,
            "message": "Connected to CryptoSage! Ask me anything about crypto.",
            "agents": [
                "orchestrator", "market_analyst", "sentiment_analyst",
                "risk_analyst", "report_generator", "whale_alert_monitor"
            ],
        })

        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
            except json.JSONDecodeError:
                msg = {"type": "query", "message": data}

            user_message = msg.get("message", "").strip()
            if not user_message:
                continue

            # ── Fix 5: ADK Activity Feed ──────────────────────────────────
            # Broadcast: orchestrator is starting
            await websocket.send_json({
                "type": "agent_start",
                "agent": "cryptosage_orchestrator",
                "display_name": "🧠 Orchestrator",
                "action": "Analyzing your query...",
                "timestamp": datetime.now().isoformat(),
            })

            content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)],
            )

            full_response = ""
            current_agent = "cryptosage_orchestrator"
            agents_used = set()

            async for event in runner.run_async(
                user_id=user_id, session_id=session_id, new_message=content,
            ):
                # Track agent transitions — broadcast each one
                if hasattr(event, 'author') and event.author:
                    new_agent = event.author
                    if new_agent != current_agent:
                        current_agent = new_agent
                        agents_used.add(new_agent)

                        # Broadcast live agent switch to the UI
                        await websocket.send_json({
                            "type": "agent_active",
                            "agent": current_agent,
                            "display_name": _agent_display_name(current_agent),
                            "action": _agent_action(current_agent, user_message),
                            "timestamp": datetime.now().isoformat(),
                        })

                if event.is_final_response():
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                full_response += part.text

            # Send complete response
            await websocket.send_json({
                "type": "response",
                "agent": current_agent,
                "display_name": _agent_display_name(current_agent),
                "message": full_response,
                "agents_used": list(agents_used),
                "timestamp": datetime.now().isoformat(),
            })

            # Broadcast: all agents idle
            await websocket.send_json({
                "type": "agents_idle",
                "agents_used": list(agents_used),
                "timestamp": datetime.now().isoformat(),
            })

    except WebSocketDisconnect:
        print(f"[WS] Client disconnected (session: {session_id})")
    except Exception as e:
        print(f"[WS] Error: {str(e)}")
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)


# ── Proactive Whale Alert Broadcast ──────────────────────────────────────────
async def broadcast_whale_alert(alert_data: dict):
    """Push whale alerts to ALL connected clients — proactive, unsolicited."""
    if not active_connections:
        return
    message = {
        "type": "whale_alert_push",
        "alert": alert_data,
        "timestamp": datetime.now().isoformat(),
    }
    disconnected = []
    for ws in active_connections:
        try:
            await ws.send_json(message)
        except Exception:
            disconnected.append(ws)
    for ws in disconnected:
        active_connections.remove(ws)


# ── Background Whale Monitor (Proactive) ─────────────────────────────────────
async def whale_monitor_background():
    """
    Background task: checks for whale activity every 5 minutes.
    If significant whales detected, pushes alert to all connected users
    WITHOUT them having to ask — this is the proactive differentiator.
    """
    await asyncio.sleep(30)  # Wait for startup
    while True:
        try:
            if active_connections:
                from tools.whale_tools import check_whale_alerts
                btc_alert = check_whale_alerts("bitcoin")
                if btc_alert.get("alert_triggered") and \
                   btc_alert.get("total_volume_usd", 0) > 10_000_000:
                    await broadcast_whale_alert({
                        "coin": "bitcoin",
                        "severity": btc_alert.get("severity", "MEDIUM"),
                        "signal": btc_alert.get("signal"),
                        "total_volume_usd": btc_alert.get("total_volume_usd"),
                        "alert_message": btc_alert.get("alert_message"),
                        "recommendation": btc_alert.get("recommendation"),
                        "proactive": True,
                    })
        except Exception as e:
            print(f"[WhaleMonitor] Error: {e}")
        await asyncio.sleep(300)  # Check every 5 minutes


@app.on_event("startup")
async def startup_event():
    """Start background whale monitor on app launch."""
    asyncio.create_task(whale_monitor_background())
    print("🐋 Whale Monitor: background task started")


# ── ADK Activity Feed Helpers ─────────────────────────────────────────────────
def _agent_display_name(agent_name: str) -> str:
    names = {
        "cryptosage_orchestrator": "🧠 Orchestrator",
        "market_analyst": "📊 Market Analyst",
        "sentiment_analyst": "💬 Sentiment Analyst",
        "risk_analyst": "⚠️ Risk Analyst",
        "report_generator": "📋 Report Generator",
        "whale_alert_monitor": "🐋 Whale Monitor",
    }
    return names.get(agent_name, f"🤖 {agent_name}")


def _agent_action(agent_name: str, query: str) -> str:
    actions = {
        "cryptosage_orchestrator": "Routing query to specialists...",
        "market_analyst": "Fetching live market data from CoinGecko...",
        "sentiment_analyst": "Reading news headlines & Fear/Greed Index...",
        "risk_analyst": "Calculating live volatility & portfolio risk...",
        "report_generator": "Synthesizing analysis into report...",
        "whale_alert_monitor": "Scanning blockchain for large transactions...",
    }
    return actions.get(agent_name, "Processing...")


# ── Mount Static Files ────────────────────────────────────────────────────────
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🧠 CryptoSage v2.0 starting...")
    print(f"📂 Frontend: {FRONTEND_DIR}")
    print(f"🐋 Whale Monitor: enabled (proactive alerts)")
    print(f"⚡ ADK Activity Feed: enabled")
    print(f"🌐 Open: http://localhost:8000\n")
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
