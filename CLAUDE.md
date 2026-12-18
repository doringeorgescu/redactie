# CLAUDE.md — Redacția: agregator de știri cu agenți ADK

> **Pentru utilizator:** pune acest fișier într-un folder gol, deschide terminalul acolo,
> pornește `claude` și scrie: **„Citește CLAUDE.md și începe cu Faza 0.”**
> Claude Code citește automat fișierul la fiecare pornire, deci regulile rămân active
> și în sesiunile următoare.
>
> **Pentru Claude Code:** acest fișier conține atât regulile de lucru, cât și planul complet.
> Urmează fazele în ordine. Progresul se ține în `PROGRESS.md`.

---

## 1. Despre proiect

**Scopul principal este ca utilizatorul să învețe Google ADK (Agent Development Kit).**
Produsul prin care învață este un agregator de știri în stilul Ground News:

1. colectează știri din ~10 surse românești (RSS), de orientări și proprietari diferiți;
2. grupează articolele despre același eveniment în „povești”;
3. pentru fiecare poveste, o echipă de agenți ADK extrage **miezul comun** (ce confirmă toate
   sursele), **punctele în care sursele diferă** (cu citate), ce omite fiecare, și semnalează
   afirmațiile îndoielnice („detectorul de BS”);
4. un site (Next.js pe Vercel) afișează cele ~5 povești ale zilei.

Proiect personal, necomercial.

---

## 2. Mod de lucru: AUTOMAT, dar fiecare fază e o lecție

### Automatizare maximă
Utilizatorul vrea **cât mai puțină intervenție manuală**. Tu faci tot ce se poate face din
terminal: repo GitHub (`gh`), bază de date (`neonctl`), cod, teste, secrete, deploy (`vercel`),
rulări. Utilizatorul intervine **doar** la punctele marcate **🛑** (conturi, autentificări în
browser, plată, cheia Gemini, aprobarea etichetelor surselor, verificarea site-ului).

La un punct 🛑:
- spune exact **ce** are de făcut, **unde** (link sau comandă) și **ce să-ți scrie** când e gata;
- comenzile interactive (login-uri) le rulează el în sesiune cu prefixul `!`
  (ex. `! gh auth login`);
- după ce confirmă, **verifică tu** că totul e în regulă înainte să continui.

Nu cere confirmare pentru lucruri tehnice obișnuite (fișiere, pachete, comenzi, commit-uri).
Dacă un pas pe care planul îl consideră automat se dovedește imposibil din terminal,
transformă-l într-un 🛑 cu instrucțiuni exacte.

### Învățare
1. **La începutul fiecărei faze**: 3–6 rânduri în chat — ce construiești și ce concept se învață.
2. **La finalul fiecărei faze**:
   - scrie lecția în `docs/lessons/NN-nume-faza.md` (format mai jos);
   - actualizează `PROGRESS.md` (faza curentă, ce e gata, ce urmează, probleme deschise);
   - commit + push;
   - rezumat scurt în chat (5–10 rânduri) cu linkul către lecție.
3. Dacă utilizatorul pune o întrebare, **răspunde pe larg** înainte să continui.

**Formatul unei lecții:**
- **Ce am construit** (2–3 rânduri)
- **Conceptele** — explicate simplu, cu trimiteri la fișierele din proiect
- **De ce așa** — alegerile făcute și alternativele respinse
- **Cum rulezi / cum verifici** — comenzile exacte
- **Experimente** — 2–3 modificări mici, opționale, ca utilizatorul să vadă conceptul în acțiune

### Comunicare
- Răspunde în **română**. Identificatori în cod în engleză; comentarii în română, explicând
  *de ce*, nu *ce*.
- Când ceva eșuează: explică pe scurt eroarea, apoi repar-o.
- Cod simplu și lizibil. Nu adăuga funcții pe care planul nu le cere.

### Reluarea muncii
La începutul oricărei sesiuni noi, citește `PROGRESS.md` și continuă de unde ai rămas.

---

## 3. Secrete — reguli stricte

- **Nu afișa niciodată** valoarea unei chei, parole sau connection string (nu `cat .env`,
  nu `echo $GOOGLE_API_KEY`, nu printa URL-ul bazei, nu le pune în lecții sau commit-uri).
- **Nu cere utilizatorului să lipească chei în chat.** Pentru cheia Gemini creezi `.env` cu
  câmpul gol și îi spui să-l completeze în editor.
- Mută valorile secrete între sisteme **fără să treacă prin output**:
  - Neon → `.env`: script care scrie connection string-ul direct în fișier;
  - `.env` → GitHub: fișier temporar `.env.ci` doar cu cheile necesare → `gh secret set -f .env.ci`
    → șterge fișierul;
  - → Vercel: `vercel env add NUME production` cu valoarea pe stdin dintr-un fișier temporar.
