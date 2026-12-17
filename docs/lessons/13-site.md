# Lecția 13 — Site-ul pe Vercel

## Ce am construit
`web/` (Next.js 16, App Router, Tailwind), rolul Postgres `site_reader` și proiectul Vercel `redactie`.

## Conceptele
- **Server components:** paginile se execută pe server și citesc direct din bază; browserul primește HTML.
- **`revalidate = 3600`:** pagina se regenerează cel mult o dată pe oră.
- **Privilegiul minim:** site-ul se conectează ca `site_reader`, care poate doar `SELECT` pe 6 tabele
  (`scripts/create_site_reader.py`). Chiar dacă URL-ul ar scăpa, nimeni nu poate scrie sau citi `runs` și sesiunile.
- **Pagina decide schema:** fiecare secțiune a paginii unei povești vine dintr-un câmp al schemelor:

| secțiune | sursă |
|---|---|
| Ce spun toți | `Comparison.shared_facts`; „confirmat de X/Y” e calculat în pagină |
| Unde diferă | `Comparison.divergences` (citate verificate) |
| Cum au titrat | titlurile din RSS (tabelul `articles`), nu din model |
| Ce lipsește | `Comparison.omissions` |
| Detectorul de BS | `BSReport.flags` (citat verificat + link) |
| Bara de surse / blindspot | calculate în cod (`blindspot.py`) |

## Diferențe față de plan
- Next.js 16 pornește cu `cacheComponents`, incompatibil cu `export const revalidate`; l-am oprit.
- `Root Directory = web` și framework-ul Next.js s-au setat prin `vercel api`, după ce Vercel a detectat greșit FastAPI.
- `vercel link` nu a putut conecta repo-ul GitHub; vezi `PROGRESS.md`.

## Ce afișează site-ul și ce nu
Titluri, linkuri, citate de maximum 30 de cuvinte și analize proprii. Textul articolelor rămâne în bază.
Fiecare pagină are mențiunea „analiză generată automat”.

## Cum rulezi
    cd web && npm run dev
    vercel --prod          # din rădăcina proiectului

## Experimente
1. Schimbă bara din `components/OwnerBar.tsx` într-un text simplu.
2. Încearcă `/story/999` și citește de unde vine 404.
