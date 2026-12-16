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

from redactie import blindspot, clustering, costs, db, settings, text, validation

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
    return text.visible(article["title"], article["text"])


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


def count_owners() -> int:
    with db.connect() as conn:
        (total,) = conn.execute(
            "SELECT count(DISTINCT owner_group) FROM sources WHERE active"
        ).fetchone()
    return total


async def analyze_story(story_id: int, usage: Usage, sessions: BaseSessionService | None = None,
                        session_id: str | None = None, events: list | None = None) -> dict:
    """Rulează echipa pe o poveste, verifică citatele și salvează cele patru analize."""
    # Import aici: agenții citesc modelul din .env când sunt construiți.
    from redactie.agents.story_team.agent import root_agent

    articles = load_story(story_id)
    state = await run_agent(
        root_agent,
        {
            "articles": articles_block(articles),
            "article_index": "\n".join(
                f"{a['id']} | {a['source']} | {a['url']} | {a['title']}" for a in articles
            ),
            "article_ids": [a["id"] for a in articles],
            "today": clustering.today().isoformat(),
        },
        "Analizează povestea.", usage, sessions, session_id, events,
    )
    texts = {a["source"]: visible_text(a) for a in articles}
    urls = {a["source"]: a["url"] for a in articles}
    results = {
        "comparison": validation.validate_comparison(state["comparison"], texts),
        "bs_report": validation.validate_bs_report(state["bs_report"], texts, urls),
        "summary": state["story_summary"],
        "blindspot": blindspot.coverage(articles, count_owners()),
    }
    for kind, data in results.items():
        save_analysis(story_id, kind, data)
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    total, events = Usage(), []
    output = asyncio.run(analyze_story(int(sys.argv[1]), total, events=events))
    start = events[0].timestamp
    for event in events:
        kinds = [p.function_call.name for p in (event.content.parts if event.content else []) or []
                 if p.function_call]
        print(f"{event.timestamp - start:6.2f}s {event.author:17} {', '.join(kinds)}")
    print(json.dumps({k: v for k, v in output.items() if k != "comparison"},
                     ensure_ascii=False, indent=2))
    print(f"tokeni: {total.input_tokens} intrare, {total.output_tokens} ieșire; "
          f"cost estimat: {total.cost_usd:.5f} USD")
