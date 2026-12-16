# Lecția 2 — Cheia Gemini, modelul și costurile

## Ce am construit
`scripts/setup_models.py` (alege modelele), `config/pricing.yaml` (prețuri) și `redactie/costs.py` (cost estimat).

## Conceptele
- **Cheie API vs. proiect:** cheia spune cine ești; proiectul are facturarea și plafonul de cheltuieli.
- **Tokeni:** bucăți de text. Plătești separat intrarea (ce trimiți) și ieșirea (ce generează).
  Ieșirea e de 6 ori mai scumpă la modelul ales (0,25 vs. 1,50 USD / 1M).
- **Thinking:** raționament intern, facturat ca ieșire. Îl ținem la minim (`thinking_level: minimal`).
- **Flash-Lite:** cea mai ieftină familie; pentru comparare și rezumare e de obicei suficientă (vom măsura).
- **Estimare:** `(tokeni_intrare × preț_in + tokeni_ieșire × preț_out) / 1 000 000`.
  Apelul de test: 15 + 2 tokeni, circa 0,0000067 USD.

## De ce așa
- `gemini-2.5-flash-lite` e mai ieftin, dar pentru cheia noastră e închis (404). Am ales `gemini-3.1-flash-lite`.
  **Se închide pe 7 mai 2027**; atunci rulezi din nou scriptul.
- Embeddings: `gemini-embedding-2` (0,20 USD), nu `001` (0,15 USD), care are dată de închidere.
  Schimbarea modelului de embeddings obligă la recalcularea vectorilor.
- Un model fără preț dă eroare, nu cost 0: altfel garda de buget ar fi oarbă.
- `month_cost_usd()` întoarce 0 până când apare tabelul `runs` (Faza 4).

## Cum rulezi / cum verifici
    PYTHONPATH=. .venv/bin/python scripts/setup_models.py
    .venv/bin/pytest
Cheltuiala reală se vede în AI Studio, pagina Spend. Un apel reușit nu dovedește singur că ești pe
nivelul plătit: verifică acolo.

## Experimente
1. În `config/pricing.yaml` dublează un preț și rulează testele: ce se strică?
2. În scriptul de test cere un răspuns de trei propoziții și compară tokenii de ieșire.
