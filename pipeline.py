import os
import datetime
from agents import positioning_agent, offer_agent, content_agent, followup_agent


def run_pipeline(idea: str) -> str:
    print("\n🔍 Agent 1 — Positioning: Figuring out your niche and angle...")
    positioning = positioning_agent(idea)
    print(positioning)

    print("\n📦 Agent 2 — Offer: Building your product packages...")
    offer = offer_agent(positioning)
    print(offer)

    print("\n📣 Agent 3 — Content: Creating content angles and lead magnet...")
    content = content_agent(offer)
    print(content)

    print("\n📧 Agent 4 — Follow-Up: Writing your email nurture sequence...")
    followup = followup_agent(content, offer)
    print(followup)

    report = f"""# Revenue Strategy Report
Generated: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
Business Idea: {idea}

---

## 1. Positioning
{positioning}

---

## 2. Offers
{offer}

---

## 3. Content Strategy
{content}

---

## 4. Follow-Up Email Sequence
{followup}
"""

    os.makedirs("outputs", exist_ok=True)
    filename = f"outputs/strategy_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, "w") as f:
        f.write(report)

    print(f"\n✅ Full strategy saved to: {filename}")
    return filename
