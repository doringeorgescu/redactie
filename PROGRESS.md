# Progres

## Faza curentă: 3 — primul agent („Reporterul”)

### Gata
- Faza 0: unelte instalate; `gh`, `neonctl`, `vercel` autentificate; AI Studio configurat (confirmat de utilizator).
- Faza 1: `.venv` (Python 3.12), `requirements.txt`, `redactie/settings.py`, teste, repo privat `redactie`.
- Faza 2: `GEMINI_MODEL=gemini-3.1-flash-lite`, `EMBEDDING_MODEL=gemini-embedding-2`,
  `config/pricing.yaml`, `redactie/costs.py`.
- Neon: proiectul `jolly-fog-18354862` (`news-bulsshit-detector`, aws-eu-central-1, PG 18),
  org `org-gentle-credit-11937050`, legat prin `neon init`. `DATABASE_URL` e în `.env`.

### Urmează
- Faza 3, apoi 4 și 5 (🛑 C3).

### Note
- În Faza 4 NU se creează alt proiect Neon; se folosește cel existent.
- `gemini-3.1-flash-lite` se închide la 2027-05-07.
- Faza 7: de verificat cum trimite `gemini-embedding-2` mai multe texte într-un apel
  (să întoarcă un vector per text).
- Thinking per model: câmpul `thinking` din `config/pricing.yaml`.
