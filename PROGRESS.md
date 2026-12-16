# Progres

## Faza curentă: 13 — site-ul (🛑 C5)

### Gata
- Faza 0: unelte instalate; `gh`, `neonctl`, `vercel` autentificate; AI Studio configurat (confirmat de utilizator).
- Faza 1: `.venv` (Python 3.12), `requirements.txt`, `redactie/settings.py`, teste, repo privat `redactie`.
- Faza 2: `GEMINI_MODEL=gemini-3.1-flash-lite`, `EMBEDDING_MODEL=gemini-embedding-2`,
  `config/pricing.yaml`, `redactie/costs.py`.
- Faza 3: agentul `reporter`, `redactie/agents/common.py`.
- Faza 4: `db/schema.sql` aplicat, `redactie/db.py`.
- Faza 5: 12 surse aprobate (C3), grupare pe proprietari (CLAUDE.md §11).
- Faza 6: `collector.py`, `extractor.py`, `web.py`; ~1000 articole / 48h.
- Faza 7: `clustering.py`, prag 0,12, vectori 768.
- Faza 8: comparator, `validation.py`, `pipeline.py`; ~0,0046 USD / poveste.
- Faza 9: `story_team` cu `Workflow`; ~0,01 USD / poveste; povești 2 și 4 analizate.
- Faza 10: evaluare BS: recall 100%, precizie 73% (slab: titlu_vs_continut). C4 opțional.
- Faza 11: `chief_editor`, `run_daily.py`, `DatabaseSessionService`; prima rulare ok (0,022 USD).
- Faza 12: workflow zilnic; prima rulare CI ok (5 povești, 0,041 USD).
- Neon: proiectul `jolly-fog-18354862` (`news-bulsshit-detector`, aws-eu-central-1, PG 18),
  org `org-gentle-credit-11937050`, legat prin `neon init`. `DATABASE_URL` e în `.env`.

### Urmează
- Faza 13: site în `web/`, apoi 🛑 C5.

### Note
- În Faza 4 NU se creează alt proiect Neon; se folosește cel existent.
- `gemini-3.1-flash-lite` se închide la 2027-05-07.
- Thinking per model: câmpul `thinking` din `config/pricing.yaml`.
- Deschis: detectorul pune uneori în `source` „Nume (id)” în loc de slug; semnalarea se pierde.
