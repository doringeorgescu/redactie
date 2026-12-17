"""Legătura dintre povești: aceeași poveste, zile diferite.

Alegem embeddings în Postgres, nu MemoryService: potrivirea e o simplă comparație de vectori,
deterministă și gratuită (vectorii există deja), iar MemoryService ar adăuga un apel de model
doar ca să regăsim ceva ce putem calcula direct. Vezi lecția 14.
"""

import numpy as np

from redactie import clustering, db

LOOKBACK_DAYS = 3
# Ales prin inspecție pe date reale, vezi lecția 14.
MIN_SIMILARITY = 0.95


def centroid(vectors: list[list[float]]) -> np.ndarray:
    matrix = np.array(vectors, dtype=float)
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)
    mean = matrix.mean(axis=0)
    return mean / np.linalg.norm(mean)


def best_match(vector: np.ndarray, candidates: dict[int, np.ndarray],
               minimum: float = MIN_SIMILARITY) -> tuple[int, float] | None:
    """Cea mai asemănătoare poveste veche, dacă trece de prag."""
    scored = [(float(vector @ other), story_id) for story_id, other in candidates.items()]
    if not scored:
        return None
    similarity, story_id = max(scored)
    return (story_id, similarity) if similarity >= minimum else None


def load_centroids(where: str, params: tuple) -> dict[int, np.ndarray]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT st.id, a.embedding FROM stories st "
            "JOIN story_articles sa ON sa.story_id = st.id "
            "JOIN articles a ON a.id = sa.article_id "
            f"WHERE a.embedding IS NOT NULL AND {where}", params,
        ).fetchall()
    grouped: dict[int, list] = {}
    for story_id, embedding in rows:
        grouped.setdefault(story_id, []).append(embedding)
    return {story_id: centroid(vectors) for story_id, vectors in grouped.items()}


def link_previous(story_ids: list[int]) -> dict[int, tuple[int, float]]:
    """Setează `previous_story_id` pentru poveștile de azi care continuă una din zilele trecute."""
    today = clustering.today()
    old = load_centroids(
        "st.run_date < %s AND st.run_date >= %s - %s",
        (today, today, LOOKBACK_DAYS),
    )
    new = load_centroids("st.id = ANY(%s)", (story_ids,))
    links = {}
    with db.connect() as conn:
        for story_id, vector in new.items():
            match = best_match(vector, old)
            conn.execute("UPDATE stories SET previous_story_id = %s WHERE id = %s",
                         (match[0] if match else None, story_id))
            if match:
                links[story_id] = match
    return links
