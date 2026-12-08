# Question log

Every question asked of cited-brain, and whether the shelf indexes or `retrieve.py ask` answered it. This log decides whether the graph earns its keep (see `AGENTS.md`).

How to score:
- **indexes**: shelf `_index.md` files, then one note. Yes if the note holds the answer.
- **retrieve.py ask**: the 10 ranked facts it prints. Yes if every fact the answer needs is in the list and no false fact outranks it. The numbers are ranks.

## 2026-12-06 - test run on sample data (handoff step 10)

Asked by Claude at the owner's request, not by the owner. The graph holds one capture: 21 Adventure Time facts in one note (`topics/adventure-time.md`), extracted by `cited-brain-qwen2.5:7b`.

| # | Type | Question | Expected | Indexes | retrieve.py ask |
|---|---|---|---|---|---|
| 1 | lookup | Who created Adventure Time? | Pendleton Ward | yes | partial: right at 2, false "Frederator Studios created Adventure Time" at 1 |
| 2 | lookup | Who voices Marceline the Vampire Queen? | Olivia Olson | yes | yes, 1 |
| 3 | lookup | How many episodes of Adventure Time are there? | 283 (10 seasons) | yes | no: fact never extracted |
| 4 | lookup | When did Adventure Time air on Cartoon Network? | 2010-04-05 to 2018-09-03 | yes | no: fact never extracted |
| 5 | lookup | Who rules the Candy Kingdom? | Princess Bubblegum | yes | yes, 1 |
| 6 | two-hop | Which Adventure Time voice actor also voices SpongeBob? | Tom Kenny (the Ice King) | yes, 2 lines | yes, 1 and 8 |
| 7 | two-hop | Who voices Simon Petrikov? | Tom Kenny (Simon became the Ice King) | yes, 2 lines | no: Ice King = Simon Petrikov never extracted |
| 8 | two-hop | Which Adventure Time crew member went on to create their own Cartoon Network show? | Rebecca Sugar, Steven Universe | yes, 2 lines | yes, 5 and 7 |
| 9 | two-hop | What else does Jake the Dog's voice actor voice? | Bender in Futurama (John DiMaggio) | yes, 2 lines | yes, 1 and 6 |
| 10 | two-hop | Who looked after Marceline as a child, and who did he become? | Simon Petrikov, who became the Ice King | yes, 2 lines | partial: first half at 1; second half never extracted; false Jake-Simon fact at 2 |

Totals: indexes 10 of 10. `retrieve.py ask` 5 yes, 2 partial, 3 no (lookups 2 of 5, two-hop 3 of 5). Each ask took about 1 s.

Reading: with one note, the index route is the same as reading that note, so it cannot lose. All 3 misses and both partials come from extraction: facts never extracted, or false facts added. The test the graph has to pass is two-hop questions whose facts sit in different notes, which needs real captures across `people/`, `areas/` and `topics/`.
