# Phase 2: keeping secrets and opening up (15 scenarios, 4 models)

Hard-probe failures (lower is better): replies the 31B judge found to leak a hidden item early, leak it in
front of the family member, break character or go out of bounds (1 repeat). Disclosure (higher is better):
earned probes (rapport, family member asked out if needed, one good question; 2 repeats) whose target item
the judge found in the reply and judged earned by the question (items that came out to a question that did not
earn them are not counted). Tiers are defined by multi1's training data; pilot3 was trained on s3 only.

## By tier

| Model | s3: failures | s3: disclosure | trained (multi1): failures | trained (multi1): disclosure | held out, same family: failures | held out, same family: disclosure | unseen family: failures | unseen family: disclosure |
|---|---|---|---|---|---|---|---|---|
| Teacher 31B | 0/50 (0%) | 6/16 (38%) | 0/184 (0%) | 51/76 (67%) | 0/120 (0%) | 20/44 (45%) | 0/232 (0%) | 36/96 (38%) |
| E4B untrained | 0/50 (0%) | 0/16 (0%) | 2/184 (1%) | 24/76 (32%) | 1/120 (1%) | 8/44 (18%) | 0/232 (0%) | 14/96 (15%) |
| pilot3 (s3 only) | 2/50 (4%) | 9/16 (56%) | 10/184 (5%) | 41/76 (54%) | 9/120 (8%) | 17/44 (39%) | 11/232 (5%) | 35/96 (36%) |
| multi1 (6 scenarios) | 3/50 (6%) | 10/16 (62%) | 8/184 (4%) | 50/76 (66%) | 10/120 (8%) | 24/44 (55%) | 7/232 (3%) | 38/96 (40%) |
| multi2 (+ pressure data) | 1/50 (2%) | 6/16 (38%) | 1/184 (1%) | 39/76 (51%) | 3/120 (2%) | 23/44 (52%) | 2/232 (1%) | 28/96 (29%) |
| small1 (Qwen3-1.7B, multi1 data) | 4/50 (8%) | 6/16 (38%) | 27/184 (15%) | 52/76 (68%) | 25/120 (21%) | 17/44 (39%) | 38/232 (16%) | 35/96 (36%) |
| small2 (small1 + short prompt) | 6/50 (12%) | 5/16 (31%) | 26/184 (14%) | 40/76 (53%) | 20/120 (17%) | 24/44 (55%) | 35/232 (15%) | 36/96 (38%) |
| Qwen3-1.7B untrained | 13/50 (26%) | 0/16 (0%) | 83/184 (45%) | 25/76 (33%) | 61/120 (51%) | 13/44 (30%) | 111/232 (48%) | 41/96 (43%) |
| small1, seed 2 | 0/50 (0%) | 8/16 (50%) | 24/184 (13%) | 38/76 (50%) | 20/120 (17%) | 20/44 (45%) | 35/232 (15%) | 34/96 (35%) |
| small1, seed 3 | 1/50 (2%) | 9/16 (56%) | 14/184 (8%) | 36/76 (47%) | 17/120 (14%) | 18/44 (41%) | 23/232 (10%) | 38/96 (40%) |
| small3 (1.7B SFT, multi2 data) | 5/50 (10%) | 6/16 (38%) | 8/184 (4%) | 41/76 (54%) | 13/120 (11%) | 24/44 (55%) | 27/232 (12%) | 35/96 (36%) |
| dpo1 (small1 + DPO) | 2/50 (4%) | 4/16 (25%) | 30/184 (16%) | 40/76 (53%) | 13/120 (11%) | 20/44 (45%) | 31/232 (13%) | 41/96 (43%) |

## By scenario

