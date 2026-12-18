# Pe Bune

Aceeași știre, mai multe surse. Pe Bune adună zilnic știri din 12 site-uri românești, le grupează pe
evenimente și arată pentru fiecare: **ce spun toate sursele**, **unde diferă** (cu citate verificate),
**ce lipsește** și **ce pare îndoielnic**. Proiect personal, necomercial, construit ca să învăț
[Google ADK](https://google.github.io/adk-docs/).

Site: **https://redactie-ten.vercel.app**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg" />
  <img src="docs/architecture-light.svg" alt="How a news story reaches the site: RSS sources, collector, story grouping, ADK agent team, quote check, Neon Postgres, Next.js site" width="100%" />
</picture>

## Cum funcționează

În fiecare dimineață, GitHub Actions rulează [scripts/run_daily.py](scripts/run_daily.py):

1. **Colectare și extragere:** RSS-urile surselor, apoi textul complet al articolelor.
2. **Grupare:** vectori (embeddings) și clustering ierarhic; rămân grupurile cu cel puțin 3 surse.
3. **Analiză, pe fiecare poveste:** o echipă de agenți ADK. Comparatorul și detectorul de BS rulează în
   paralel, apoi rezumatorul adună rezultatele. Dacă povestea continuă una din zilele trecute, un agent
   scrie și nota „Update”.
4. **Verificare:** un citat care nu apare cuvânt cu cuvânt în articol este eliminat din rezultat.
5. **Publicare:** analizele ajung în Postgres, de unde le citește site-ul.

**Nu totul e agent.** Colectarea, extragerea, gruparea, verificarea citatelor, blindspot-ul și salvarea
sunt cod obișnuit. Modelul intervine doar unde trebuie înțeles limbajul.

| Agent | Rol |
|---|---|
| `comparator` | partea comună, diferențele (cu citat exact) și omisiunile |
| `bs_researcher` + `bs_formatter` | caută afirmații îndoielnice, apoi le pune într-o schemă fixă |
| `story_summarizer` | titlu și rezumat neutru |
| `update_writer` | ce s-a schimbat față de ieri |
| `chief_editor` | titlul zilei și ordinea poveștilor |

Detectorul nu spune ce e „fals” sau „adevărat”: semnalează probleme concrete, fiecare cu citat și link.

## Garanții

- Fiecare citat afișat apare în textul articolului.
- Site-ul citește baza cu un rol doar-citire, fără textul complet al articolelor.
- Costul Gemini e urmărit în baza de date, iar rularea se oprește singură la 4 USD pe lună.

## Rulare locală

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp -n .env.example .env   # apoi completează valorile
    pytest

Site-ul e în [web/](web/) (Next.js). Valorile secrete se citesc doar din variabile de mediu.

## Documentație

- [CLAUDE.md](CLAUDE.md): planul și deciziile proiectului
- [PROGRESS.md](PROGRESS.md): unde am rămas
- [docs/lessons/](docs/lessons/): câte o lecție pentru fiecare fază (agenții sunt în lecțiile 03, 08, 09, 10, 11 și 14)

*Diagrama a fost generată cu [Archify](https://github.com/tt-a1i/archify).*
