# Lecția 5 — Sursele

## Ce am construit
`config/sources.yaml` (12 surse aprobate de tine) și `redactie/sources.py`, care le încarcă în bază.

## Conceptele
- **Configurație ca date:** adaugi o sursă editând un fișier, nu codul.
- **Transparență:** fiecare etichetă are o motivare și un link în `notes`.
- **Stânga/dreapta e slabă aici:** pentru 11 din 12 surse nu am găsit o bază verificabilă.
- **Proprietarul:** se poate verifica. Două publicații cu același proprietar nu sunt două voci
  independente (G4Media și Gândul au același `owner_group`).

## De ce așa
- Am ales gruparea pe proprietari în loc de etichete stânga/dreapta ghicite.
- Limită: 11 grupuri din 12 surse, deci numărul de proprietari e aproape egal cu numărul de surse.
- Unele date despre proprietari sunt vechi sau privesc postul TV, nu site-ul (vezi `owner`).
- Sursele scoase din fișier sunt dezactivate, ca să nu rămână articole fără sursă.

## Cum rulezi / cum verifici
    .venv/bin/python -m redactie.db init
    .venv/bin/python -m redactie.sources

## Experimente
1. Scoate o sursă din fișier, rulează încărcarea și verifică în Neon coloana `active`.
2. Scrie `lean: stinga` (greșit) și citește eroarea bazei de date.