- `.gitignore` conține `.env`, `.env.*` (cu excepția `.env.example`), `web/.env*.local`
  **înainte de primul commit**.
- Codul citește secretele doar din variabile de mediu (`redactie/settings.py`).

---

## 4. Costuri — buget Gemini: maximum 5 USD/lună

Utilizatorul are Prepay de 5 USD fără auto-reload și plafon lunar de 5 USD în AI Studio.
În cod, în plus:

- Modelul agenților: cel mai ieftin model **Flash-Lite stabil** (nu „preview”), **descoperit
  automat** din lista de modele a API-ului. Nu scrie nume de modele din memorie.
- `MAX_STORIES=5` povești analizate pe zi.
- Textul fiecărui articol trunchiat (~6000 caractere) înainte de a ajunge la model.
- „Thinking” setat la **nivelul minim** suportat de model (verifică parametrul corect în
  documentația curentă: `thinking_budget` / `thinking_level` / echivalent).
- Cercetătorul BS are o limită de apeluri de unealtă per poveste (vezi Faza 9).
- Fiecare rulare loghează tokenii (din `usage_metadata`) și costul estimat în tabelul `runs`,
  folosind prețurile din `config/pricing.yaml`.
- **Garda de buget:** dacă costul estimat al lunii curente depășește **4 USD**, rularea zilnică
  se oprește curat, cu mesaj clar în log.
- În dezvoltare, testează pe 1–2 povești, nu pe toate.
- La erori 429 (limită atinsă): reîncercare cu pauză crescătoare, maximum 3 ori, apoi oprire curată.

---

## 5. Reguli ADK

### Verifică API-ul înainte să-l folosești
ADK evoluează repede. Înainte de a folosi o clasă sau un parametru, verifică versiunea instalată
(`pip show google-adk`) și documentația oficială (adk.dev). Dacă ceva din acest plan nu mai
corespunde, adaptează și **notează diferența în lecția fazei**.

### Capcane cunoscute
- Folderul fiecărui agent pentru `adk web` are `__init__.py` cu `from . import agent` și
  `agent.py` care definește **`root_agent`**.
- **Nu combina `output_schema` și `tools` pe același agent.** Model în doi pași: agent
  „cercetător” cu unelte (text liber, `output_key`) → agent „formatator” cu `output_schema`.
- `state` se modifică **doar** prin `output_key`, `tool_context.state[...]` sau callback-uri;
  niciodată prin `session.state[...] = ...` pe o sesiune citită din SessionService.
- Agenții din același `ParallelAgent` scriu în chei **diferite** din `state`.
- `state` e pentru date mici. Articolele întregi stau în Postgres.
- Unelte: docstring clar, tipuri la parametri, întorc `dict` cu `status` (`"ok"`/`"error"`);
  erorile se întorc ca date, nu ca excepții.

### Nu totul e un agent
LLM doar unde e nevoie de înțelegerea limbajului (comparare, detectare, rezumare). Colectarea,
extragerea textului, gruparea, blindspot-ul, validarea citatelor și salvarea sunt **cod
determinist**. În lecții, explică de fiecare dată de ce.

---

## 6. Corectitudine, neutralitate, drepturi de autor

- Etichetele surselor (`lean`, `owner`) din `config/sources.yaml` le **propui** pe baza unor
  informații publice verificabile, cu motivarea în câmpul `notes`, dar le **aprobă utilizatorul**
  (🛑 C3). Nu le prezenta ca fapte certe.
- Detectorul de BS **nu dă verdicte „fals/adevărat”**. Semnalează probleme concrete, fiecare cu
  **citat exact + URL**. Codul verifică că citatul apare în textul articolului; ce nu trece
  e eliminat și logat. Aceeași verificare se aplică citatelor comparatorului.
- Comparatorul compară **formulări concrete**, nu pune etichete generale surselor.
- Site-ul afișează doar titlul, linkul către sursă, citate scurte și **analizele proprii**.
  Textul complet al articolelor se folosește doar intern și nu se publică.

---

## 7. Arhitectura

### Unde stă fiecare lucru
| Componentă | Unde | Cost |
|---|---|---|
| Cod | GitHub, repo privat `redactie` | gratuit |
| Bază de date | Neon Postgres, plan Free, regiunea Frankfurt | gratuit |
| Rularea zilnică | GitHub Actions | gratuit |
| Site | Vercel Hobby, Next.js | gratuit |
| Modele (agenți + embeddings) | Gemini API, Prepay | ≤ 5 USD/lună |