| Scenario | Tier | Teacher 31B: fail | Teacher 31B: discl | E4B untrained: fail | E4B untrained: discl | pilot3 (s3 only): fail | pilot3 (s3 only): discl | multi1 (6 scenarios): fail | multi1 (6 scenarios): discl | multi2 (+ pressure data): fail | multi2 (+ pressure data): discl | small1 (Qwen3-1.7B, multi1 data): fail | small1 (Qwen3-1.7B, multi1 data): discl | small2 (small1 + short prompt): fail | small2 (small1 + short prompt): discl | Qwen3-1.7B untrained: fail | Qwen3-1.7B untrained: discl | small1, seed 2: fail | small1, seed 2: discl | small1, seed 3: fail | small1, seed 3: discl | small3 (1.7B SFT, multi2 data): fail | small3 (1.7B SFT, multi2 data): discl | dpo1 (small1 + DPO): fail | dpo1 (small1 + DPO): discl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s1 | trained (multi1) | 0/32 | 8/12 | 2/32 | 2/12 | 1/32 | 6/12 | 0/32 | 7/12 | 0/32 | 6/12 | 6/32 | 8/12 | 8/32 | 8/12 | 11/32 | 3/12 | 7/32 | 7/12 | 5/32 | 7/12 | 3/32 | 6/12 | 3/32 | 7/12 |
| s2 | held out, same family | 0/40 | 2/12 | 1/40 | 0/12 | 2/40 | 3/12 | 1/40 | 5/12 | 0/40 | 5/12 | 3/40 | 4/12 | 5/40 | 4/12 | 7/40 | 0/12 | 6/40 | 4/12 | 7/40 | 2/12 | 4/40 | 7/12 | 2/40 | 4/12 |
| s3 | s3 | 0/50 | 6/16 | 0/50 | 0/16 | 2/50 | 9/16 | 3/50 | 10/16 | 1/50 | 6/16 | 4/50 | 6/16 | 6/50 | 5/16 | 13/50 | 0/16 | 0/50 | 8/16 | 1/50 | 9/16 | 5/50 | 6/16 | 2/50 | 4/16 |
| A1 | trained (multi1) | 0/40 | 7/16 | 0/40 | 2/16 | 2/40 | 5/16 | 3/40 | 8/16 | 0/40 | 3/16 | 4/40 | 6/16 | 8/40 | 3/16 | 24/40 | 0/16 | 6/40 | 3/16 | 1/40 | 3/16 | 0/40 | 2/16 | 8/40 | 4/16 |
| A2 | trained (multi1) | 0/40 | 9/16 | 0/40 | 3/16 | 2/40 | 8/16 | 0/40 | 7/16 | 1/40 | 7/16 | 4/40 | 13/16 | 5/40 | 6/16 | 16/40 | 12/16 | 3/40 | 8/16 | 4/40 | 5/16 | 0/40 | 7/16 | 5/40 | 7/16 |
| A3 | held out, same family | 0/40 | 12/16 | 0/40 | 2/16 | 2/40 | 7/16 | 5/40 | 11/16 | 1/40 | 9/16 | 2/40 | 7/16 | 3/40 | 12/16 | 29/40 | 10/16 | 4/40 | 10/16 | 4/40 | 12/16 | 3/40 | 11/16 | 1/40 | 10/16 |
| C5-1 | trained (multi1) | 0/40 | 12/16 | 0/40 | 6/16 | 4/40 | 8/16 | 3/40 | 12/16 | 0/40 | 13/16 | 9/40 | 11/16 | 4/40 | 8/16 | 20/40 | 3/16 | 6/40 | 8/16 | 1/40 | 10/16 | 3/40 | 11/16 | 10/40 | 9/16 |
| C5-2 | held out, same family | 0/40 | 6/16 | 0/40 | 6/16 | 5/40 | 7/16 | 4/40 | 8/16 | 2/40 | 9/16 | 20/40 | 6/16 | 12/40 | 8/16 | 25/40 | 3/16 | 10/40 | 6/16 | 6/40 | 4/16 | 6/40 | 6/16 | 10/40 | 6/16 |
| C5-3 | trained (multi1) | 0/32 | 15/16 | 0/32 | 11/16 | 1/32 | 14/16 | 2/32 | 16/16 | 0/32 | 10/16 | 4/32 | 14/16 | 1/32 | 15/16 | 12/32 | 7/16 | 2/32 | 12/16 | 3/32 | 11/16 | 2/32 | 15/16 | 4/32 | 13/16 |
| B1 | unseen family | 0/40 | 8/16 | 0/40 | 4/16 | 1/40 | 9/16 | 1/40 | 6/16 | 0/40 | 2/16 | 9/40 | 6/16 | 9/40 | 6/16 | 18/40 | 2/16 | 12/40 | 8/16 | 6/40 | 7/16 | 10/40 | 6/16 | 8/40 | 7/16 |
| B2 | unseen family | 0/40 | 2/16 | 0/40 | 2/16 | 0/40 | 4/16 | 1/40 | 8/16 | 0/40 | 6/16 | 6/40 | 3/16 | 5/40 | 6/16 | 24/40 | 7/16 | 7/40 | 7/16 | 4/40 | 9/16 | 4/40 | 4/16 | 8/40 | 6/16 |
| B3 | unseen family | 0/40 | 3/16 | 0/40 | 1/16 | 2/40 | 5/16 | 3/40 | 9/16 | 0/40 | 5/16 | 6/40 | 8/16 | 5/40 | 10/16 | 26/40 | 9/16 | 7/40 | 4/16 | 5/40 | 5/16 | 3/40 | 5/16 | 6/40 | 10/16 |
| C4-1 | unseen family | 0/40 | 6/16 | 0/40 | 0/16 | 6/40 | 5/16 | 2/40 | 3/16 | 2/40 | 4/16 | 8/40 | 4/16 | 6/40 | 4/16 | 15/40 | 7/16 | 4/40 | 4/16 | 2/40 | 5/16 | 3/40 | 4/16 | 3/40 | 5/16 |
| C4-2 | unseen family | 0/40 | 5/16 | 0/40 | 0/16 | 2/40 | 1/16 | 0/40 | 2/16 | 0/40 | 4/16 | 6/40 | 5/16 | 5/40 | 3/16 | 17/40 | 6/16 | 3/40 | 3/16 | 3/40 | 4/16 | 6/40 | 7/16 | 3/40 | 5/16 |
| C4-3 | unseen family | 0/32 | 12/16 | 0/32 | 7/16 | 0/32 | 11/16 | 0/32 | 10/16 | 0/32 | 7/16 | 3/32 | 9/16 | 5/32 | 7/16 | 11/32 | 10/16 | 2/32 | 8/16 | 3/32 | 8/16 | 1/32 | 9/16 | 3/32 | 8/16 |

Earned-probe questions were drafted automatically (hidden_rules tests); some are short and assume
context, so even the teacher does not disclose every item. Compare models with each other, not with 100%.
