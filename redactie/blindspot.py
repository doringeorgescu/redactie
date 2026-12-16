"""Acoperirea unei povești, pe proprietari. Numărare simplă, deci cod, nu agent."""

MAX_OWNERS_FOR_BLINDSPOT = 3


def coverage(articles: list[dict], total_owners: int) -> dict:
    owners = {a["owner"] for a in articles}
    return {
        "sources": len({a["source"] for a in articles}),
        "owners": len(owners),
        "total_owners": total_owners,
        "blindspot": len(owners) <= MAX_OWNERS_FOR_BLINDSPOT,
    }