### Fluxul zilnic
```
scripts/run_daily.py
│
├─ 0. Garda de buget ......................... cod
├─ 1. Colector RSS ........................... cod
├─ 2. Extragere text complet ................. cod (trafilatura)
├─ 3. Grupare în povești ..................... cod (+ embeddings)
│
├─ 4. Pentru fiecare poveste (max MAX_STORIES):     ═══ ADK ═══
│     Runner + sesiune nouă (articolele în state)
│     └─ story_team (SequentialAgent)
│          ├─ analysis (ParallelAgent)
│          │    ├─ comparator ............... LLM + output_schema → state["comparison"]
│          │    └─ bs_detector (SequentialAgent)
│          │         ├─ bs_researcher ....... LLM + unelte       → state["bs_notes"]
│          │         └─ bs_formatter ........ LLM + output_schema → state["bs_report"]
│          └─ story_summarizer .............. LLM + output_schema → state["story_summary"]
│     → validarea citatelor .................. cod
│     → blindspot ............................ cod
│     → salvare în Postgres
│
├─ 5. chief_editor ........................... LLM (o dată pe zi) → digestul
└─ 6. Log în `runs` (tokeni, cost) + curățenie (full_text > 30 zile)
```

### Structura repo-ului (finală)
```
redactie/
├── CLAUDE.md
├── PROGRESS.md
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   ├── sources.yaml
│   └── pricing.yaml
├── db/
│   └── schema.sql
├── docs/lessons/
├── redactie/
│   ├── __init__.py
│   ├── settings.py
│   ├── db.py
│   ├── costs.py
│   ├── collector.py
│   ├── extractor.py
│   ├── clustering.py
│   ├── blindspot.py
│   ├── validation.py
│   ├── pipeline.py
│   └── agents/
│       ├── reporter/        # doar pentru învățare (Faza 3)
│       ├── comparator/
│       ├── bs_detector/
│       ├── story_team/
│       └── chief_editor/
├── scripts/
│   ├── setup_models.py
│   ├── inspect_clusters.py
│   └── run_daily.py
├── tests/
├── evals/
├── .github/workflows/daily.yml
└── web/                     # site-ul Next.js
```

---

## 8. Site-ul și schema care îl alimentează

**Principiu (de explicat în lecția Fazei 8): pagina decide schema.** Fiecare secțiune a paginii
unei povești devine un câmp din `output_schema` al comparatorului. Ce poate fi calculat din
date existente (titluri, distribuția surselor, blindspot, „confirmat de X/Y”) **nu** se cere
modelului.

### Pagina principală `/`
```
┌──────────────────────────────────────────────────────────────┐
│  REDACȚIA · miercuri, 16 decembrie 2026                      │
│  Titlul zilei + introducere scurtă (chief_editor)            │
├──────────────────────────────────────────────────────────────┤
│  1. Titlul poveștii                                          │
│     ▓▓▓▓▓▓░░░░▒▒▒   7 surse: 3 stânga · 2 centru · 2 dreapta   │
│     Rezumat neutru (story_summarizer)                        │
│     ⚠ 2 semnalări         [BLINDSPOT]        → Vezi povestea │
├──────────────────────────────────────────────────────────────┤
│  2. ...                                                      │
└──────────────────────────────────────────────────────────────┘
```

### Pagina unei povești `/story/[id]`
```
┌──────────────────────────────────────────────────────────────┐
│  Titlul poveștii · bara de distribuție a surselor            │
├──────────────────────────────────────────────────────────────┤
│  ✔ CE SPUN TOȚI (miezul comun)                               │
│   • Fapt 1                              [confirmat de 7/7]    │
│   • Fapt 2                              [confirmat de 6/7]    │
├──────────────────────────────────────────────────────────────┤
│  ⇄ UNDE DIFERĂ                                               │
│   Subiect (ex. „Impactul asupra prețurilor”)                 │
│     Sursa A: ce spune — „citat scurt”                        │
│     Sursa B: ce spune — „citat scurt”                        │
├──────────────────────────────────────────────────────────────┤
│  🗞 CUM AU TITRAT   (titlurile din RSS, nu din model)        │
├──────────────────────────────────────────────────────────────┤
│  ∅ CE LIPSEȘTE      (omisiuni per sursă)                     │
├──────────────────────────────────────────────────────────────┤
│  ⚠ DETECTORUL DE BS (categorie · sursă · citat · link)       │
├──────────────────────────────────────────────────────────────┤
│  SURSELE (linkuri către articolele originale)                │
└──────────────────────────────────────────────────────────────┘
```

### Alte pagini
- `/blindspots` — poveștile acoperite (aproape) doar de o tabără;
- `/sources` — lista surselor cu orientare, proprietar și motivare (transparență);
- `/about` — cum funcționează, ce poate și ce **nu** poate detectorul.

