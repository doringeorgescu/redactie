# Lecția 8 — Comparatorul

## Ce am construit
`redactie/agents/comparator/` (schema + agent), `redactie/validation.py` și prima parte din `redactie/pipeline.py`.

## Conceptele
- **Pagina decide schema:** „ce spun toți”, „unde diferă”, „ce lipsește” devin câmpurile din `Comparison`.
  Titlurile și proprietarii nu se cer modelului: le avem deja.
- **`output_schema`:** modelul trebuie să răspundă cu JSON de forma cerută, iar ADK îl validează cu Pydantic.
- **`Field(description=...)`** ajunge la model: e parte din instrucțiuni.
- **`{articles?}`** din `instruction` se înlocuiește cu `state["articles"]`. `?` = nu da eroare dacă lipsește.
- **`create_session(state=...)`** pune datele înainte de rulare; `output_key` scoate rezultatul.
- **Citate verificate în cod:** modelul poate parafraza și pune ghilimele. Codul nu îl crede pe cuvânt.

## Rezultatul real (povestea „salariul minim”, 9 surse)
- 6 fapte comune, 1 diferență, 6 omisiuni; 11 207 tokeni intrare, 1 182 ieșire, **0,0046 USD**.
- Un citat de la G4Media **a fost eliminat**: nu apărea exact în articol.
- Diferența: Adevărul scrie „BNS susține că majorarea ar trebui să ajungă la 4.593 de lei”,
  HotNews „cere [...] cel puțin 4.695 de lei”. 4.593 e rezultatul formulei din raport, deci cele două
  cifre pot să nu însemne același lucru. Comparatorul semnalează diferența, nu decide cine are dreptate.

## Limite
- Verificăm că **citatul** există, nu că faptele comune sau omisiunile sunt corecte.
- „Lipsește” se referă la textul extras (primele 6000 de caractere), nu la tot ce a publicat sursa.

## De ce așa
Verificarea e cod, nu un al doilea agent: „apare acest text în articol?” are un răspuns exact.

## Cum rulezi / cum verifici
    .venv/bin/python -m redactie.pipeline 2      # id-ul unei povești din tabelul stories
    .venv/bin/pytest

## Experimente
1. Șterge descrierea lui `quote` din schemă și numără citatele eliminate.
2. Micșorează `MAX_CHARS` la 1500 și compară omisiunile.
