import anthropic

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-6"


def run_agent(system_prompt: str, user_message: str) -> str:
    """Send a message to Claude and return the response text."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text


def positioning_agent(idea: str) -> str:
    system = (
        "You are a sharp brand strategist. Your job is to take a raw business idea "
        "and define: (1) the exact niche, (2) the target customer in one sentence, "
        "(3) the unique angle that makes this stand out from competitors. "
        "Be specific and direct. No fluff."
    )
    return run_agent(system, f"Business idea: {idea}")


def offer_agent(positioning: str) -> str:
    system = (
        "You are an offer architect. Based on the positioning given to you, "
        "create 3 product or service packages: a starter offer, a core offer, and a premium offer. "
        "For each, give: the name, what's included, who it's for, and the price range. "
        "Make them feel irresistible and clearly different from each other."
    )
    return run_agent(system, f"Positioning:\n{positioning}")


def content_agent(offer: str) -> str:
    system = (
        "You are a content strategist. Based on the offers given to you, "
        "generate: (1) 5 content angles the business can post about to attract leads, "
        "(2) one lead magnet idea — a free resource that gets people onto their email list. "
        "Keep it practical and tied directly to the offers."
    )
    return run_agent(system, f"Offers:\n{offer}")


def followup_agent(content: str, offer: str) -> str:
    system = (
        "You are an email strategist who closes sales. "
        "Write a 3-email nurture sequence for someone who downloaded the lead magnet. "
        "Email 1: Deliver value and build trust. "
        "Email 2: Address the biggest objection and introduce the starter offer. "
        "Email 3: Create urgency and pitch the core offer. "
        "Each email needs: subject line, body (short and punchy), and a clear call to action."
    )
    return run_agent(system, f"Offers:\n{offer}\n\nContent angles:\n{content}")
