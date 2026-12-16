# Lecția 0 — Mediul și conturile

## Ce am construit
Am verificat uneltele, am instalat Python 3.12 și `neonctl`, și am autentificat `gh`, `neonctl` și `vercel`.
Proiectul Neon (Frankfurt) este legat de folderul acesta.

## Conceptele
- **git** ține istoricul codului pe calculatorul tău; **GitHub** este copia din cloud.
- **CLI vs. interfață web:** `gh`, `neonctl` și `vercel` fac din terminal ce ai face cu click-uri.
  Comenzile se pot repeta, verifica și automatiza.
- **Cont web ≠ CLI autentificat:** să fii logat în browser nu autentifică terminalul.
  Fiecare CLI își păstrează propriul token.
- **Conexiune pooled:** `DATABASE_URL` trece printr-un intermediar care refolosește conexiunile,
  util pentru programe scurte și pentru site.

## De ce așa
- Python 3.12, nu 3.9 din macOS: aceeași versiune o vom folosi și în GitHub Actions.
- `neon init --no-config`: fără fișiere `npm` într-un proiect Python.

## Cum rulezi / cum verifici
    python3.12 --version
    gh auth status
    neonctl me
    vercel whoami

## Experimente
1. Rulează `neonctl projects list` și compară cu consola web Neon.
2. Rulează `git check-ignore -v .env.local` ca să vezi ce regulă ascunde fișierul cu secrete.
