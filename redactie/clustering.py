"""Gruparea articolelor despre același eveniment: embeddings + clustering, fără agent."""

from collections import defaultdict
from datetime import date, datetime
from zoneinfo import ZoneInfo

import numpy as np
from google import genai
from google.genai import types
from sklearn.cluster import AgglomerativeClustering

from redactie import db, settings

WINDOW_HOURS = 48
DIMENSIONS = 768            # suficient pentru grupare și de 4 ori mai puțin loc decât 3072
BATCH = 100
MIN_SOURCES = 3
DISTANCE_THRESHOLD = 0.12   # ales prin inspecție, vezi lecția 7


def embedding_text(title: str, summary: str, full_text: str | None) -> str:
    body = (full_text or summary or "")[:500]
    # gemini-embedding-2 primește sarcina ca prefix în text.
    return f"task: clustering | query: {title}\n{body}"


def embed_new_articles() -> tuple[int, int]:
    """Calculează vectorii lipsă. Întoarce (câte, tokeni estimați)."""
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT id, title, summary, full_text FROM articles "
            "WHERE embedding IS NULL "
            "AND coalesce(published_at, fetched_at) > now() - make_interval(hours => %s)",
            (WINDOW_HOURS,),
        ).fetchall()
    if not rows:
        return 0, 0

    retry = types.HttpRetryOptions(attempts=4, initial_delay=5, exp_base=2, http_status_codes=[429])
    client = genai.Client(
        api_key=settings.require("GOOGLE_API_KEY"),
        http_options=types.HttpOptions(retry_options=retry),
    )
    characters = 0
    for start in range(0, len(rows), BATCH):
        batch = rows[start:start + BATCH]
        texts = [embedding_text(title, summary, text) for _, title, summary, text in batch]
        characters += sum(map(len, texts))
        response = client.models.embed_content(
            model=settings.require("EMBEDDING_MODEL"),
            # Câte un Content per text; altfel modelul le adună într-un singur vector.
            contents=[types.Content(parts=[types.Part(text=t)]) for t in texts],
            config=types.EmbedContentConfig(output_dimensionality=DIMENSIONS),
        )
        if len(response.embeddings) != len(batch):
            raise RuntimeError("Numărul de vectori nu corespunde numărului de texte.")
        with db.connect() as conn:  # salvăm pe loturi: ce e plătit nu se pierde
            conn.cursor().executemany(
                "UPDATE articles SET embedding = %s WHERE id = %s",
                [(e.values, row[0]) for e, row in zip(response.embeddings, batch)],
            )
    # API-ul de embeddings nu întoarce usage_metadata; aproximăm 4 caractere per token.
    return len(rows), characters // 4


def load_articles() -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT a.id, a.title, a.embedding, s.slug, s.owner_group "
            "FROM articles a JOIN sources s ON s.id = a.source_id "
            "WHERE s.active AND a.embedding IS NOT NULL AND a.full_text IS NOT NULL "
            "AND coalesce(a.published_at, a.fetched_at) > now() - make_interval(hours => %s)",
            (WINDOW_HOURS,),
        ).fetchall()
    keys = ("id", "title", "embedding", "source", "owner")
    return [dict(zip(keys, row)) for row in rows]


def group(articles: list[dict], threshold: float = DISTANCE_THRESHOLD) -> list[list[dict]]:
    """Grupurile cu cel puțin MIN_SOURCES surse, cele mai acoperite primele.

    Fiecare grup păstrează un singur articol per sursă (cel mai apropiat de centru),
    iar primul din listă este cel mai reprezentativ.
    """
    if len(articles) < 2:
        return []
    vectors = np.array([a["embedding"] for a in articles], dtype=float)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    labels = AgglomerativeClustering(
        n_clusters=None, metric="cosine", linkage="average", distance_threshold=threshold
    ).fit_predict(vectors)

    members = defaultdict(list)
    for index, label in enumerate(labels):
        members[label].append(index)

    stories = []
    for indexes in members.values():
        closeness = vectors[indexes] @ vectors[indexes].mean(axis=0)
        chosen = {}
        for position in np.argsort(-closeness):
            article = articles[indexes[position]]
            chosen.setdefault(article["source"], article)
        if len(chosen) >= MIN_SOURCES:
            stories.append((len({a["owner"] for a in chosen.values()}), len(chosen),
                            len(indexes), list(chosen.values())))
    stories.sort(key=lambda s: s[:3], reverse=True)
    return [s[3] for s in stories]


def today() -> date:
    return datetime.now(ZoneInfo("Europe/Bucharest")).date()


def save_stories(groups: list[list[dict]]) -> list[int]:
    """Înlocuiește poveștile de azi, ca o a doua rulare să nu le dubleze."""
    with db.connect() as conn:
        conn.execute("DELETE FROM stories WHERE run_date = %s", (today(),))
        ids = []
        for articles in groups:
            (story_id,) = conn.execute(
                "INSERT INTO stories (run_date, title) VALUES (%s, %s) RETURNING id",
                (today(), articles[0]["title"]),
            ).fetchone()
            conn.cursor().executemany(
                "INSERT INTO story_articles (story_id, article_id) VALUES (%s, %s)",
                [(story_id, a["id"]) for a in articles],
            )
            ids.append(story_id)
    return ids


def run() -> tuple[list[int], int]:
    """Întoarce (id-urile poveștilor, tokenii estimați pentru embeddings)."""
    _, tokens = embed_new_articles()
    return save_stories(group(load_articles())[: settings.max_stories()]), tokens
