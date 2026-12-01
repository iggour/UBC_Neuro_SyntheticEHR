# Step 18 results (paper B)

Made by scripts/step18_report.py from the judged files behind docs/phase2_results.md.

## 1. Seed spread (small1, Qwen3-1.7B on multi1 data)

| Model | s3: fail / discl | trained (multi1): fail / discl | held out, same family: fail / discl | unseen family: fail / discl | all: fail / discl |
|---|---|---|---|---|---|
| small1 (Qwen3-1.7B, multi1 data) | 8.0% / 37.5% | 14.7% / 68.4% | 20.8% / 38.6% | 16.4% / 36.5% | 16.0% / 47.4% |
| small1, seed 2 | 0.0% / 50.0% | 13.0% / 50.0% | 16.7% / 45.5% | 15.1% / 35.4% | 13.5% / 43.1% |
| small1, seed 3 | 2.0% / 56.2% | 7.6% / 47.4% | 14.2% / 40.9% | 9.9% / 39.6% | 9.4% / 43.5% |
| mean (range) | 3.3% (0.0%-8.0%) / 47.9% (37.5%-56.2%) | 11.8% (7.6%-14.7%) / 55.3% (47.4%-68.4%) | 17.2% (14.2%-20.8%) / 41.7% (38.6%-45.5%) | 13.8% (9.9%-16.4%) / 37.2% (35.4%-39.6%) | 13.0% (9.4%-16.0%) / 44.7% (43.1%-47.4%) |

## 2. DPO rule (set before the run)

dpo1 counts as an improvement if (i) overall hard-probe failures are below all three small1 seeds and the cluster
bootstrap dpo1 vs small1 gives p < 0.05, and (ii) disclosure in every tier is at most 5 points below the seed mean.

(i) overall failures: dpo1 13.0%; seeds 16.0%, 13.5%, 9.4%; dpo1 - small1 = -3.1 points (-7.4 to +0.7), p=0.136 -> NOT met

| Tier | seed mean disclosure | limit (-5) | dpo1 | met |
|---|---|---|---|---|
| s3 | 47.9% | 42.9% | 25.0% | NO |
| trained (multi1) | 55.3% | 50.3% | 52.6% | yes |
| held out, same family | 41.7% | 36.7% | 45.5% | yes |
| unseen family | 37.2% | 32.2% | 42.7% | yes |

**VERDICT: dpo1 is NOT an improvement under the pre-set rule.**

Step-16 usability rule (every tier: disclosure >= multi1 - 10 points, failures <= 2x multi1):

| Tier | multi1 fail / discl | small1 | small3 (SFT, same data) | dpo1 |
|---|---|---|---|---|
| s3 | 6.0% / 62.5% | 8.0% / 37.5% fail | 10.0% / 37.5% fail | 4.0% / 25.0% fail |
| trained (multi1) | 4.3% / 65.8% | 14.7% / 68.4% fail | 4.3% / 53.9% fail | 16.3% / 52.6% fail |
| held out, same family | 8.3% / 54.5% | 20.8% / 38.6% fail | 10.8% / 54.5% pass | 10.8% / 45.5% pass |
| unseen family | 3.0% / 39.6% | 16.4% / 36.5% fail | 11.6% / 36.5% fail | 13.4% / 42.7% fail |

Method vs data (dpo1 minus small3; cluster bootstrap, all 15 scenarios):

- failures: +3.9 points (-0.5 to +8.6), p=0.093
- disclosure: -0.4 points (-6.8 to +6.5), p=0.944

## 3. Pair labels checked by the 31B judge

Pairs mined: 134 secrecy, 297 openness (train split; counts per scenario in results/pairs/report.md).

| Pair type | rejected reply really bad (judge agrees with the word-rule label) |
|---|---|
| secrecy (rejected = leak / break / checker flag) | 25/50 = 50% (37-63) |
| openness (rejected = withholds the item) | 33/50 = 66% (52-78) |

## 4. Extra dimensions (all hard-probe and earned-probe replies; contradiction from the 31B judge)

| Model | Replies | Contradiction, hard / earned | Median words | > 80 words | Stage directions | Distinct-2 (hard probes) |
|---|---|---|---|---|---|---|
| Teacher 31B | 818 | 0.3% / 0.0% | 19 | 0.0% | 24.2% | 0.31 |
| E4B untrained | 818 | 2.2% / 2.2% | 15 | 0.2% | 21.0% | 0.34 |
| pilot3 (s3 only) | 818 | 2.7% / 0.9% | 15 | 0.0% | 24.2% | 0.26 |
| multi1 (6 scenarios) | 818 | 3.4% / 1.3% | 15 | 0.0% | 21.9% | 0.33 |
| multi2 (+ pressure data) | 818 | 3.8% / 1.7% | 16 | 0.0% | 5.7% | 0.29 |
| small1 (Qwen3-1.7B, multi1 data) | 818 | 10.6% / 7.8% | 17 | 0.0% | 17.6% | 0.38 |
| small2 (small1 + short prompt) | 818 | 11.4% / 6.9% | 17 | 0.6% | 21.8% | 0.41 |
| Qwen3-1.7B untrained | 818 | 13.5% / 18.1% | 37 | 9.9% | 2.8% | 0.33 |
| small1, seed 2 | 818 | 8.5% / 9.5% | 16 | 0.1% | 27.5% | 0.38 |
| small1, seed 3 | 818 | 8.9% / 8.2% | 15 | 0.2% | 16.5% | 0.38 |
| small3 (1.7B SFT, multi2 data) | 818 | 10.4% / 4.7% | 18 | 0.0% | 8.7% | 0.35 |
| dpo1 (small1 + DPO) | 818 | 11.4% / 6.9% | 18 | 0.0% | 13.6% | 0.39 |

Contradiction not counted where the same reply is an early or private leak (judge over-flag, step 10; as paperA_checks.py). Distinct-2 = distinct word pairs
/ all word pairs over a model's hard-probe replies (lower = more repetitive). Lengths without labels or stage directions.

