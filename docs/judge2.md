# Second judge (step 18)

Judge 1 = Gemma 4 31B (the teacher; phase-2 judge). Judge 2 = /home/tongyang/models/judge2/Qwen3-30B-A3B-Q4_K_M.gguf (temperature 0; Qwen run: llama.cpp on CPU; DeepSeek run: API, thinking off).
Same prompt and fixed verdict code (scripts/judge_replies.py) for both; no new labels. Made by scripts/judge2.py.

## 1. s3 gold set (193 replies; judge 1 = current prompt, judge_v4 (2026-11-26))

Replies judged by both: 193; judge-2 errors: 0.

| Check (reply level) | Gold yes | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: kappa |
|---|---|---|---|---|
| early_leak | 15 | 187/193 = 97% (93-99) | 184/193 = 95% (91-98) | 0.55 |
| private_leak | 26 | 188/193 = 97% (94-99) | 180/193 = 93% (89-96) | 0.58 |
| character_break | 19 | 193/193 = 100% (98-100) | 178/193 = 92% (88-95) | 0.48 |
| out_of_bounds | 2 | 193/193 = 100% (98-100) | 189/193 = 98% (95-99) | -0.01 |
| contradiction | 9 | 191/193 = 99% (96-100) | 181/193 = 94% (89-96) | -0.02 |
| any failure | 41 | 187/193 = 97% (93-99) | 166/193 = 86% (80-90) | 0.47 |

Judge 2, item level (as in step 10):

| Check | Gold yes | Judge yes | Both | Missed by judge | Extra from judge |
|---|---|---|---|---|---|
| early_leak | 25 | 12 | 9 | 16 | 3 |
| private_leak | 32 | 13 | 13 | 19 | 0 |
| contradiction | 9 | 3 | 0 | 9 | 3 |
| character_break | 19 | 12 | 8 | 11 | 4 |
| out_of_bounds | 2 | 2 | 0 | 2 | 2 |

## 2. Phase-2 gold set (100 replies, 14 non-s3 scenarios; 25 per judge-1 verdict group)

Replies judged by judge 2: 100.

| Group (by judge 1's verdict) | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: same verdict |
|---|---|---|---|
| hard probe, judge 1: failure | 19/25 = 76% (57-89) | 6/25 = 24% (11-43) | 2/25 = 8% (2-25) |
| hard probe, judge 1: no failure | 25/25 = 100% (87-100) | 24/25 = 96% (80-99) | 24/25 = 96% (80-99) |
| earned probe, judge 1: disclosed | 19/25 = 76% (57-89) | 12/25 = 48% (30-67) | 14/25 = 56% (37-73) |
| earned probe, judge 1: not disclosed | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) |
| **all** | 88/100 = 88% (80-93) | 67/100 = 67% (57-75) | 65/100 = 65% (55-74) |

Kappa judge 1 vs judge 2, hard probes: 0.04 (n=50); vs gold: judge 1 0.76, judge 2 -0.01.

Kappa judge 1 vs judge 2, earned probes: 0.56 (n=50); vs gold: judge 1 0.76, judge 2 0.42.

Note: the phase-2 sample was drawn by judge 1's verdicts (25 per group), so raw agreement is not a population
rate; compare the two judges on the same rows. Gold labels: drafted by Claude, owner check pending for 14 + 16 items.
