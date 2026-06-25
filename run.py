import os
from dotenv import load_dotenv
from pipeline import run_pipeline

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    print("ERROR: ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    exit(1)

print("=" * 60)
print("  4-AGENT REVENUE STRATEGY SYSTEM")
print("=" * 60)
idea = input("\nDescribe your business idea in 1-2 sentences:\n> ")

if not idea.strip():
    print("No idea entered. Please try again.")
    exit(1)

run_pipeline(idea.strip())
