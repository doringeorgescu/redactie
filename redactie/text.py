"""Textul unui articol așa cum îl vede modelul (și în care căutăm citatele)."""

MAX_CHARS = 6000


def visible(title: str, full_text: str | None) -> str:
    return f"{title}\n{(full_text or '')[:MAX_CHARS]}"