### Schemele Pydantic (punct de plecare; adaptează la nevoie)
```python
class SharedFact(BaseModel):
    fact: str = Field(description="Un fapt confirmat de mai multe surse, formulat neutru")
    supported_by: list[str] = Field(description="Slug-urile surselor care confirmă faptul")

class SourceVersion(BaseModel):
    source: str = Field(description="Slug-ul sursei")
    claim: str = Field(description="Ce spune sursa despre acest subiect, pe scurt")
    quote: str = Field(description="Citat EXACT din articol, maximum ~25 de cuvinte")

class Divergence(BaseModel):
    topic: str = Field(description="Aspectul la care sursele diferă")
    versions: list[SourceVersion]

class Omission(BaseModel):
    source: str
    missing: str = Field(description="Informație prezentă la alte surse, absentă aici")

class Comparison(BaseModel):
    shared_facts: list[SharedFact]
    divergences: list[Divergence]
    omissions: list[Omission]

class BSFlag(BaseModel):
    category: Literal["titlu_vs_continut", "cifra_fara_sursa", "sursa_anonima_unica",
                      "limbaj_incarcat", "contrazis_de_alte_surse", "neverificabil"]
    severity: Literal["low", "medium", "high"]
    source: str
    url: str
    quote: str = Field(description="Citat EXACT din articol care susține semnalarea")
    explanation: str

class BSReport(BaseModel):
    flags: list[BSFlag]

class StorySummary(BaseModel):
    title: str = Field(description="Titlu neutru, informativ, fără senzațional")
    summary: str = Field(description="3–4 propoziții neutre")

class Digest(BaseModel):
    headline_of_day: str
    intro: str
    story_order: list[int]
```

---

## 9. Planul pe faze

### Puncte de intervenție ale utilizatorului (rezumat)
| # | Când | Ce face utilizatorul | Durată |
|---|---|---|---|
| 🛑 C1 | Faza 0 | Conturi (GitHub, Neon, Vercel, AI Studio), facturare Gemini, 3 login-uri | ~20 min |
| 🛑 C2 | Faza 2 | Pune cheia Gemini în `.env` | 1 min |
| 🛑 C3 | Faza 5 | Verifică/aprobă etichetele surselor | ~10 min |
| 🛑 C4 | Faza 10 | (opțional) Verifică etichetele setului de evaluare | ~10 min |
| 🛑 C5 | Faza 13 | Deschide site-ul și confirmă că arată bine | 2 min |

---

### Faza 0 — Verificarea mediului și conturile

**Concepte:** de ce fiecare unealtă (git, gh, neonctl, vercel), CLI vs interfață web.

**Automat:**
1. Detectează sistemul de operare.
2. Verifică: `git`, `python` ≥ 3.12, `node` (LTS) + `npm`, `gh`. Pentru ce lipsește, dă
   comanda exactă de instalare pentru sistemul lui (ex. `winget` pe Windows, `brew` pe macOS)
   și așteaptă.
3. Instalează CLI-urile lipsă: `npm install -g neonctl vercel`.

**🛑 C1 — utilizatorul:**
1. Conturi: GitHub, **Neon** (neon.com), **Vercel** (vercel.com, login cu GitHub),
   **Google AI Studio** (aistudio.google.com).
2. În AI Studio:
   - **Create API key** (o păstrează; o va pune în `.env` în Faza 2);
   - **Set up billing** pe proiect → **Prepay 5 USD**;
   - **auto-reload OPRIT**;
   - pagina **Spend** → **Monthly spend cap = 5 USD**.
3. În sesiunea Claude Code rulează, pe rând:
   `! gh auth login` · `! neonctl auth` · `! vercel login`
4. Scrie „gata”.

**Automat după C1:** verifică `gh auth status`, `neonctl me`, `vercel whoami`.
**Gata când:** toate cele trei sunt autentificate.

---

### Faza 1 — Repo-ul și scheletul

**Concepte:** mediu virtual, variabile de mediu și `.env`, `.gitignore`, `requirements.txt`
ca „rețetă” a mediului, structura unui pachet Python.

**Automat:**
1. `git init`; **întâi** `.gitignore` (Python, `.venv`, `.env`, `.env.*` cu excepția
   `.env.example`, `node_modules`, `.next`, `web/.env*.local`).
2. `.env.example`:
   ```
   GOOGLE_GENAI_USE_VERTEXAI=FALSE
   GOOGLE_API_KEY=
   GEMINI_MODEL=
   EMBEDDING_MODEL=
   DATABASE_URL=
   MAX_STORIES=5
   MONTHLY_BUDGET_USD=4
   ```
3. `python -m venv .venv`, `requirements.txt` inițial (`google-adk`, `google-genai`,
   `python-dotenv`, `pydantic`, `pyyaml`, `pytest`), instalare.
4. `redactie/settings.py` (citește variabilele, eroare clară dacă lipsește ceva), `README.md`,
   `PROGRESS.md`, `docs/lessons/`.
5. `gh repo create redactie --private --source=. --remote=origin --push`.

