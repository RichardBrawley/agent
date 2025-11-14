import os, sys
from dotenv import load_dotenv
from agent.agent import SpaceXAgent

def main():
    load_dotenv()
    print("🚀 SpaceX Agent — type your question (or 'exit')")
    agent = SpaceXAgent()
    while True:
        try:
            msg = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if msg.lower() in {"exit","quit"}:
            print("Bye!")
            break
        if not msg:
            continue
        try:
            reply = agent.chat(msg)
            print(f"\nAgent: {reply}")
        except Exception as e:
            print(f"[error] {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
