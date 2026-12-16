"""Configurația comună a modelului pentru toți agenții."""

from google.adk.models import Gemini
from google.genai import types

from redactie import costs, settings


def model() -> Gemini:
    # La 429 reîncercăm de cel mult 3 ori (4 încercări), cu pauze crescătoare.
    retry = types.HttpRetryOptions(attempts=4, initial_delay=2, exp_base=2, http_status_codes=[429])
    return Gemini(model=settings.require("GEMINI_MODEL"), retry_options=retry)


def generate_config() -> types.GenerateContentConfig:
    # "Thinking" se facturează ca ieșire, deci îl ținem la minimul modelului ales.
    thinking = costs.load_pricing()["generation"][settings.require("GEMINI_MODEL")]["thinking"]
    return types.GenerateContentConfig(thinking_config=types.ThinkingConfig(**thinking))
