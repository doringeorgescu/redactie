"""Costul estimat al apelurilor, pe baza config/pricing.yaml."""

import yaml

from redactie import db
from redactie.settings import ROOT


def load_pricing() -> dict:
    return yaml.safe_load((ROOT / "config" / "pricing.yaml").read_text(encoding="utf-8"))


def token_counts(usage) -> tuple[int, int]:
    """(tokeni de intrare, tokeni de ieșire) din usage_metadata."""
    # Câmpurile lipsă vin ca None. Rezultatele uneltelor se plătesc ca intrare,
    # iar "thinking" se plătește ca ieșire.
    def get(name: str) -> int:
        return getattr(usage, name, None) or 0

    return (
        get("prompt_token_count") + get("tool_use_prompt_token_count"),
        get("candidates_token_count") + get("thoughts_token_count"),
    )


def estimate_cost(model: str, usage) -> float:
    # Un model fără preț dă eroare: un cost 0 tăcut ar păcăli garda de buget.
    price = load_pricing()["generation"][model]
    tokens_in, tokens_out = token_counts(usage)
    return (tokens_in * price["input"] + tokens_out * price["output"]) / 1_000_000


def month_cost_usd() -> float:
    """Costul estimat al lunii curente (UTC), din tabelul `runs`."""
    with db.connect() as conn:
        (total,) = conn.execute(
            "SELECT coalesce(sum(est_cost_usd), 0) FROM runs "
            "WHERE started_at >= date_trunc('month', now(), 'UTC')"
        ).fetchone()
    return float(total)
