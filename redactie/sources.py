"""Încarcă sursele aprobate din config/sources.yaml în baza de date."""

import yaml

from redactie import db, settings

FIELDS = ["slug", "name", "homepage", "rss_url", "lean", "owner", "owner_group", "notes"]


def load_config() -> list[dict]:
    path = settings.ROOT / "config" / "sources.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["sources"]


def sync() -> int:
    """Upsert după slug. Sursele scoase din fișier sunt dezactivate, nu șterse."""
    rows = load_config()
    columns = ", ".join(FIELDS)
    values = ", ".join(f"%({f})s" for f in FIELDS)
    updates = ", ".join(f"{f} = EXCLUDED.{f}" for f in FIELDS if f != "slug")
    with db.connect() as conn:
        for row in rows:
            conn.execute(
                f"INSERT INTO sources ({columns}) VALUES ({values}) "
                f"ON CONFLICT (slug) DO UPDATE SET {updates}, active = true",
                row,
            )
        # Articolele vechi rămân legate de sursă, deci nu ștergem rândul.
        conn.execute(
            "UPDATE sources SET active = false WHERE NOT slug = ANY(%s)",
            ([row["slug"] for row in rows],),
        )
    return len(rows)


if __name__ == "__main__":
    print(f"Surse încărcate: {sync()}")