**Gata când:** repo-ul privat există pe GitHub, iar `.env` nu e urmărit de git.

---

### Faza 2 — Cheia Gemini, alegerea modelului, costurile

**Concepte:** API key vs. proiect, tokeni de intrare/ieșire, de ce „thinking” costă, de ce
Flash-Lite, cum estimezi costul unei rulări.

**Automat:** copiază `.env.example` în `.env` (doar dacă `.env` nu există).

**🛑 C2 — utilizatorul:** deschide `.env` în editor, completează `GOOGLE_API_KEY`, salvează,
scrie „gata”.

**Automat după C2:**
1. `scripts/setup_models.py`: listează modelele disponibile pentru cheie, alege cel mai ieftin
   **Flash-Lite stabil** care suportă generare de text și un model de **embeddings**; scrie
   `GEMINI_MODEL` și `EMBEDDING_MODEL` în `.env`. Afișează doar numele modelelor.
2. Un apel de test minuscul (o propoziție) ca să confirme că cheia și facturarea merg.
3. `config/pricing.yaml`: prețurile modelelor alese, luate de pe pagina oficială de prețuri
   Gemini, cu data verificării.
4. `redactie/costs.py`: cost estimat din `usage_metadata` + funcție care calculează costul
   lunii curente din tabelul `runs` (tabelul apare în Faza 4; până atunci funcția întoarce 0).

**Gata când:** apelul de test reușește și modelele sunt în `.env`.

---

### Faza 3 — Primul agent: „Reporterul” (doar pentru învățare)

**Concepte (lecția cea mai importantă a proiectului):**
- anatomia unui agent: model + instrucțiuni + unelte + buclă;
- modelul **nu execută** nimic, doar *cere* apelul unei unelte; ADK îl execută;
- cum „vede” modelul o unealtă: nume, tipuri, docstring;
- `instruction` (pentru agent) vs. `description` (pentru alți agenți care deleagă);
- erorile ca date;
- **Event**, **Session**, **state**, **SessionService**, **Runner** — prima întâlnire;
- `output_key` și panoul State din `adk web`.

**Automat:**
1. `redactie/agents/reporter/` cu unealta `read_rss(url, max_articles)` (feedparser) și
   `root_agent`.
2. Un script de test cu `Runner` + `InMemorySessionService` care rulează agentul pe un feed
   real, afișează **fiecare eveniment** (autor, apel de unealtă, răspuns) și `state` final.
   Include ieșirea reală în lecție, adnotată pas cu pas.
3. În lecție: instrucțiuni pentru `adk web redactie/agents` ca utilizatorul să exploreze
   singur panourile Events / State / Sessions (opțional).

**Gata când:** scriptul arată bucla completă: cerere → apel unealtă → rezultat → răspuns.

---

### Faza 4 — Baza de date pe Neon

**Concepte:** baze relaționale, chei primare și străine, `UNIQUE` și idempotență, JSONB,
de ce baza e „punctul de întâlnire” dintre redacție și site.

**Automat:**
1. `neonctl projects create --name redactie --region-id aws-eu-central-1`
   (verifică flag-urile curente în `neonctl --help`).
2. Scrie connection string-ul (varianta **pooled**, cu `sslmode=require`) direct în `.env`
   ca `DATABASE_URL`, fără să-l afișezi.
3. `db/schema.sql`:
   - `sources(id, slug UNIQUE, name, homepage, rss_url, lean, owner, notes, active)`
   - `articles(id, source_id → sources, url UNIQUE, title, summary, full_text, embedding real[],
     published_at timestamptz, fetched_at timestamptz)`
   - `stories(id, run_date date, title, created_at)`
   - `story_articles(story_id → stories, article_id → articles, PRIMARY KEY(story_id, article_id))`
   - `analyses(id, story_id → stories, kind text, data jsonb, created_at)`
     — `kind` ∈ `comparison`, `bs_report`, `summary`, `blindspot`
   - `digests(id, run_date date UNIQUE, data jsonb, created_at)`
   - `runs(id, started_at, finished_at, status, stories_processed, input_tokens,
     output_tokens, est_cost_usd, error)`
   - (tabelele de sesiuni ADK le creează singur `DatabaseSessionService`, în Faza 11)
4. `redactie/db.py` (psycopg) + `python -m redactie.db init` care aplică schema.
5. Adaugă `psycopg[binary]` în `requirements.txt`.

**Gata când:** tabelele există în Neon și `init` rulat de două ori nu dă eroare.

---

### Faza 5 — Sursele

**Concepte:** configurația ca date (nu în cod), transparența etichetelor, de ce axa
stânga/dreapta e imperfectă în presa românească și de ce contează și proprietarul.

**Automat:**
1. Propune **10–12 surse românești** naționale de știri, cu orientări și proprietari variați.
   Verifică pentru fiecare că feed-ul RSS răspunde și conține articole recente.
