# Lecția 10 — Evaluarea detectorului de BS

## Ce am construit
`evals/bs_cases.json` (10 cazuri) și `evals/run_bs_eval.py`.

## Conceptele
- Un agent nu se testează cu „rezultatul e exact X”: răspunsul variază. Măsurăm pe multe cazuri.
- **Precizie:** din alarmele date, câte sunt reale. **Recall:** din problemele reale, câte sunt prinse.
- **Capcane:** texte corecte care tentează modelul (o funcție schimbată, o dată „recentă”).

## Scoruri (fiecare caz rulat de 2 ori, 16.12.2026)
| versiune | precizie | recall | observație |
|---|---|---|---|
| referință | 75% | 75% | „titlu vs. conținut” 0% |
| „caută mai atent titlurile” | 57% | 75% | **mai rău**, anulată |
| „un singur fragment în citat” | 73% | 100% | alarme false rămase: titlu (25% precizie) |

## Ce am învățat
- Problema „titlului” nu era de atenție: detectorul îl găsea, dar lipea două fragmente în citat,
  iar verificarea din cod îl elimina. **Uită-te la ce produce fiecare pas înainte să schimbi promptul.**
- O modificare care „sună bine” poate înrăutăți scorul. De aceea măsurăm înainte și după.

## Limite
- 10 cazuri scurte, construite de mine; instrucțiunile au fost ajustate pe aceleași cazuri,
  deci scorul e optimist. Poți verifica etichetele (🛑 C4, opțional).
- `adk eval` compară traiectorii de unelte și răspunsuri cu referințe. Aici ne interesează categoriile
  dintr-un JSON, deci un script de 100 de linii e mai clar.

## Cum rulezi
    .venv/bin/python -m evals.run_bs_eval 2      # costă circa 0,02 USD

## Experimente
1. Adaugă un caz propriu în `bs_cases.json`.
2. Scoate interdicția de a folosi cunoștințele proprii și urmărește capcanele.
