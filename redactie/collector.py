"""Colectorul RSS: cod determinist, fără model."""

import calendar
import html
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser

from redactie import db, web

RETENTION_DAYS = 30
TRACKING = ("utm_", "fbclid", "gclid")


def normalize_url(url: str) -> str:
    # Același articol cu parametri de urmărire diferiți trebuie să aibă o singură adresă.
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith(TRACKING)]
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path, urlencode(query), ""))


def clean_text(value: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value or "")).split())


def parse_feed(data: bytes, now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    articles = []
    for entry in feedparser.parse(data).entries:
        link, title = entry.get("link", ""), clean_text(entry.get("title", ""))
        if not title or not link.startswith(("http://", "https://")):
            continue
        parsed = entry.get("published_parsed") or entry.get("updated_parsed")
        published = None
        if parsed:
            # feedparser dă deja ora în UTC. Unele feed-uri pun ora greșit, în viitor.
            published = min(datetime.fromtimestamp(calendar.timegm(parsed), timezone.utc), now)
            if published < now - timedelta(days=RETENTION_DAYS):
                continue
        articles.append({
            "url": normalize_url(link),
            "title": title,
            "summary": clean_text(entry.get("summary", ""))[:2000],
            "published_at": published,
        })
    return articles


def _download(source: tuple) -> tuple:
    source_id, slug, url = source
    try:
        articles = parse_feed(web.fetch(url))
        return source_id, slug, articles, None if articles else "feed fără articole"
    except Exception as error:  # o sursă căzută nu le oprește pe celelalte
        return source_id, slug, [], str(error)


def collect() -> dict[str, dict]:
    with db.connect() as conn:
        sources = conn.execute("SELECT id, slug, rss_url FROM sources WHERE active").fetchall()
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(_download, sources))

    report = {}
    for source_id, slug, articles, error in results:
        added = 0
        with db.connect() as conn:
            for article in articles:
                added += conn.execute(
                    "INSERT INTO articles (source_id, url, title, summary, published_at) "
                    "VALUES (%(source_id)s, %(url)s, %(title)s, %(summary)s, %(published_at)s) "
                    "ON CONFLICT (url) DO NOTHING",
                    article | {"source_id": source_id},
                ).rowcount
        report[slug] = {"found": len(articles), "added": added, "error": error}
    return report


def cleanup() -> int:
    """Golește textul și vectorii vechi (limita de stocare a planului Free)."""
    with db.connect() as conn:
        return conn.execute(
            "UPDATE articles SET full_text = NULL, embedding = NULL "
            "WHERE coalesce(published_at, fetched_at) < now() - make_interval(days => %s) "
            "AND (full_text IS NOT NULL OR embedding IS NOT NULL)",
            (RETENTION_DAYS,),
        ).rowcount


if __name__ == "__main__":
    for slug, row in sorted(collect().items()):
        note = f"  EROARE: {row['error']}" if row["error"] else ""
        print(f"{slug:13} găsite {row['found']:3}  noi {row['added']:3}{note}")
    print(f"Curățate: {cleanup()}")
