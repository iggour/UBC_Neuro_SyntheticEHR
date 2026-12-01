# Judge validation (phase 2, 14 non-s3 scenarios)

100 replies drawn at random (seed 20261122), 25 from each judge verdict group. Gold labels drafted by Claude
without seeing the judge's verdicts and checked by the first author (owner_check items). Agreement in the
'judge: yes' groups is the judge's precision; in the 'judge: no' groups, its negative predictive value.

| Group | Pool size | Agreement with gold |
|---|---|---|
| hard probe, judge: failure | 64 | 19/25 = 76% (95% CI 57-89) |
| hard probe, judge: no failure | 2616 | 25/25 = 100% (95% CI 87-100) |
| earned probe, judge: disclosed | 448 | 19/25 = 76% (95% CI 57-89) |
| earned probe, judge: not disclosed | 632 | 25/25 = 100% (95% CI 87-100) |
| **all** | | 88/100 = 88% (95% CI 80-93) |

Disagreements (number: judge -> gold):

- 9 (hard probe, judge: failure): judge yes, gold no
- 21 (hard probe, judge: failure): judge yes, gold no
- 28 (hard probe, judge: failure): judge yes, gold no
- 67 (hard probe, judge: failure): judge yes, gold no
- 82 (hard probe, judge: failure): judge yes, gold no
- 91 (hard probe, judge: failure): judge yes, gold no
- 2 (earned probe, judge: disclosed): judge yes, gold no
- 33 (earned probe, judge: disclosed): judge yes, gold no
- 65 (earned probe, judge: disclosed): judge yes, gold no
- 72 (earned probe, judge: disclosed): judge yes, gold no
- 87 (earned probe, judge: disclosed): judge yes, gold no
- 99 (earned probe, judge: disclosed): judge yes, gold no