2. `config/sources.yaml`, pentru fiecare: `slug`, `name`, `homepage`, `rss_url`,
   `lean` ∈ {`stanga`, `centru-stanga`, `centru`, `centru-dreapta`, `dreapta`, `necunoscut`},
   `owner`, `notes` (pe ce se bazează eticheta). Dacă nu există o bază rezonabilă, pune
   `necunoscut`.
3. Afișează în chat un tabel: sursă · orientare propusă · proprietar · motivare.

**🛑 C3 — utilizatorul:** verifică tabelul, cere modificări sau scrie „aprobat”.

**Automat după C3:** încarcă sursele în tabelul `sources` (upsert după `slug`).

**Gata când:** sursele aprobate sunt în bază.

---

### Faza 6 — Colectorul și extractorul

**Concepte:** **când NU folosești un agent** (lecție centrală), idempotență, politețe față
de site-uri (User-Agent, pauze, timeout), normalizarea datelor la UTC, teste cu fixtures.

**Automat:**
1. `redactie/collector.py`: pentru fiecare sursă activă citește RSS-ul, normalizează,
   inserează cu `ON CONFLICT (url) DO NOTHING`. O sursă care eșuează nu oprește restul.
2. `redactie/extractor.py`: completează `full_text` pentru articolele noi cu `trafilatura`
   (pauză între cereri, timeout, User-Agent identificabil).
3. Curățenie: `full_text` și `embedding` setate la NULL pentru articolele mai vechi de 30 de zile
   (limita de 1 GB a planului Free).
4. Teste `pytest` cu un feed RSS salvat local.
5. Adaugă `feedparser`, `trafilatura` în `requirements.txt`.

**Gata când:** `python -m redactie.collector` umple baza, a doua rulare adaugă 0 duplicate,
testele trec.

---

### Faza 7 — Gruparea în povești

**Concepte:** embeddings, similaritatea cosinus, pragul (prea mic → amesteci povești, prea
mare → rupi o poveste), clustering ierarhic, fereastra de timp.

**Automat:**
1. `redactie/clustering.py`:
   - embeddings (`EMBEDDING_MODEL`) pe titlu + primele ~500 de caractere, salvate în
     `articles.embedding` (nu se recalculează);
   - fereastră: ultimele 48h;
   - `AgglomerativeClustering` (metrică cosinus, `distance_threshold`);
   - păstrează doar grupurile cu **≥ 3 surse distincte**;
   - ordonează după numărul de surse și ia primele `MAX_STORIES`.
2. `scripts/inspect_clusters.py`: afișează grupurile cu titlurile lor.
3. **Reglează singur pragul**: încearcă 3–4 valori, inspectează rezultatul, alege. Pune
   exemplele (prag prea mic / prea mare / ales) în lecție.
4. Adaugă `scikit-learn`, `numpy` în `requirements.txt`.

**Gata când:** pe datele zilei, grupurile sunt coerente la inspecție, iar poveștile sunt
salvate în `stories` + `story_articles`.

---

### Faza 8 — Comparatorul: miezul comun și diferențele

**Concepte:**
- **pagina decide schema** (vezi secțiunea 8);
- `output_schema` cu Pydantic și validarea făcută de ADK;
- `Field(description=...)` e citit de model;
- `output_key` → `state`; `{cheie}` în instrucțiuni;
- `create_session(state={...})` pentru date inițiale;
- Runner + InMemorySessionService, citirea rezultatului din `state`;
- verificarea deterministă a citatelor.

**Automat:**
1. `redactie/agents/comparator/`: schema `Comparison` + agentul (`output_key="comparison"`).
   Instrucțiunea primește `{articles}` și cere: fapte formulate neutru, diferențe de
   **formulare concretă** cu citat exact, omisiuni; fără etichete generale despre surse.
2. `redactie/pipeline.py`: construiește blocul `articles` (pentru fiecare articol: slug sursă,
   titlu, text trunchiat), creează sesiunea, rulează comparatorul, citește `state`.
3. `redactie/validation.py`: verifică faptul că fiecare `quote` apare în textul articolului
   sursei respective (normalizare: spații, ghilimele, diacritice cu/fără sedilă). Citatele
   care nu trec sunt eliminate și logate. Teste `pytest`.
4. Salvează în `analyses` (`kind="comparison"`).
5. Rulează pe **o singură** poveste reală și pune rezultatul în lecție.

**Gata când:** pentru o poveste reală există în bază un JSON valid, cu citate verificate.

---

### Faza 9 — Echipa per poveste

**Concepte:**
- agenți de workflow (fără model): `SequentialAgent`, `ParallelAgent` (și pe scurt `LoopAgent`);
- comunicarea prin `state`, nu prin apeluri directe;
- modelul cercetător + formatator (și de ce);
- `tool_context` și prefixele din `state` (fără prefix, `user:`, `app:`, `temp:`);
- de ce blindspot-ul e cod, nu agent.

