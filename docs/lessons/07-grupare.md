# Lecția 7 — Gruparea în povești

## Ce am construit
`redactie/clustering.py` (embeddings + clustering) și `scripts/inspect_clusters.py`.

## Conceptele
- **Embedding:** un șir de numere care descrie sensul unui text. Texte pe același subiect au vectori apropiați,
  chiar cu alte cuvinte.
- **Similaritate cosinus:** unghiul dintre doi vectori. Distanța = 1 − similaritatea.
- **Clustering ierarhic:** pornește cu fiecare articol separat și unește grupurile cele mai apropiate
  până când distanța depășește pragul. Nu trebuie să știi dinainte câte povești sunt.
- **Fereastra de 48 h:** compară doar știri recente.

## Pragul, pe 1032 de articole (16.12.2026)
| prag | povești | ce se vede |
|---|---|---|
| 0,09 (prea mic) | 70 | baloanele se rup în două: „doborârea” și „precizările ANM” |
| **0,12 (ales)** | 72 | grupuri coerente: baloane, salariul minim, „boom” sonic, plăți cash, ÎCCJ |
| 0,14 | 70 | un articol despre centralele pe cărbune intră la plățile cash |
| 0,18 | 62 | infringementul și plățile cash se amestecă |
| 0,24 (prea mare) | 8 | film, decese și Harry Potter în aceeași „poveste” |

## De ce așa
- Un articol per sursă în poveste (cel mai apropiat de centru): altfel Digi24 ar domina doar prin volum.
- Vectori de 768 de dimensiuni în loc de 3072, pentru spațiu.
- `gemini-embedding-2` adună o listă de texte într-un singur vector, deci fiecare text e un `Content` separat.
- Pragul depinde de model: dacă schimbi modelul de embeddings, îl reglezi din nou și recalculezi vectorii.
- Tokenii pentru embeddings sunt estimați (API-ul nu îi raportează): circa 167 000, adică ~0,03 USD la prima rulare.

## Cum rulezi / cum verifici
    PYTHONPATH=. .venv/bin/python scripts/inspect_clusters.py 0.12 0.18

## Experimente
1. Rulează cu pragul 0.3 și explică rezultatul.
2. Schimbă `MIN_SOURCES` la 5 și vezi câte povești rămân.
