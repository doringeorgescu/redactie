# Lecția 3 — Primul agent: Reporterul

## Ce am construit
`redactie/agents/reporter/agent.py` (un agent cu unealta `read_rss`) și `scripts/try_reporter.py`,
care afișează fiecare eveniment.

## Conceptele
**Anatomia unui agent:** model + instrucțiuni + unelte + buclă. Bucla o conduce ADK:
modelul răspunde; dacă cere o unealtă, ADK o execută, îi trimite rezultatul și îl întreabă din nou;
se oprește când vine un răspuns fără apeluri.

**Modelul nu execută nimic.** Doar cere: „apelează `read_rss` cu aceste argumente”.
De aceea unealta verifică adresa: argumentele vin de la model.

**Cum vede modelul unealta:** numele funcției, tipurile parametrilor și docstring-ul. Atât.

**`instruction` vs. `description`:** prima îi spune agentului cum să lucreze; a doua îl prezintă
altor agenți care ar putea să-i delege.

**Erori ca date:** `{"status": "error", "message": ...}`. Modelul poate reacționa;
o excepție ar opri rularea.

**Runner, Session, SessionService, Event, state:**
- `Runner` conduce bucla;
- `Session` = o conversație (evenimente + `state`);
- `SessionService` unde se păstrează sesiunile (aici în memorie);
- `Event` = un pas; `state_delta` = ce s-a schimbat în `state`;
- `output_key="report"` salvează răspunsul final în `state["report"]`.

## Ieșirea reală, adnotată (16.12.2026)
    eveniment 1 · autor: reporter · final: False
    APEL UNEALTĂ: read_rss {"max_articles": 3, "url": "https://www.digi24.ro/rss"}
    tokeni: 314 intrare, 33 ieșire          <- modelul cere unealta (apel 1 la model)

    eveniment 2 · autor: reporter · final: False
    REZULTAT UNEALTĂ: {"status": "ok", "articles": [...]}   <- a rulat codul nostru; 0 tokeni

    eveniment 3 · autor: reporter · final: True
    TEXT: Iată cele mai recente știri de pe Digi24: ...
    state_delta: ['report']                 <- efectul lui output_key
    tokeni: 1038 intrare, 129 ieșire        <- apel 2: intrarea include și rezultatul uneltei

    Cost estimat: 0.000581 USD

Observă: intrarea crește de la 314 la 1038. La fiecare pas modelul recitește tot istoricul.

## De ce așa
- Configurația modelului e într-un singur loc (`redactie/agents/common.py`): model din `.env`,
  thinking minim, cel mult 3 reîncercări la 429.
- Față de plan: `Agent` e alias pentru `LlmAgent`; reîncercarea se setează pe obiectul `Gemini`.
- Colectarea reală a știrilor (Faza 6) nu va folosi un agent. Aici e doar ca să înveți.

## Cum rulezi / cum verifici
    PYTHONPATH=. .venv/bin/python scripts/try_reporter.py
    PYTHONPATH=. .venv/bin/adk web redactie/agents
Deschide adresa afișată, alege `reporter` și uită-te la panourile Events, State și Sessions.
Oprești cu Ctrl+C. `PYTHONPATH=.` îi spune lui Python unde e pachetul `redactie`.

## Experimente
1. Șterge docstring-ul lui `read_rss` și rulează din nou. Alege modelul la fel de bine argumentele?
2. Dă-i o adresă greșită (`https://www.digi24.ro/nu-exista`) și urmărește eroarea în evenimente.
3. Schimbă `instruction` ca să răspundă într-o singură frază.