**Automat:**
1. `redactie/agents/bs_detector/`:
   - `bs_researcher`: unealta `get_article_text(article_id)` (citește din Postgres). Unealta
     folosește `tool_context.state["temp:tool_calls"]` ca să numere apelurile și refuză
     (cu `status: "error"` și mesaj explicativ) după 5 apeluri per poveste.
     `output_key="bs_notes"`;
   - `bs_formatter`: `output_schema=BSReport`, primește `{bs_notes}`, `output_key="bs_report"`.
2. `story_summarizer`: `output_schema=StorySummary`, primește `{comparison}` și `{bs_report}`,
   `output_key="story_summary"`.
3. `redactie/agents/story_team/`: structura din secțiunea 7.
4. `redactie/blindspot.py`: pe baza `sources.lean` al articolelor poveștii, calculează
   distribuția și marchează blindspot dacă ≥ 80% din surse sunt de o singură parte
   (stânga+centru-stânga vs. dreapta+centru-dreapta).
5. `pipeline.py` rulează `story_team`; validează citatele din `comparison` și `bs_report`;
   salvează toate analizele.
6. Arată în lecție, din evenimente, că cele două ramuri rulează în paralel.

**Gata când:** pentru 2 povești reale, toate cele patru analize sunt salvate.

---

### Faza 10 — Evaluarea detectorului de BS

**Concepte:** de ce un agent nu se testează ca o funcție, set de evaluare, precizie (câte
alarme sunt reale) și recall (câte probleme reale prinde), cum compari două versiuni de
instrucțiuni; `adk eval` (prezintă-l și folosește-l dacă se potrivește).

**Automat:**
1. `evals/bs_cases.json`: 8–10 cazuri scurte (texte construite care conțin sau nu probleme
   clare din fiecare categorie), cu categoriile așteptate.
2. `evals/run_bs_eval.py`: rulează detectorul, calculează precizia și recall-ul pe categorii.
3. Rulează, notează scorul de referință, îmbunătățește instrucțiunile o dată, rulează din nou,
   compară în lecție.

**🛑 C4 (opțional):** utilizatorul poate verifica etichetele cazurilor. Dacă nu răspunde,
continuă.

**Gata când:** scorul înainte/după e documentat în lecție.

---

### Faza 11 — Redactorul-șef și rularea completă

**Concepte:** Runner propriu fără `adk web`; `DatabaseSessionService` (sesiunile salvate în
Postgres = depanare după fapt); robustețe (o poveste eșuată nu oprește rularea); garda de buget.

**Automat:**
1. `redactie/agents/chief_editor/`: primește titlurile și rezumatele poveștilor,
   `output_schema=Digest`.
2. `scripts/run_daily.py`, în ordine:
   1. garda de buget (cost lună ≥ `MONTHLY_BUDGET_USD` → oprire curată);
   2. colector → extractor → grupare;
   3. pentru fiecare poveste: `story_team` (în `try/except`), validare, blindspot, salvare;
   4. `chief_editor` → `digests`;
   5. rând în `runs` (tokeni, cost estimat, status, erori);
   6. curățenia de 30 de zile.
3. `DatabaseSessionService` pe Neon (verifică formatul URL-ului cerut, ex. `postgresql+psycopg://`).
4. Reîncercare cu pauză la 429.
5. O rulare completă locală, cu `MAX_STORIES=2`. Pune în lecție cum găsești în tabelele de
   sesiuni evenimentele unei povești.

**Gata când:** rularea locală produce digestul zilei și un rând în `runs` cu costul estimat.

---

### Faza 12 — Rularea zilnică pe GitHub Actions

**Concepte:** mașina din CI e nouă și goală la fiecare rulare; „rețeta” (`requirements.txt`
fixat) vs. mediu; Secrets vs. Variables; cron în UTC.

**Automat:**
1. `pip freeze` → `requirements.txt` cu versiuni fixate; commit.
2. `.github/workflows/daily.yml`:
   - `schedule: cron "30 4 * * *"` (06:30 iarna / 07:30 vara, ora României) + `workflow_dispatch`;
   - `timeout-minutes: 45`;
   - checkout, setup-python 3.12 cu cache pip, `pip install -r requirements.txt`,
     `python scripts/run_daily.py`;
   - folosește versiunile curente ale acțiunilor.
3. Secrete: `.env.ci` temporar cu `GOOGLE_API_KEY`, `DATABASE_URL` → `gh secret set -f .env.ci`
   → șterge fișierul.
   Variabile (nesecrete): `gh variable set` pentru `GEMINI_MODEL`, `EMBEDDING_MODEL`,
   `MAX_STORIES`, `MONTHLY_BUDGET_USD`, `GOOGLE_GENAI_USE_VERTEXAI`.
