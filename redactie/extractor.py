"""Completează textul complet al articolelor recente (trafilatura)."""

import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit

import trafilatura

from redactie import db, web
from redactie.collector import clean_image_url

WINDOW_HOURS = 48   # aceeași fereastră ca gruparea
PAUSE_SECONDS = 1.0


def extract_text(page: bytes) -> str | None:
    return trafilatura.extract(page, include_comments=False, include_tables=False)


def page_image(page: bytes) -> str | None:
    """Imaginea principală declarată de pagină (og:image)."""
    metadata = trafilatura.extract_metadata(page)
    return clean_image_url(metadata.image) if metadata else None


def _robots(url: str) -> RobotFileParser:
    parts = urlsplit(url)
    rules = RobotFileParser()
    try:
        text = web.fetch(f"{parts.scheme}://{parts.netloc}/robots.txt").decode("utf-8", "ignore")
        rules.parse(text.splitlines())
    except Exception:
        rules.parse([])  # fără robots.txt accesibil, nu există restricții declarate
    return rules


def _extract_source(rows: list[tuple]) -> list[tuple]:
    """Articolele unei surse, pe rând, cu pauză între cereri."""
    rules = _robots(rows[0][1])
    done = []
    for article_id, url in rows:
        if not rules.can_fetch(web.USER_AGENT, url):
            continue
        try:
            page = web.fetch(url)
            text = extract_text(page)
            if text:
                done.append((text, page_image(page), article_id))
        except Exception as error:
            print(f"  nu am putut extrage {url}: {error}")
        time.sleep(PAUSE_SECONDS)
    return done


def extract() -> tuple[int, int]:
    """(câte articole așteptau text, câte l-au primit)."""
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT a.source_id, a.id, a.url FROM articles a JOIN sources s ON s.id = a.source_id "
            "WHERE s.active AND a.full_text IS NULL "
            "AND coalesce(a.published_at, a.fetched_at) > now() - make_interval(hours => %s)",
            (WINDOW_HOURS,),
        ).fetchall()
    by_source = defaultdict(list)
    for source_id, article_id, url in rows:
        by_source[source_id].append((article_id, url))

    filled = 0
    # Sursele merg în paralel, dar fiecare site primește o singură cerere pe rând.
    with ThreadPoolExecutor(max_workers=max(1, len(by_source))) as pool:
        for future in as_completed([pool.submit(_extract_source, r) for r in by_source.values()]):
            done = future.result()
            with db.connect() as conn:
                conn.cursor().executemany(
                    "UPDATE articles SET full_text = %s, "
                    "image_url = coalesce(image_url, %s) WHERE id = %s", done)
            filled += len(done)
    return len(rows), filled


if __name__ == "__main__":
    pending, filled = extract()
    print(f"Articole fără text: {pending}, completate: {filled}")
