"""Analiza unei povești: pregătește datele, rulează agenții, verifică și salvează."""

import asyncio
import json
import logging
import sys
from dataclasses import dataclass

from google.adk.agents import BaseAgent
from google.adk.runners import Runner
from google.adk.sessions import BaseSessionService, InMemorySessionService
from google.genai import types
from psycopg.types.json import Jsonb

from redactie import costs, db, settings, validation

MAX_CHARS = 6000
APP_NAME = "redactie"


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0

    def add(self, metadata) -> None:
        tokens_in, tokens_out = costs.token_counts(metadata)
        self.input_tokens += tokens_in
        self.output_tokens += tokens_out
        self.cost_usd += costs.estimate_cost(settings.require("GEMINI_MODEL"), metadata)


def load_story(story_id: int) -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT a.id, s.slug, s.owner_group, a.url, a.title, a.full_text "
            "FROM story_articles sa JOIN articles a ON a.id = sa.article_id "
            "JOIN sources s ON s.id = a.source_id WHERE sa.story_id = %s ORDER BY s.slug",
            (story_id,),
        ).fetchall()
    keys = ("id", "source", "owner", "url", "title", "text")
    return [dict(zip(keys, row)) for row in rows]


def visible_text(article: dict) -> str:
    """Exact ce vede modelul, deci și textul în care căutăm citatele."""
    return f"{article['title']}\n{(article['text'] or '')[:MAX_CHARS]}"


def articles_block(articles: list[dict]) -> str:
    return "\n\n".join(
        f'<articol sursa="{a["source"]}" id="{a["id"]}">\n{visible_text(a)}\n</articol>'
        for a in articles
    )


async def run_agent(agent: BaseAgent, state: dict, message: str, usage: Usage,
                    sessions: BaseSessionService | None = None,
                    session_id: str | None = None, events: list | None = None) -> dict:
    """Sesiune nouă cu datele în state; întoarce state-ul de la final."""
    sessions = sessions or InMemorySessionService()
    session = await sessions.create_session(
        app_name=APP_NAME, user_id="redactie", session_id=session_id, state=state
    )
    runner = Runner(app_name=APP_NAME, agent=agent, session_service=sessions)
    content = types.Content(role="user", parts=[types.Part(text=message)])
    async for event in runner.run_async(
        user_id="redactie", session_id=session.id, new_message=content
    ):
        if event.usage_metadata:
            usage.add(event.usage_metadata)
        if events is not None:
            events.append(event)
    final = await sessions.get_session(
        app_name=APP_NAME, user_id="redactie", session_id=session.id
    )
    return final.state


def save_analysis(story_id: int, kind: str, data: dict) -> None:
    with db.connect() as conn:
        conn.execute("DELETE FROM analyses WHERE story_id = %s AND kind = %s", (story_id, kind))
        conn.execute(
            "INSERT INTO analyses (story_id, kind, data) VALUES (%s, %s, %s)",
            (story_id, kind, Jsonb(data)),
        )


async def compare_story(story_id: int, usage: Usage) -> dict:
    # Import aici: agentul citește modelul din .env când e construit.
    from redactie.agents.comparator.agent import root_agent

    articles = load_story(story_id)
    state = await run_agent(
        root_agent, {"articles": articles_block(articles)}, "Compară articolele.", usage
    )
    result = validation.validate_comparison(
        state["comparison"], {a["source"]: visible_text(a) for a in articles}
    )
    save_analysis(story_id, "comparison", result)
    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    total = Usage()
    output = asyncio.run(compare_story(int(sys.argv[1]), total))
    print(json.dumps(output, ensure_ascii=False, indent=2))
    print(f"tokeni: {total.input_tokens} intrare, {total.output_tokens} ieșire; "
          f"cost estimat: {total.cost_usd:.5f} USD")
