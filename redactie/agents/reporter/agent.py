"""Reporterul: primul agent, doar pentru învățare."""

import urllib.request

import feedparser
from google.adk.agents import Agent

from redactie.agents import common

USER_AGENT = "Redactia/0.1 (proiect personal, necomercial)"


def read_rss(url: str, max_articles: int) -> dict:
    """Citește un feed RSS și întoarce cele mai recente articole.

    Args:
        url: adresa feed-ului RSS (http sau https).
        max_articles: câte articole să întoarcă, între 1 și 20.

    Returns:
        dict cu "status": "ok" și "articles" (titlu, link, data, rezumat),
        sau "status": "error" și "message".
    """
    # Adresa vine de la model, deci o verificăm: fără file:// sau alte scheme.
    if not url.startswith(("http://", "https://")):
        return {"status": "error", "message": "Adresa trebuie să înceapă cu http:// sau https://."}
    try:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=20) as response:
            feed = feedparser.parse(response.read())
    except Exception as error:  # eroarea ajunge la model ca date, nu oprește agentul
        return {"status": "error", "message": f"Nu am putut citi feed-ul: {error}"}

    if not feed.entries:
        return {"status": "error", "message": "Feed-ul nu conține articole."}

    articles = [
        {
            "title": entry.get("title", ""),
            "link": entry.get("link", ""),
            "published": entry.get("published", ""),
            "summary": entry.get("summary", "")[:300],
        }
        for entry in feed.entries[: max(1, min(max_articles, 20))]
    ]
    return {"status": "ok", "articles": articles}


root_agent = Agent(
    name="reporter",
    model=common.model(),
    generate_content_config=common.generate_config(),
    description="Citește feed-uri RSS și rezumă știrile recente.",
    instruction=(
        "Ești reporter. Când primești adresa unui feed RSS, citește-l cu unealta read_rss "
        "și răspunde în română cu o listă: câte un rând pentru fiecare știre, formulat neutru. "
        "Folosește doar informația întoarsă de unealtă. Dacă unealta întoarce eroare, spune ce s-a întâmplat."
    ),
    tools=[read_rss],
    output_key="report",
)
