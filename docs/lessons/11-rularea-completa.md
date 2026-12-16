# Lecția 11 — Redactorul-șef și rularea completă

## Ce am construit
`chief_editor` și `scripts/run_daily.py`: buget → colectare → extragere → grupare → echipă → digest → `runs`.

## Conceptele
- **Runner propriu:** programul tău rulează agenții; `adk web` e doar pentru explorare.
- **`DatabaseSessionService`:** sesiunile și evenimentele rămân în Postgres, deci poți depana după rulare.
- **Robustețe:** fiecare poveste e în `try/except`; la 429 persistent ne oprim curat.
- **Garda de buget:** la început și între povești. Se bazează pe costul **estimat** din `runs`;
  plafonul din AI Studio rămâne plasa de siguranță.
- **Nu crede ordinea modelului:** `story_order` e curățat în cod.

## Rezultat real (MAX_STORIES=2, 16.12.2026)
2 povești, 59 873 tokeni intrare, 4 996 ieșire, **0,022 USD**.

## Cum găsești evenimentele unei povești
Sesiunea se numește `run<id rulare>-story<id poveste>`. În SQL Editor din Neon:

    SELECT timestamp, event_data->>'author', event_data->'content'
    FROM events WHERE session_id = 'run1-story6' ORDER BY timestamp;

## De ce așa
- Trebuie extensia `google-adk[db]` (aduce SQLAlchemy); URL-ul devine `postgresql+psycopg://`.
- Sesiunile conțin textul articolelor, deci le ștergem după 30 de zile.
- Rulările manuale cu `pipeline.py` sau evaluarea nu se scriu în `runs`, deci garda nu le vede.

## Cum rulezi
    MAX_STORIES=2 PYTHONPATH=. .venv/bin/python scripts/run_daily.py

## Experimente
1. `MONTHLY_BUDGET_USD=0.001` în fața comenzii: rularea se oprește fără niciun apel.
2. Compară în `events` câte apeluri de unealtă a făcut cercetătorul la fiecare poveste.
