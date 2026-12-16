# Lecția 4 — Baza de date pe Neon

## Ce am construit
`db/schema.sql` (7 tabele), `redactie/db.py` și costul lunii citit din `runs`.

## Conceptele
- **Tabel, cheie primară:** fiecare rând are un `id` unic.
- **Cheie străină:** `articles.source_id` trebuie să existe în `sources`. Baza refuză date orfane.
- **Tabel de legătură:** `story_articles` leagă poveștile de articole (multe la multe).
- **`UNIQUE` și idempotență:** `articles.url` unic face ca a doua colectare să nu dubleze nimic.
- **JSONB:** rezultatele agenților au formă variabilă, deci stau ca JSON în `analyses.data`.
- **Punctul de întâlnire:** redacția scrie în bază, site-ul citește. Cele două nu se apelează direct.

## De ce așa
- Proiectul Neon e cel creat de tine, nu unul nou (diferență față de plan).
- Fără ORM: SQL simplu, ca să vezi exact ce se întâmplă.
- `prepare_threshold=None` pentru conexiunea pooled.
- `CHECK` pe `lean` și `kind`: o valoare scrisă greșit e respinsă.

## Cum rulezi / cum verifici
    .venv/bin/python -m redactie.db init
În consola Neon, secțiunea Tables, apar cele 7 tabele.

## Experimente
1. În SQL Editor din Neon inserează un articol cu `source_id = 999` și citește eroarea.
2. Rulează `init` de două ori și explică de ce nu dă eroare.
