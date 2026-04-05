"""
Dental Appointment System — powered by LangGraph + Groq
"""

from dotenv import load_dotenv
load_dotenv()

from dental_agent.chat import stream_turn

BANNER = """
╔══════════════════════════════════════════════════════════╗
║         Dental Appointment Management System             ║
║         Powered by LangGraph + Groq Free Tier            ║
╚══════════════════════════════════════════════════════════╝
Examples:
  • Show available slots for an orthodontist
  • Book patient 1000082 with Emily Johnson on 5/10/2026 9:00
  • Cancel appointment for patient 1000082 at 5/10/2026 9:00
  • Reschedule patient 1000082 from 5/10/2026 9:00 to 5/12/2026 10:00
  • What appointments does patient 1000048 have?

Type 'quit' to exit.
"""


def run():
    print(BANNER)
    history = []

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "bye"}:
            print("Goodbye!")
            break

        print("\nAgent: ", end="", flush=True)

        try:
            for chunk in stream_turn(history, user_input):
                print(chunk, end="", flush=True)
        except Exception as exc:
            print(f"\nError: {exc}")
            continue

        print()


if __name__ == "__main__":
    run()
