"""
main.py — CLI + voice input that creates the Agent and calls agent.print_response()
Windows-compatible version: UTF-8 stdout, safe path handling, voice fallback.
Run: python main.py
"""

# ── Windows: force UTF-8 output so Hindi/Marathi text doesn't crash the terminal ──
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from src.nlu.intent_model import predict_intent
from dotenv import load_dotenv
import os
from typing import Optional

load_dotenv()

# Voice helper (whisper). Returns English-translated text for Hindi/Marathi input.
try:
    from src.speech.voice_to_text import listen_and_transcribe
    _HAS_VOICE = True
except Exception:
    listen_and_transcribe = None
    _HAS_VOICE = False

# Try to import Agent, LLM, BrowserConfig
_agent = None
_agent_available = False
try:
    from src.agent.web.browser.config import BrowserConfig
    from src.inference.gemini import ChatGemini
    from src.agent.web import Agent

    _agent_available = True
except Exception as e:
    print("Warning: Could not import Agent/LLM classes. Running in fallback mode.")
    print("Import error:", repr(e))
    _agent_available = False


def create_agent_from_env() -> Optional["Agent"]:
    """
    Create and return an Agent instance using environment variables.
    Returns None if creation fails.
    """
    if not _agent_available:
        return None
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        browser_instance_dir = os.getenv("BROWSER_INSTANCE_DIR") or None
        user_data_dir = os.getenv("USER_DATA_DIR") or None

        if not api_key:
            print("Warning: GOOGLE_API_KEY is not set in .env — LLM may fail.")

        llm = ChatGemini(model="gemini-2.5-flash-lite", api_key=api_key, temperature=0)

        config = BrowserConfig(
            browser=os.getenv("BROWSER", "edge"),
            browser_instance_dir=browser_instance_dir,
            user_data_dir=user_data_dir,
            headless=False,
        )

        agent_instance = Agent(
            config=config,
            llm=llm,
            verbose=True,
            use_vision=True,
            max_iteration=100,
        )
        return agent_instance
    except Exception as e:
        print("Error creating agent from environment:", repr(e))
        return None


def get_user_query_via_cli() -> str:
    """
    Ask the user how they want to provide the query (type or voice).
    Returns the final user_query string.
    """
    print("\nHow do you want to provide the query?")
    print("  1) Type the query")
    print("  2) Use voice (record from mic)")
    print("Press Enter at the first prompt to start voice recording as shortcut.")

    # Windows cmd/PowerShell: input() works fine with UTF-8 stdout set above
    choice = input("Enter 1 or 2, or press Enter for voice: ").strip().lower()

    # Voice path
    if choice == "" or choice in ("2", "voice", "v"):
        if not _HAS_VOICE:
            print("Voice transcription not available. Please type your query.")
            return input("Type your query: ").strip()
        print("Starting voice recording (press Enter to stop). Speak in English/Hindi/Marathi.")
        text = listen_and_transcribe(
            model_name="tiny",
            verbose=True,
            force_language=None,
            translate_after=True,
        )
        return text or ""

    # Typed path
    typed = input("Type your query and press Enter: ").strip()
    return typed


def main():
    global _agent

    if _agent_available:
        _agent = create_agent_from_env()
        if _agent is None:
            print("Agent creation failed — fallback mode active.")

    user_query = get_user_query_via_cli()
    if not user_query:
        print("No query provided. Exiting.")
        sys.exit(0)

    print("\nUser said:", repr(user_query))

    # Run Intent Classifier
    intent, confidence = predict_intent(user_query)
    print(f"Detected Intent: {intent}  (confidence={confidence:.2f})")

    intent_to_prompt = {
        "search_product": f"Search for {user_query}",
        "login": "Log into the account",
        "book_ticket": f"Book ticket: {user_query}",
        "open_dashboard": "Open the dashboard",
        "navigate": f"Navigate: {user_query}",
    }

    refined_query = intent_to_prompt.get(intent, user_query)
    print("Automation Prompt:", repr(refined_query))

    if _agent:
        try:
            print("Running Web Navigation Agent...")
            _agent.print_response(refined_query)
            return
        except Exception as e:
            print("Agent Error:", repr(e))
            print("Falling back to printing query.")

    print("USER QUERY (fallback):", refined_query)


if __name__ == "__main__":
    main()
