"""Verificări deterministe: un citat care nu apare în articol este eliminat."""

import logging
import re
import unicodedata

log = logging.getLogger(__name__)

# Variante tipografice care nu schimbă textul: sedilă vs. virgulă, ghilimele, liniuțe.
EQUIVALENT = str.maketrans({
    "ş": "ș", "Ş": "Ș", "ţ": "ț", "Ţ": "Ț",
    "„": '"', "”": '"', "“": '"', "«": '"', "»": '"', "’": "'", "‘": "'",
    "–": "-", "—": "-",
})
MIN_QUOTE = 8


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(EQUIVALENT)
    return " ".join(text.split()).casefold()


def quote_in_text(quote: str, text: str) -> bool:
    # Ghilimelele și punctuația de la capete sunt adesea adăugate de model.
    needle = normalize(quote).strip(' "\'.,;:')
    return len(needle) >= MIN_QUOTE and needle in normalize(text)


def resolve_source(source: str, known) -> str | None:
    """Modelul scrie uneori „Nume (slug)” în loc de slug: recuperăm slug-ul real, dacă e neîndoielnic."""
    if source in known:
        return source
    found = {k for k in known if re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", source)}
    return found.pop() if len(found) == 1 else None


def validate_comparison(comparison: dict, texts: dict[str, str]) -> dict:
    """texts: slug sursă -> textul pe care l-a văzut modelul (titlu + articol)."""
    facts = []
    for fact in comparison.get("shared_facts", []):
        resolved = (resolve_source(s, texts) for s in fact["supported_by"])
        supporters = list(dict.fromkeys(s for s in resolved if s))
        if len(supporters) >= 2:
            facts.append({**fact, "supported_by": supporters})
        else:
            log.warning("Fapt eliminat (sub 2 surse reale): %s", fact["fact"])

    divergences = []
    for divergence in comparison.get("divergences", []):
        versions = []
        for version in divergence["versions"]:
            source = resolve_source(version["source"], texts)
            if source and quote_in_text(version["quote"], texts[source]):
                versions.append({**version, "source": source})
            else:
                log.warning("Citat eliminat [%s]: %s", version["source"], version["quote"])
        # O „diferență” cu o singură sursă rămasă nu mai compară nimic.
        if len({v["source"] for v in versions}) >= 2:
            divergences.append({**divergence, "versions": versions})

    omissions = [{**o, "source": resolve_source(o["source"], texts)}
                 for o in comparison.get("omissions", []) if resolve_source(o["source"], texts)]
    return {"shared_facts": facts, "divergences": divergences, "omissions": omissions}


def validate_bs_report(report: dict, texts: dict[str, str], urls: dict[str, str]) -> dict:
    flags = []
    for flag in report.get("flags", []):
        source = resolve_source(flag["source"], texts)
        if source and quote_in_text(flag["quote"], texts[source]):
            # Adresa o luăm din bază, nu de la model.
            flags.append({**flag, "source": source, "url": urls[source]})
        else:
            log.warning("Semnalare eliminată [%s]: %s", flag["source"], flag["quote"])
    return {"flags": flags}
