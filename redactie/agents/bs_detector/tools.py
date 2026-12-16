from google.adk.tools import ToolContext

from redactie import db, text

MAX_CALLS = 5


def get_article_text(article_id: int, tool_context: ToolContext) -> dict:
    """Citește textul unui articol din povestea analizată.

    Args:
        article_id: id-ul articolului, din lista primită.

    Returns:
        dict cu "status": "ok", "source", "url" și "text",
        sau "status": "error" și "message".
    """
    # temp: = valabil doar pe durata acestei rulări, nu se salvează în sesiune.
    calls = tool_context.state.get("temp:tool_calls", 0)
    if calls >= MAX_CALLS:
        return {"status": "error",
                "message": f"Limita de {MAX_CALLS} apeluri a fost atinsă. Scrie concluziile cu ce ai citit."}
    tool_context.state["temp:tool_calls"] = calls + 1

    if article_id not in tool_context.state.get("article_ids", []):
        return {"status": "error", "message": "Articolul nu face parte din această poveste."}
    with db.connect() as conn:
        row = conn.execute(
            "SELECT s.slug, a.url, a.title, a.full_text FROM articles a "
            "JOIN sources s ON s.id = a.source_id WHERE a.id = %s",
            (article_id,),
        ).fetchone()
    if row is None:
        return {"status": "error", "message": "Articol inexistent."}
    slug, url, title, full_text = row
    return {"status": "ok", "source": slug, "url": url, "text": text.visible(title, full_text)}
