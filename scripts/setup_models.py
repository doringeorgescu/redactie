"""Alege modelele disponibile pentru cheie și le scrie în .env."""

import re

from dotenv import set_key
from google import genai
from google.genai import errors, types

from redactie import costs, settings

# Doar versiuni stabile: fără "preview", "exp", "image" sau "latest".
STABLE_FLASH_LITE = re.compile(r"gemini-[\d.]+-flash-lite")


def main() -> None:
    client = genai.Client(api_key=settings.require("GOOGLE_API_KEY"))
    pricing = costs.load_pricing()
    available = {m.name.removeprefix("models/") for m in client.models.list()}

    stable = [m for m in available if STABLE_FLASH_LITE.fullmatch(m)]
    unpriced = sorted(set(stable) - set(pricing["generation"]))
    if unpriced:
        print("Atenție, modele fără preț în config/pricing.yaml:", ", ".join(unpriced))

    def price(name: str) -> float:
        p = pricing["generation"][name]
        return p["input"] + p["output"]

    for model in sorted((m for m in stable if m in pricing["generation"]), key=price):
        config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(**pricing["generation"][model]["thinking"])
        )
        try:
            reply = client.models.generate_content(
                model=model, contents="Răspunde cu un singur cuvânt: salut.", config=config
            )
        except errors.APIError as error:
            # 404 = modelul e listat, dar închis pentru acest cont. Restul erorilor opresc scriptul.
            if error.code != 404:
                raise
            print(f"{model}: indisponibil pentru această cheie")
            continue
        tokens_in, tokens_out = costs.token_counts(reply.usage_metadata)
        print(f"Model agenți: {model}")
        print(f"Apel de test: {tokens_in} tokeni intrare, {tokens_out} ieșire, "
              f"~{costs.estimate_cost(model, reply.usage_metadata):.7f} USD")
        break
    else:
        raise SystemExit("Niciun model Flash-Lite stabil nu funcționează.")

    # La embeddings preferăm un model fără dată de închidere: altfel ar trebui recalculat tot.
    embeddings = [
        name for name, p in pricing["embedding"].items()
        if name in available and "shutdown" not in p
    ]
    embedding = min(embeddings, key=lambda name: pricing["embedding"][name]["input"])
    vector = client.models.embed_content(model=embedding, contents="test").embeddings[0].values
    print(f"Model embeddings: {embedding} ({len(vector)} dimensiuni)")

    env = settings.ROOT / ".env"
    set_key(env, "GEMINI_MODEL", model, quote_mode="never")
    set_key(env, "EMBEDDING_MODEL", embedding, quote_mode="never")


if __name__ == "__main__":
    main()
