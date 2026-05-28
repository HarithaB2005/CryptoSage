"""
CryptoSage — Main Entry Point
===============================
Runs the CryptoSage multi-agent system in interactive terminal mode.
Uses Google ADK Runner with InMemorySessionService.
"""
import asyncio
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agents.orchestrator import orchestrator


# ── Constants ─────────────────────────────────────────────────────────────────
APP_NAME    = "CryptoSage"
USER_ID     = "user_1"
SESSION_ID  = "session_main"


# ── Banner ────────────────────────────────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   🧠  C R Y P T O S A G E                                       ║
║   ─────────────────────────────────────────────                  ║
║   AI-Powered Multi-Agent Crypto Intelligence                     ║
║                                                                  ║
║   Agents: 📊 Market │ 💬 Sentiment │ ⚠️ Risk │ 📋 Report        ║
║                                                                  ║
║   Type your crypto question, or 'quit' to exit.                  ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""


# ── Main Loop ─────────────────────────────────────────────────────────────────
async def main():
    """Interactive terminal loop for CryptoSage."""
    
    # Initialize ADK session service and runner
    session_service = InMemorySessionService()
    runner = Runner(
        agent=orchestrator,
        app_name=APP_NAME,
        session_service=session_service,
    )

    # Create a session
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
    )
    session_id = session.id

    print(BANNER)
    print(f"  Session ID: {session_id}")
    print(f"  Model: gemini-2.5-flash")
    print(f"  ─────────────────────────────────────────────\n")

    while True:
        try:
            # Get user input
            user_input = input("  🧑 You: ").strip()
            
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("\n  👋 Goodbye! Stay crypto-savvy.\n")
                break

            print(f"\n  ⏳ Consulting agents...\n")

            # Create user message content
            content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_input)],
            )

            # Run the orchestrator agent
            final_response = ""
            async for event in runner.run_async(
                user_id=USER_ID,
                session_id=session_id,
                new_message=content,
            ):
                # Collect the final response from events
                if event.is_final_response():
                    if not event.content or not event.content.parts:
                        continue
                    for part in event.content.parts:
                        if part.text:
                            final_response += part.text

            # Display response
            if final_response:
                print(f"  🧠 CryptoSage:\n")
                # Indent each line for clean formatting
                for line in final_response.split("\n"):
                    print(f"     {line}")
                print(f"\n  {'─' * 55}\n")
            else:
                print("  ⚠️ No response received. Please try again.\n")

        except KeyboardInterrupt:
            print("\n\n  👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n  ❌ Error: {str(e)}\n")
            print(f"  💡 Make sure GOOGLE_API_KEY is set in your .env file.\n")


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    asyncio.run(main())
