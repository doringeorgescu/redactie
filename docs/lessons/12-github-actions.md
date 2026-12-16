# Lecția 12 — Rularea zilnică pe GitHub Actions

## Ce am construit
`.github/workflows/daily.yml`, secretele și variabilele din GitHub, `requirements.txt` cu versiuni fixate.

## Conceptele
- **Mașina din CI pornește goală** la fiecare rulare: instalează totul din „rețetă”.
- **Versiuni fixate:** aceeași rețetă dă același mediu. ADK se schimbă repede, deci contează.
- **Secrets vs. Variables:** secretele sunt ascunse în log-uri; variabilele sunt vizibile.
- **Cron în UTC:** `30 4 * * *` = 06:30 iarna, 07:30 vara. GitHub poate întârzia pornirea.
- **`concurrency`:** două rulări nu se suprapun.

## Prima rulare pe GitHub (16.12.2026)
5 povești, digest, **0,041 USD**. Două citate neverificabile eliminate.

## De ce așa
Secretele au trecut din `.env` în `gh secret set` prin stdin, fără fișier temporar și fără afișare.

## Cum rulezi / cum verifici
    gh workflow run daily.yml
    gh run watch
    gh run view --log

## Experimente
1. Pornește manual o rulare din tab-ul Actions.
2. Schimbă variabila `MAX_STORIES` la 3 (`gh variable set MAX_STORIES --body 3`).
