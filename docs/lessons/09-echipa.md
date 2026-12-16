# Lecția 9 — Echipa per poveste

## Ce am construit
`bs_detector` (cercetător + formatator), `story_team` (graf), `blindspot.py`, iar `pipeline.py` salvează patru analize.

## Conceptele
- **Agenți de workflow (fără model):** decid doar ordinea.
- **Diferență față de plan:** în ADK 2.16 `SequentialAgent` și `ParallelAgent` sunt **depreciate**.
  Folosim `Workflow`, un graf cu muchii:
  - `(START, a, b)` = în serie (vechiul Sequential);
  - două muchii din `START` = în paralel (vechiul Parallel);
  - `JoinNode` așteaptă ambele ramuri.
  `LoopAgent` (repetă pași până la o condiție) nu ne trebuie; în `Workflow` o buclă e o muchie înapoi.
- **Comunicare prin `state`:** comparatorul scrie `comparison`, detectorul `bs_report`; rezumatorul le citește.
- **Cercetător + formatator:** unul are unelte și scrie liber, celălalt are `output_schema`.
- **`tool_context.state["temp:..."]`:** contor valabil doar pe durata rulării. Prefixe: fără = sesiunea,
  `user:` = utilizatorul, `app:` = toată aplicația, `temp:` = doar rularea curentă.
- **Blindspot e cod:** numărăm proprietari; un model n-ar adăuga nimic.

## Paralelismul, din evenimente
    0.00s bs_researcher   get_article_text × 5
    0.30s bs_researcher   (rezultatele uneltei)
    1.58s comparator                          <- termină cât timp cercetătorul încă lucrează
    4.81s bs_researcher
    7.77s bs_formatter
    9.20s story_summarizer                    <- abia după ambele ramuri

## O greșeală reală și ce am învățat
La prima rulare, detectorul a semnalat cu gravitate „high” că președintele ar fi de fapt primar general:
modelul a preferat ce „știa” din antrenare. Citatul exista, deci verificarea din cod l-a lăsat să treacă,
iar rezumatul a preluat eroarea. **Reparația:** data de azi în `state`, interdicția de a contrazice din
memorie, iar rezumatorul nu mai tratează semnalările ca fapte. Verificarea citatului dovedește că
textul există, nu că explicația e corectă.

## Limite
- Explicațiile semnalărilor nu sunt verificate automat și pot fi greșite sau exagerate.
- Cercetătorul citește cel mult 5 articole dintr-o poveste cu până la 10.
- Cu gruparea pe proprietari, poveștile din top au 7–10 proprietari, deci „blindspot” nu apare la ele.

## Cum rulezi / cum verifici
    .venv/bin/python -m redactie.pipeline 2
    .venv/bin/pytest            # include testul limitei de unealtă, cu un model fals

## Experimente
1. Pune `MAX_CALLS = 1` și compară semnalările.
2. Șterge muchia `(START, comparator, join)` și leagă comparatorul în serie: cât mai durează?
