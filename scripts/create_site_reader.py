"""Creează (sau resetează) rolul doar-citire al site-ului și scrie web/.env.local. Nu afișează secrete."""

import os
import secrets
from urllib.parse import quote, urlsplit, urlunsplit

from psycopg import sql

from redactie import db, settings

ROLE = "site_reader"
TABLES = ["sources", "stories", "story_articles", "analyses", "digests"]
# Pentru `articles` doar coloanele publice: textul complet și vectorii rămân interne (CLAUDE.md §6).
ARTICLE_COLUMNS = ["id", "source_id", "url", "title", "summary", "image_url", "published_at", "fetched_at"]


def main() -> None:
    password = secrets.token_urlsafe(32) + "-Aa1"
    role, secret = sql.Identifier(ROLE), sql.Literal(password)
    with db.connect() as conn:
        exists = conn.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (ROLE,)).fetchone()
        verb = "ALTER" if exists else "CREATE"
        conn.execute(sql.SQL(verb + " ROLE {} LOGIN PASSWORD {}").format(role, secret))
        (database,) = conn.execute("SELECT current_database()").fetchone()
        conn.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(sql.Identifier(database), role))
        conn.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(role))
        for table in TABLES:
            conn.execute(sql.SQL("GRANT SELECT ON {} TO {}").format(sql.Identifier(table), role))
        conn.execute(sql.SQL("REVOKE ALL ON articles FROM {}").format(role))
        conn.execute(sql.SQL("GRANT SELECT ({}) ON articles TO {}").format(
            sql.SQL(", ").join(map(sql.Identifier, ARTICLE_COLUMNS)), role))

    parts = urlsplit(settings.require("DATABASE_URL"))
    netloc = f"{ROLE}:{quote(password)}@{parts.netloc.rsplit('@', 1)[1]}"
    path = settings.ROOT / "web" / ".env.local"
    path.write_text(f"DATABASE_URL={urlunsplit(parts._replace(netloc=netloc))}\n")
    os.chmod(path, 0o600)
    print(f"Rol {ROLE} pregătit; web/.env.local scris.")


if __name__ == "__main__":
    main()
