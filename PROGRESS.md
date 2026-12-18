# Progres

## Faza curentă: 14 gata — aștept 🛑 C5 (verificarea site-ului)

### Gata
- Faza 0: unelte; `gh`, `neonctl`, `vercel` autentificate; AI Studio configurat.
- Faza 1: `.venv` (Python 3.12), `settings.py`, repo privat `redactie`.
- Faza 2: `GEMINI_MODEL=gemini-3.1-flash-lite` (se închide 2027-05-07), `EMBEDDING_MODEL=gemini-embedding-2`.
- Faza 3: agentul `reporter`. Faza 4: schema în Neon (proiect `jolly-fog-18354862`, Frankfurt).
- Faza 5: 12 surse aprobate (C3); analiză pe proprietari (`owner_group`), vezi CLAUDE.md §11.
- Faza 6: colector + extractor. Faza 7: grupare (prag 0,12, vectori 768).
- Faza 8: comparator + validarea citatelor. Faza 9: `story_team` cu `Workflow`
  (SequentialAgent/ParallelAgent sunt depreciate în ADK 2.16).
- Faza 10: evaluare BS (recall 100%, precizie 73%). Faza 11: `scripts/run_daily.py`, sesiuni în Postgres.
- Faza 12: `.github/workflows/daily.yml`; prima rulare CI ok (5 povești, 0,041 USD).
- Redesign (2026-12-17): nume Pe Bune, logo, imagini din articole, bara de orientare, butoane glass.
- Prima pagină (landing) la `/`; poveștile zilei la `/azi`; meniul de secțiuni de pe pagina unei povești urmărește derularea (`SectionNav`).
- Faza 14: poveștile se leagă de zilele trecute (`continuity.py`, prag 0,95), agent `update_writer`, căsuță „Update” pe site. Lecția 14.
- Arhivă (2026-12-17): `/arhiva` (ultimele 14 zile) și `/arhiva/AAAA-LL-ZZ`; `/azi` are săgeți între zile. Poveștile nu se șterg din bază.
- Faza 13: site în `web/`, rol `site_reader`, deploy: https://redactie-ten.vercel.app

### Urmează
- 🛑 C5: utilizatorul verifică site-ul.
- Opțional: conectarea repo-ului la Vercel pentru deploy automat (vezi mai jos).

### Probleme deschise
- `vercel git connect` eșuează: aplicația Vercel din GitHub nu are acces la repo-ul privat.
  Reparare: https://github.com/apps/vercel → Configure → alege repo-ul `redactie`, apoi `vercel git connect`.
  Deploy-urile se pot face și manual (`vercel --prod`).
- `titlu_vs_continut` dă alarme false (precizie 25% în evaluare).
- Blindspot: poveștile din top au 7–10 proprietari, deci pagina `/blindspots` e de obicei goală.

### Note
- 2026-12-18: bara de orientare scoasă de pe site; README cu diagramă (`docs/architecture.svg`, generată cu Archify, skill instalat local și ignorat de git).
- Protecție la boți (2026-12-17): id-uri/date inexistente primesc 404 dintr-o listă ținută 5 min în cache, fără interogare în Neon
  (`mayExistStory`, `mayExistDigest` în `web/lib/data.ts`); regulă firewall Vercel `rate-limit-pagini-dinamice`
  (300 cereri/min per IP pe `/story` și `/arhiva`, blocare 1 min; se vede cu `vercel firewall rules list`).
  Un IP care depășește limita primește 403/429 pe tot site-ul pe durata blocării (confirmat la test).
- Audit (2026-12-17): reparate `/story/<număr uriaș>` (500 → 404), anteturi de securitate (CSP, nosniff, X-Frame-Options,
  Referrer-Policy, Permissions-Policy), `site_reader` nu mai poate citi `articles.full_text`/`embedding` (grant pe coloane),
  titluri de tab pe fiecare pagină, meniu derulabil pe ecrane înguste, `robots.txt`, slug recuperat din „Nume (slug)”.
  Rămase: `npm audit` și `pip-audit` curate; injecție de prompt prin articole redusă doar prin instrucțiuni + validarea citatelor.
- Pragul 0,95 de continuitate a fost ales pe un singur caz clar; de revăzut după câteva zile de date.
- Rularea cu update-uri a costat 0,068 USD (față de ~0,04); de urmărit în `runs`.
- Bara stânga/centru/dreapta e hașurată („neîncadrate”) până se completează `lean` în `config/sources.yaml`.
- Cost: ~0,04 USD/zi pentru 5 povești (≈1,5 USD/lună, sub plafonul de 4 USD).
- Faza 7: `gemini-embedding-2` cere câte un `Content` per text (altfel un singur vector).
- Thinking per model: câmpul `thinking` din `config/pricing.yaml`.
