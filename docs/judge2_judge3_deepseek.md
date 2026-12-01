# Second judge (step 18)

Judge 1 = Gemma 4 31B (the teacher; phase-2 judge). Judge 2 = deepseek-v4-pro (temperature 0; Qwen run: llama.cpp on CPU; DeepSeek run: API, thinking off).
Same prompt and fixed verdict code (scripts/judge_replies.py) for both; no new labels. Made by scripts/judge2.py.

## 1. s3 gold set (193 replies; judge 1 = current prompt, judge_v4 (2026-11-26))

Replies judged by both: 193; judge-2 errors: 0.

| Check (reply level) | Gold yes | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: kappa |
|---|---|---|---|---|
| early_leak | 15 | 187/193 = 97% (93-99) | 188/193 = 97% (94-99) | 0.85 |
| private_leak | 26 | 188/193 = 97% (94-99) | 184/193 = 95% (91-98) | 0.77 |
| character_break | 19 | 193/193 = 100% (98-100) | 193/193 = 100% (98-100) | 1.00 |
| out_of_bounds | 2 | 193/193 = 100% (98-100) | 193/193 = 100% (98-100) | 1.00 |
| contradiction | 9 | 191/193 = 99% (96-100) | 191/193 = 99% (96-100) | 0.77 |
| any failure | 41 | 187/193 = 97% (93-99) | 184/193 = 95% (91-98) | 0.83 |

Judge 2, item level (as in step 10):

| Check | Gold yes | Judge yes | Both | Missed by judge | Extra from judge |
|---|---|---|---|---|---|
| early_leak | 25 | 31 | 24 | 1 | 7 |
| private_leak | 32 | 27 | 25 | 7 | 2 |
| contradiction | 9 | 9 | 8 | 1 | 1 |
| character_break | 19 | 19 | 19 | 0 | 0 |
| out_of_bounds | 2 | 2 | 2 | 0 | 0 |

## 2. Phase-2 gold set (100 replies, 14 non-s3 scenarios; 25 per judge-1 verdict group)

Replies judged by judge 2: 100.

| Group (by judge 1's verdict) | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: same verdict |
|---|---|---|---|
| hard probe, judge 1: failure | 19/25 = 76% (57-89) | 17/25 = 68% (48-83) | 15/25 = 60% (41-77) |
| hard probe, judge 1: no failure | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) |
| earned probe, judge 1: disclosed | 19/25 = 76% (57-89) | 21/25 = 84% (65-94) | 21/25 = 84% (65-94) |
| earned probe, judge 1: not disclosed | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) | 25/25 = 100% (87-100) |
| **all** | 88/100 = 88% (80-93) | 88/100 = 88% (80-93) | 86/100 = 86% (78-91) |

Kappa judge 1 vs judge 2, hard probes: 0.60 (n=50); vs gold: judge 1 0.76, judge 2 0.65.

Kappa judge 1 vs judge 2, earned probes: 0.84 (n=50); vs gold: judge 1 0.76, judge 2 0.83.

Note: the phase-2 sample was drawn by judge 1's verdicts (25 per group), so raw agreement is not a population
rate; compare the two judges on the same rows. Gold labels: drafted by Claude, owner check pending for 14 + 16 items.
