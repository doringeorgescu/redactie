"""Rulează Reporterul și afișează fiecare eveniment."""

import asyncio
import json
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from redactie import costs, settings
from redactie.agents.reporter.agent import root_agent

FEED = "https://www.digi24.ro/rss"


def short(value, limit: int = 500) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + " […]"


async def main(url: str) -> None:
    sessions = InMemorySessionService()
    await sessions.create_session(app_name="demo", user_id="u1", session_id="s1")
    runner = Runner(app_name="demo", agent=root_agent, session_service=sessions)
    message = types.Content(
        role="user", parts=[types.Part(text=f"Ce e nou în {url}? Ia 3 articole.")]
    )

    total = 0.0
    number = 0
    async for event in runner.run_async(user_id="u1", session_id="s1", new_message=message):
        number += 1
        print(f"\n--- eveniment {number} · autor: {event.author} · final: {event.is_final_response()}")
        for part in (event.content.parts if event.content else []) or []:
            if part.function_call:
                print("APEL UNEALTĂ:", part.function_call.name, short(dict(part.function_call.args)))
            elif part.function_response:
                print("REZULTAT UNEALTĂ:", short(part.function_response.response))
            elif part.text:
                print("TEXT:", short(part.text, 900))
        if event.actions.state_delta:
            print("state_delta:", list(event.actions.state_delta))
        if event.usage_metadata:
            tokens_in, tokens_out = costs.token_counts(event.usage_metadata)
            total += costs.estimate_cost(settings.require("GEMINI_MODEL"), event.usage_metadata)
            print(f"tokeni: {tokens_in} intrare, {tokens_out} ieșire")

    session = await sessions.get_session(app_name="demo", user_id="u1", session_id="s1")
    print("\n=== state final ===")
    print(short(session.state, 900))
    print(f"\nCost estimat: {total:.6f} USD")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else FEED))
