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


def image_from_entry(entry) -> str | None:
    """Prima imagine declarată în RSS (media:content, thumbnail, enclosure sau <img> din rezumat)."""
    candidates = [m.get("url") for m in entry.get("media_content", [])
                  if m.get("medium") == "image" or str(m.get("type", "")).startswith("image")
                  or not (m.get("medium") or m.get("type"))]
    candidates += [m.get("url") for m in entry.get("media_thumbnail", [])]
    candidates += [link.get("href") for link in entry.get("links", [])
                   if link.get("rel") == "enclosure" and str(link.get("type", "")).startswith("image")]
    html_parts = [entry.get("summary", "")] + [c.get("value", "") for c in entry.get("content", [])]
    for part in html_parts:
        found = re.search(r'<img[^>]+src=["\']([^"\']+)', part or "")
        if found:
            candidates.append(found.group(1))
    return next((clean_image_url(c) for c in candidates if clean_image_url(c)), None)


def clean_image_url(url: str | None) -> str | None:
    if not url:
        return None
    url = html.unescape(url).strip()
    if url.startswith("//"):
        url = "https:" + url
    # Site-ul rulează pe https: o imagine http ar fi blocată.
    if url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    return url if url.startswith("https://") else None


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
            "image_url": image_from_entry(entry),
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
                # xmax = 0 înseamnă rând nou; la cele vechi doar completăm imaginea lipsă.
                row = conn.execute(
                    "INSERT INTO articles (source_id, url, title, summary, published_at, image_url) "
                    "VALUES (%(source_id)s, %(url)s, %(title)s, %(summary)s, %(published_at)s, %(image_url)s) "
                    "ON CONFLICT (url) DO UPDATE SET image_url = EXCLUDED.image_url "
                    "WHERE articles.image_url IS NULL AND EXCLUDED.image_url IS NOT NULL "
                    "RETURNING (xmax = 0)",
                    article | {"source_id": source_id},
                ).fetchone()
                added += bool(row and row[0])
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
