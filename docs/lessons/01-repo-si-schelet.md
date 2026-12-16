# Lecția 1 — Repo-ul și scheletul

## Ce am construit
Un mediu virtual Python, lista de pachete, citirea setărilor, două teste și repo-ul privat `redactie`.

## Conceptele
- **Mediu virtual** (`.venv/`): pachetele proiectului stau separat de cele ale sistemului.
  Nu se urcă în git, pentru că se poate reface oricând.
- **`requirements.txt`**: „rețeta” mediului. Acum nu are versiuni fixate; le fixăm în Faza 12.
  La data scrierii s-au instalat `google-adk 2.16.1` și `google-genai 3.11.0`.
- **Variabile de mediu și `.env`**: codul cere o valoare după nume (`redactie/settings.py`).
  Secretul stă în afara codului.
- **`.gitignore`**: creat înainte de primul commit. Un secret ajuns în istoricul git rămâne acolo
  chiar dacă ștergi fișierul mai târziu.
- **Pachet Python**: folderul `redactie/` cu `__init__.py` se poate importa (`from redactie import settings`).

## De ce așa
- `require()` verifică la cerere, nu la import: o parte a proiectului poate rula fără toate secretele.
- Variabilele deja setate au prioritate față de `.env`: în CI vin din GitHub Secrets.
- Diferență față de plan: `neon init` scrie `DATABASE_URL` în `.env.local`, nu în `.env`.
  În Faza 2 îl mutăm în `.env`, fără să-l afișăm.

## Cum rulezi / cum verifici
    source .venv/bin/activate
    pytest
    git status --ignored

## Experimente
1. Rulează `python -c "from redactie import settings; settings.require('GOOGLE_API_KEY')"`
   și citește mesajul de eroare.
2. Rulează `pip show google-adk` și uită-te la lista de dependențe.
