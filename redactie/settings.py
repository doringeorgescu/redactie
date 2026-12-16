"""Setările proiectului, citite doar din variabile de mediu."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent

# Variabilele deja setate (ex. în GitHub Actions) au prioritate față de fișierul .env.
load_dotenv(ROOT / ".env")


class SettingsError(RuntimeError):
    """Lipsește o setare sau are o valoare greșită."""


def require(name: str) -> str:
    # Verificăm la cerere, nu la import: colectorul nu are nevoie de cheia Gemini.
    value = os.getenv(name, "").strip()
    if not value:
        # Mesajul conține doar numele, niciodată valoarea.
        raise SettingsError(f"Lipsește {name}. Completează-l în .env (model: .env.example).")
    return value


def max_stories() -> int:
    return int(os.getenv("MAX_STORIES") or 5)


def monthly_budget_usd() -> float:
    return float(os.getenv("MONTHLY_BUDGET_USD") or 4)
