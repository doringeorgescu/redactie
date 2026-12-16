# Lecția 6 — Colectorul și extractorul

## Ce am construit
`redactie/collector.py` (RSS → bază), `redactie/extractor.py` (text complet) și teste cu un feed local.

## Conceptele
- **Când NU folosești un agent:** pașii au reguli clare. Codul e gratuit, rapid, repetabil și testabil.
  Un model ar costa, ar putea inventa adrese și ar da rezultate diferite la fiecare rulare.
- **Idempotență:** `ON CONFLICT (url) DO NOTHING`. Prima rulare a adăugat 1032 de articole, a doua 0.
- **Politețe:** User-Agent cu nume, timeout, o singură cerere pe rând per site, pauză de 1 s, robots.txt.
- **UTC:** toate datele se salvează în UTC; datele din viitor se taie la „acum”.
- **Fixtures:** testele folosesc `tests/fixtures/feed.xml`, deci nu depind de internet.

## De ce așa
- Sursele se descarcă în paralel, dar fiecare site primește cereri pe rând.
- Extragem doar ultimele 48 h, cât folosește gruparea.
- O extragere eșuată rămâne fără text și se reîncearcă la rularea următoare.

## Rezultatul real (16.12.2026)
1032/1032 articole cu text, în aproximativ 7 minute. Cele mai multe vin de la Digi24 și Știrile ProTV.

## Cum rulezi / cum verifici
    .venv/bin/python -m redactie.collector
    .venv/bin/python -m redactie.extractor
    .venv/bin/pytest

## Experimente
1. Rulează colectorul de două ori și compară coloana „noi”.
2. Pune o adresă RSS greșită la o sursă (apoi `python -m redactie.sources`): celelalte merg mai departe.
