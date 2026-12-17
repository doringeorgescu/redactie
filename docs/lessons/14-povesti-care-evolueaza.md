# Lecția 14 — Povești care evoluează

## Ce am construit
O poveste de azi se leagă de povestea de ieri (sau din ultimele 3 zile) când vorbesc despre același
eveniment. Un agent nou, `update_writer`, compară cele două versiuni și scrie nota „Update”.
Pe site apare o căsuță pe pagina poveștii și o etichetă „Update” pe card.

## Conceptele
- **Memorie pe termen lung vs. sesiune.** Sesiunea ADK (`state`, evenimente) trăiește cât o analiză.
  Memoria între zile trebuie să stea în altă parte. ADK are `MemoryService` pentru asta.
- **Alegerea: embeddings în Postgres, nu `MemoryService`.** Întrebarea „e aceeași poveste?” are un
  răspuns calculabil: cosinusul dintre centroidul poveștii de azi și cel al poveștilor vechi
  ([redactie/continuity.py](../../redactie/continuity.py)). Vectorii există deja din Faza 7, deci costă 0
  și e determinist, testabil. `MemoryService` ar fi adăugat un apel de model (sau un index) pentru
  ceva ce putem calcula direct. E aceeași regulă ca în tot proiectul: agent doar unde e nevoie de limbaj.
- **Ce rămâne pentru model:** doar partea de limbaj, adică ce s-a schimbat. Agentul
  ([update_writer](../../redactie/agents/update_writer/agent.py)) primește ambele rezumate și faptele
  comune în `state`, cu `{previous?}` / `{current?}` în instrucțiune și `output_schema=StoryUpdate`.
  `changed=false` înseamnă că nu salvăm nimic, deci diferențele de formulare nu devin „noutăți”.
- **Un agent apelat condiționat.** `story_team` rulează mereu; `update_writer` rulează separat, din
  [pipeline.py](../../redactie/pipeline.py) (`write_update`), doar dacă `stories.previous_story_id`
  e setat. Poveștile fără trecut nu costă nimic în plus.
- **Schema:** coloana `stories.previous_story_id` și un nou `kind='update'` în `analyses`.

## De ce așa — pragul
Cosinusul între centroizi are o valoare de bază mare: două povești **diferite** ies la 0,81–0,92.
Un prag intuitiv ca 0,80 ar fi legat totul de tot. Am testat pe datele reale, cu „ieri” simulat
(articolele mai vechi de 10 ore) față de grupurile complete de azi:

| Caz | Similaritate |
|---|---|
| aceeași poveste (autostrada) | 0,983 |
| cea mai apropiată poveste diferită | 0,82–0,92 |

Am ales **0,95**, între cele două. Atenție: am găsit un singur caz clar de continuare, deci pragul
trebuie revăzut când se adună mai multe zile de date. Pe prima rulare reală, 2 din 5 povești s-au
legat de ieri (cu sumele lor: 1,0 pentru aceleași articole).

## Cum rulezi / verifici
```
python -m redactie.db init        # coloana și constrângerea nouă (idempotent)
pytest tests/test_continuity.py
PYTHONPATH=. python scripts/run_daily.py
```
Apoi în Neon: `SELECT id, previous_story_id FROM stories;` și `SELECT * FROM analyses WHERE kind='update';`

## Experimente
1. Schimbă `MIN_SIMILARITY` în `continuity.py` la 0,90 și rulează simularea: ce povești se leagă greșit?
2. Mărește `LOOKBACK_DAYS` la 7: apar legături la povești vechi, care continuă săptămâni întregi.
3. În instrucțiunea `update_writer` cere „maximum o propoziție” și compară nota.

## Diferențe față de plan
Nu am folosit `MemoryService` (vezi „Alegerea”). Costul unei rulări cu 2 update-uri a fost 0,068 USD
(față de ~0,04 fără), deci ~2 apeluri în plus nu schimbă bugetul lunar semnificativ, dar de urmărit.