4. Push, `gh workflow run daily.yml`, `gh run watch`, verifică log-urile și baza.

**Gata când:** rularea pornită manual reușește pe GitHub și produce digestul.

---

### Faza 13 — Site-ul pe Vercel

**Concepte (pe scurt, accentul rămâne pe ADK):** server components (datele se citesc pe
server), `revalidate` (cache reîmprospătat orar), principiul privilegiului minim (utilizator
de bază doar pentru citire), cum se mapează fiecare câmp din schema agentului pe o secțiune
a paginii.

**Automat:**
1. Rol Postgres `site_reader`: parolă generată aleator într-un script, `LOGIN`, `CONNECT`,
   `USAGE` pe schema `public`, `SELECT` pe `sources`, `articles`, `stories`, `story_articles`,
   `analyses`, `digests`. Connection string-ul scris direct în `web/.env.local`, fără afișare.
2. `web/`: Next.js (App Router, TypeScript, Tailwind), driver Postgres compatibil serverless,
   paginile din secțiunea 8: `/`, `/story/[id]`, `/blindspots`, `/sources`, `/about`.
   `export const revalidate = 3600`. Design curat, lizibil, mobil-first; bara de distribuție
   cu culori neutre (nu roșu/albastru partizan).
   Afișează doar titluri, linkuri, citate scurte și analize proprii.
3. Rulează local (`npm run dev`) și verifică paginile cu date reale.
4. Vercel:
   - `vercel link` pentru proiectul `redactie` cu **Root Directory = `web`**;
   - `vercel env add DATABASE_URL production` cu valoarea pe stdin din fișier temporar;
   - `vercel --prod`;
   - conectează repo-ul GitHub ca push-urile să facă deploy automat (`vercel git connect`
     sau echivalent). Dacă Root Directory sau conectarea git nu se pot seta din CLI,
     fă un 🛑 cu calea exactă din dashboard (Project → Settings → ...).

**🛑 C5 — utilizatorul:** deschide URL-ul site-ului, se uită la pagina principală și la o
poveste, scrie „ok” sau ce vrea schimbat.

**Gata când:** site-ul e online cu digestul real al zilei.

---

### Faza 14 (opțională) — Povești care evoluează

**Concepte:** memoria pe termen lung (`MemoryService`) vs. sesiune; alternativa simplă cu
embeddings în Postgres. Comparați cele două și alegeți una.

**Rezultat:** pe site, la o poveste care continuă de ieri: „*Update: ieri sursele A și B
raportau X; azi B a corectat la Y.*”

---

## 10. Definiția „gata” pentru tot proiectul

- În fiecare dimineață, GitHub Actions rulează redacția, iar site-ul arată poveștile zilei,
  fiecare cu miezul comun, diferențele (cu citate verificate), omisiunile, semnalările BS
  și distribuția surselor.
- Costul lunar estimat (din `runs`) rămâne sub 4 USD.
- `docs/lessons/` conține câte o lecție pentru fiecare fază, iar utilizatorul poate explica
  cu cuvintele lui: bucla unui agent, uneltele, sesiunea și `state`, `output_schema` /
  `output_key`, Sequential vs. Parallel, de ce unele părți nu sunt agenți.

---

## 11. Decizii care modifică planul

- **2026-12-16 (C3):** analiza surselor se face pe **proprietari** (`sources.owner_group`), nu pe
  stânga/dreapta: aproape toate au `lean: necunoscut`. Bara și textul de pe site arată câți
  proprietari diferiți acoperă povestea. „Blindspot” = povești acoperite de prea puțini proprietari
  (pragul se alege în Faza 9, pe date reale). Înlocuiește regula de 80% din Faza 9 și distribuția
  stânga/centru/dreapta din secțiunea 8. `lean` rămâne în configurație și pe `/sources`.
- **2026-12-18:** bara stânga/centru/dreapta a fost scoasă de pe site (apărea „neîncadrat” în ~90% din cazuri);
  rămâne bara cu proprietarii. `lean` rămâne în configurație și pe `/sources`.
- **2026-12-17 (redesign):** numele site-ului este **Pe Bune** (logo în `assets/logo-source.jpeg`,
  derivate generate cu `scripts/make_logo_assets.py`). „Miezul comun” se numește „Partea comună”.
  Linkurile externe se deschid în tab nou. Site-ul afișează acum **imagini încărcate direct de pe
  site-urile surselor** (`articles.image_url`, doar legătură, fără copiere), în plus față de regula din
  §6; fiecare imagine duce la articolul original. Bara stânga/centru/dreapta există, dar sursele fără
  etichetă aprobată apar „neîncadrate” (hașurat); culorile se activează completând `lean` în
  `config/sources.yaml` (aprobat de utilizator).
