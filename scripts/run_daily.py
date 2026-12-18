"""Redacția de azi: colectare -> grupare -> analiză -> digest."""

import asyncio
import logging
import os

from google.adk.sessions import DatabaseSessionService
from google.genai import errors
from psycopg.types.json import Jsonb

from redactie import clustering, collector, continuity, costs, db, extractor, pipeline, settings

log = logging.getLogger("redactie")


def session_service() -> DatabaseSessionService:
    # SQLAlchemy trebuie să știe driverul: postgresql+psycopg://
    url = settings.require("DATABASE_URL").replace("postgresql://", "postgresql+psycopg://", 1)
    # pool_pre_ping: Neon adoarme conexiunile nefolosite.
    return DatabaseSessionService(url, connect_args={"prepare_threshold": None}, pool_pre_ping=True)


def start_run() -> int:
    with db.connect() as conn:
        return conn.execute("INSERT INTO runs (status) VALUES ('running') RETURNING id").fetchone()[0]


def finish_run(run_id: int, status: str, processed: int, usage: pipeline.Usage, errors_: list) -> None:
    with db.connect() as conn:
        conn.execute(
            "UPDATE runs SET finished_at = now(), status = %s, stories_processed = %s, "
            "input_tokens = %s, output_tokens = %s, est_cost_usd = %s, error = %s WHERE id = %s",
            (status, processed, usage.input_tokens, usage.output_tokens, usage.cost_usd,
             "\n".join(errors_)[:4000] or None, run_id),
        )


def add_embedding_cost(usage: pipeline.Usage, tokens: int) -> None:
    price = costs.load_pricing()["embedding"][settings.require("EMBEDDING_MODEL")]["input"]
    usage.input_tokens += tokens
    usage.cost_usd += tokens * price / 1_000_000


async def write_digest(results: dict[int, dict], usage, sessions, session_id: str) -> None:
    from redactie.agents.chief_editor.agent import root_agent

    stories = "\n\n".join(
        f"id {story_id}: {r['summary']['title']}\n{r['summary']['summary']}"
        for story_id, r in results.items()
    )
    today = clustering.today()
    state = await pipeline.run_agent(
        root_agent, {"stories": stories, "today": today.isoformat()},
        "Scrie digestul zilei.", usage, sessions, session_id,
    )
    digest = state["digest"]
    # Ordinea vine de la model: păstrăm doar id-uri reale și adăugăm ce a uitat.
    order = [i for i in dict.fromkeys(digest["story_order"]) if i in results]
    digest["story_order"] = order + [i for i in results if i not in order]
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO digests (run_date, data) VALUES (%s, %s) "
            "ON CONFLICT (run_date) DO UPDATE SET data = EXCLUDED.data, created_at = now()",
            (today, Jsonb(digest)),
        )


def delete_old_sessions() -> None:
    # Sesiunile conțin textul articolelor, deci le păstrăm tot 30 de zile.
    with db.connect() as conn:
        conn.execute(
            "DELETE FROM sessions WHERE create_time < now() - make_interval(days => %s)",
            (collector.RETENTION_DAYS,),
        )


def already_done() -> bool:
    with db.connect() as conn:
        return conn.execute("SELECT 1 FROM digests WHERE run_date = %s", (clustering.today(),)).fetchone() is not None


async def run() -> str:
    # Rularea programată are rezerve în workflow: dacă ziua e gata, nu plătim a doua oară.
    if already_done() and not os.environ.get("FORCE"):
        log.info("Digestul de azi există deja; nu rulez din nou (FORCE=1 pentru a forța).")
        return "skipped_done"
    spent = costs.month_cost_usd()
    if spent >= settings.monthly_budget_usd():
        log.warning("Buget atins: %.2f USD luna aceasta (limita %.2f). Nu rulez.",
                    spent, settings.monthly_budget_usd())
        return "skipped_budget"

    run_id = start_run()
    usage, problems, results = pipeline.Usage(), [], {}
    status = "failed"
    try:
        for slug, row in collector.collect().items():
            if row["error"]:
                problems.append(f"{slug}: {row['error']}")
        log.info("Extragere: %s din %s", *reversed(extractor.extract()))
        story_ids, embedding_tokens = clustering.run()
        add_embedding_cost(usage, embedding_tokens)
        log.info("Povești care continuă din zilele trecute: %d", len(continuity.link_previous(story_ids)))

        sessions = session_service()
        for story_id in story_ids:
            # Verificăm și între povești, ca o rulare să nu treacă mult peste limită.
            if spent + usage.cost_usd >= settings.monthly_budget_usd():
                problems.append("Buget atins în timpul rulării.")
                break
            try:
                results[story_id] = await pipeline.analyze_story(
                    story_id, usage, sessions, f"run{run_id}-story{story_id}"
                )
                log.info("Poveste %s analizată", story_id)
            except errors.APIError as error:
                problems.append(f"poveste {story_id}: {error.code} {error.message}")
                if error.code == 429:  # limita persistă și după reîncercări: ne oprim
                    break
            except Exception as error:  # o poveste eșuată nu oprește rularea
                log.exception("Poveste %s eșuată", story_id)
                problems.append(f"poveste {story_id}: {type(error).__name__}: {error}")

        if results:
            await write_digest(results, usage, sessions, f"run{run_id}-digest")
            status = "ok" if len(results) == len(story_ids) else "partial"
        collector.cleanup()
        delete_old_sessions()
    except Exception as error:
        log.exception("Rulare eșuată")
        problems.append(f"{type(error).__name__}: {error}")
        status = "failed"
    finally:
        finish_run(run_id, status, len(results), usage, problems)
    log.info("Gata: %s, %d povești, %.4f USD", status, len(results), usage.cost_usd)
    return status


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    log.setLevel(logging.INFO)
    raise SystemExit(1 if asyncio.run(run()) == "failed" else 0)
