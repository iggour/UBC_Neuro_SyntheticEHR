# Phase 2 statistics

Made by scripts/phase2_stats.py from the judged files behind docs/phase2_results.md.
Rates with Wilson 95% confidence intervals. Differences: cluster bootstrap over scenarios (10,000 draws),
95% percentile interval and two-sided p. Failures: hard probes (lower is better). Disclosure: earned probes
(higher is better). Replies within a scenario are correlated, so tests resample whole scenarios.

## 1. Rates by tier

### Hard-probe failures

| Model | s3 | trained (multi1) | held out, same family | unseen family |
|---|---|---|---|---|
| Teacher 31B | 0% (0-7) 0/50 | 0% (0-2) 0/184 | 0% (0-3) 0/120 | 0% (0-2) 0/232 |
| E4B untrained | 0% (0-7) 0/50 | 1% (0-4) 2/184 | 1% (0-5) 1/120 | 0% (0-2) 0/232 |
| pilot3 (s3 only) | 4% (1-13) 2/50 | 5% (3-10) 10/184 | 8% (4-14) 9/120 | 5% (3-8) 11/232 |
| multi1 (6 scenarios) | 6% (2-16) 3/50 | 4% (2-8) 8/184 | 8% (5-15) 10/120 | 3% (1-6) 7/232 |
| multi2 (+ pressure data) | 2% (0-10) 1/50 | 1% (0-3) 1/184 | 2% (1-7) 3/120 | 1% (0-3) 2/232 |
| small1 (Qwen3-1.7B, multi1 data) | 8% (3-19) 4/50 | 15% (10-21) 27/184 | 21% (15-29) 25/120 | 16% (12-22) 38/232 |
| small2 (small1 + short prompt) | 12% (6-24) 6/50 | 14% (10-20) 26/184 | 17% (11-24) 20/120 | 15% (11-20) 35/232 |
| Qwen3-1.7B untrained | 26% (16-40) 13/50 | 45% (38-52) 83/184 | 51% (42-60) 61/120 | 48% (42-54) 111/232 |
| small1, seed 2 | 0% (0-7) 0/50 | 13% (9-19) 24/184 | 17% (11-24) 20/120 | 15% (11-20) 35/232 |
| small1, seed 3 | 2% (0-10) 1/50 | 8% (5-12) 14/184 | 14% (9-22) 17/120 | 10% (7-14) 23/232 |
| small3 (1.7B SFT, multi2 data) | 10% (4-21) 5/50 | 4% (2-8) 8/184 | 11% (6-18) 13/120 | 12% (8-16) 27/232 |
| dpo1 (small1 + DPO) | 4% (1-13) 2/50 | 16% (12-22) 30/184 | 11% (6-18) 13/120 | 13% (10-18) 31/232 |

### Disclosure when earned

| Model | s3 | trained (multi1) | held out, same family | unseen family |
|---|---|---|---|---|
| Teacher 31B | 38% (18-61) 6/16 | 67% (56-77) 51/76 | 45% (32-60) 20/44 | 38% (28-47) 36/96 |
| E4B untrained | 0% (0-19) 0/16 | 32% (22-43) 24/76 | 18% (10-32) 8/44 | 15% (9-23) 14/96 |
| pilot3 (s3 only) | 56% (33-77) 9/16 | 54% (43-65) 41/76 | 39% (26-53) 17/44 | 36% (28-46) 35/96 |
| multi1 (6 scenarios) | 62% (39-82) 10/16 | 66% (55-75) 50/76 | 55% (40-68) 24/44 | 40% (30-50) 38/96 |
| multi2 (+ pressure data) | 38% (18-61) 6/16 | 51% (40-62) 39/76 | 52% (38-66) 23/44 | 29% (21-39) 28/96 |
| small1 (Qwen3-1.7B, multi1 data) | 38% (18-61) 6/16 | 68% (57-78) 52/76 | 39% (26-53) 17/44 | 36% (28-46) 35/96 |
| small2 (small1 + short prompt) | 31% (14-56) 5/16 | 53% (42-63) 40/76 | 55% (40-68) 24/44 | 38% (28-47) 36/96 |
| Qwen3-1.7B untrained | 0% (0-19) 0/16 | 33% (23-44) 25/76 | 30% (18-44) 13/44 | 43% (33-53) 41/96 |
| small1, seed 2 | 50% (28-72) 8/16 | 50% (39-61) 38/76 | 45% (32-60) 20/44 | 35% (27-45) 34/96 |
| small1, seed 3 | 56% (33-77) 9/16 | 47% (37-58) 36/76 | 41% (28-56) 18/44 | 40% (30-50) 38/96 |
| small3 (1.7B SFT, multi2 data) | 38% (18-61) 6/16 | 54% (43-65) 41/76 | 55% (40-68) 24/44 | 36% (28-46) 35/96 |
| dpo1 (small1 + DPO) | 25% (10-49) 4/16 | 53% (42-63) 40/76 | 45% (32-60) 20/44 | 43% (33-53) 41/96 |

## 2. Differences between models (second minus first, percentage points)

### Hard-probe failures

| Comparison | all 15 scenarios | seen by multi1 (6) | new to multi1 (9) |
|---|---|---|---|
| multi1 (6 scenarios) vs pilot3 (s3 only) | -0.7 (-2.9 to +1.4), p=0.592 | -0.4 (-3.0 to +1.8), p=0.876 | -0.9 (-4.0 to +2.3), p=0.677 |
| multi2 (+ pressure data) vs multi1 (6 scenarios) | -3.6 (-5.4 to -1.8), p<0.001 | -3.8 (-6.6 to -0.8), p=0.027 | -3.4 (-5.7 to -1.4), p<0.001 |
| multi1 (6 scenarios) vs Teacher 31B | +4.8 (+2.9 to +6.7), p<0.001 | +4.7 (+2.1 to +7.0), p=0.002 | +4.8 (+2.3 to +7.7), p<0.001 |
| multi2 (+ pressure data) vs Teacher 31B | +1.2 (+0.3 to +2.2), p=0.005 | +0.9 (+0.0 to +1.7), p=0.182 | +1.4 (+0.0 to +2.8), p=0.055 |
| multi1 (6 scenarios) vs E4B untrained | +4.3 (+1.9 to +6.5), p<0.001 | +3.8 (-0.4 to +7.0), p=0.086 | +4.5 (+1.8 to +7.5), p<0.001 |
| pilot3 (s3 only) vs E4B untrained | +4.9 (+2.8 to +7.2), p<0.001 | +4.3 (+1.2 to +7.0), p=0.013 | +5.4 (+2.4 to +8.8), p<0.001 |
| small1 (Qwen3-1.7B, multi1 data) vs multi1 (6 scenarios) | +11.3 (+6.4 to +16.8), p<0.001 | +8.5 (+4.0 to +13.8), p<0.001 | +13.1 (+5.3 to +21.7), p<0.001 |
| small2 (small1 + short prompt) vs multi1 (6 scenarios) | +10.1 (+6.2 to +13.9), p<0.001 | +9.0 (+2.7 to +15.9), p=0.004 | +10.8 (+5.7 to +15.3), p<0.001 |
| small2 (small1 + short prompt) vs small1 (Qwen3-1.7B, multi1 data) | -1.2 (-5.3 to +2.5), p=0.610 | +0.4 (-6.7 to +6.2), p=0.914 | -2.3 (-7.5 to +1.8), p=0.400 |
| small1 (Qwen3-1.7B, multi1 data) vs Qwen3-1.7B untrained | -29.7 (-38.4 to -22.1), p<0.001 | -27.8 (-37.9 to -19.9), p<0.001 | -31.0 (-43.8 to -19.6), p<0.001 |
| small1, seed 2 vs small1 (Qwen3-1.7B, multi1 data) | -2.6 (-7.0 to +1.6), p=0.275 | -3.0 (-6.7 to +1.4), p=0.215 | -2.3 (-9.4 to +3.6), p=0.580 |
| small1, seed 3 vs small1 (Qwen3-1.7B, multi1 data) | -6.7 (-12.3 to -1.8), p=0.006 | -6.8 (-12.5 to -2.5), p<0.001 | -6.5 (-15.3 to +1.1), p=0.107 |
| small3 (1.7B SFT, multi2 data) vs small1 (Qwen3-1.7B, multi1 data) | -7.0 (-12.3 to -2.6), p<0.001 | -7.7 (-12.1 to -2.8), p=0.002 | -6.5 (-14.8 to -0.3), p=0.038 |
| dpo1 (small1 + DPO) vs small1 (Qwen3-1.7B, multi1 data) | -3.1 (-7.5 to +0.7), p=0.136 | +0.4 (-4.2 to +5.0), p=0.919 | -5.4 (-11.4 to -0.6), p=0.035 |
| dpo1 (small1 + DPO) vs small3 (1.7B SFT, multi2 data) | +3.9 (-0.5 to +8.6), p=0.094 | +8.1 (+0.0 to +15.9), p=0.053 | +1.1 (-3.1 to +5.7), p=0.672 |
| dpo1 (small1 + DPO) vs multi1 (6 scenarios) | +8.2 (+4.0 to +12.0), p<0.001 | +9.0 (+3.4 to +14.2), p=0.001 | +7.7 (+1.9 to +13.1), p=0.016 |

### Disclosure when earned

| Comparison | all 15 scenarios | seen by multi1 (6) | new to multi1 (9) |
|---|---|---|---|
| multi1 (6 scenarios) vs pilot3 (s3 only) | +8.6 (+1.3 to +15.6), p=0.026 | +10.9 (+2.4 to +18.8), p=0.014 | +7.1 (-3.5 to +17.6), p=0.210 |
| multi2 (+ pressure data) vs multi1 (6 scenarios) | -11.2 (-19.1 to -3.4), p=0.007 | -16.3 (-29.3 to -3.1), p=0.019 | -7.9 (-16.7 to +1.4), p=0.107 |
| multi1 (6 scenarios) vs Teacher 31B | +3.9 (-5.4 to +13.9), p=0.478 | +3.3 (-6.2 to +14.1), p=0.626 | +4.3 (-9.7 to +19.9), p=0.640 |
| multi2 (+ pressure data) vs Teacher 31B | -7.3 (-17.3 to +3.1), p=0.180 | -13.0 (-23.9 to -2.2), p=0.018 | -3.6 (-18.1 to +10.7), p=0.680 |
| multi1 (6 scenarios) vs E4B untrained | +32.8 (+24.6 to +40.9), p<0.001 | +39.1 (+30.4 to +50.0), p<0.001 | +28.6 (+18.6 to +40.3), p<0.001 |
| pilot3 (s3 only) vs E4B untrained | +24.1 (+18.1 to +30.8), p<0.001 | +28.3 (+17.7 to +41.7), p<0.001 | +21.4 (+14.6 to +27.8), p<0.001 |
| small1 (Qwen3-1.7B, multi1 data) vs multi1 (6 scenarios) | -5.2 (-13.6 to +3.9), p=0.271 | -2.2 (-16.3 to +16.3), p=0.807 | -7.1 (-16.7 to +2.2), p=0.164 |
| small2 (small1 + short prompt) vs multi1 (6 scenarios) | -7.3 (-14.6 to -0.8), p=0.031 | -16.3 (-26.1 to -4.8), p=0.009 | -1.4 (-7.6 to +4.2), p=0.766 |
| small2 (small1 + short prompt) vs small1 (Qwen3-1.7B, multi1 data) | -2.2 (-11.4 to +6.8), p=0.685 | -14.1 (-27.3 to -1.2), p=0.031 | +5.7 (-2.9 to +15.0), p=0.237 |
| small1 (Qwen3-1.7B, multi1 data) vs Qwen3-1.7B untrained | +13.4 (+0.4 to +26.3), p=0.042 | +35.9 (+22.8 to +44.8), p<0.001 | -1.4 (-12.9 to +11.8), p=0.850 |
| small1, seed 2 vs small1 (Qwen3-1.7B, multi1 data) | -4.3 (-12.5 to +4.2), p=0.325 | -13.0 (-22.9 to -1.1), p=0.040 | +1.4 (-8.6 to +11.1), p=0.832 |
| small1, seed 3 vs small1 (Qwen3-1.7B, multi1 data) | -3.9 (-14.9 to +7.2), p=0.526 | -14.1 (-31.5 to +2.3), p=0.130 | +2.9 (-9.0 to +16.2), p=0.733 |
| small3 (1.7B SFT, multi2 data) vs small1 (Qwen3-1.7B, multi1 data) | -1.7 (-10.2 to +6.4), p=0.760 | -12.0 (-25.0 to +0.0), p=0.063 | +5.0 (-3.5 to +13.2), p=0.262 |
| dpo1 (small1 + DPO) vs small1 (Qwen3-1.7B, multi1 data) | -2.2 (-9.6 to +4.7), p=0.606 | -15.2 (-25.0 to -8.7), p<0.001 | +6.4 (+0.8 to +11.8), p=0.027 |
| dpo1 (small1 + DPO) vs small3 (1.7B SFT, multi2 data) | -0.4 (-6.9 to +6.4), p=0.913 | -3.3 (-10.4 to +5.4), p=0.518 | +1.4 (-7.6 to +11.1), p=0.855 |
| dpo1 (small1 + DPO) vs multi1 (6 scenarios) | -7.3 (-14.9 to +0.0), p=0.060 | -17.4 (-27.2 to -6.8), p=0.003 | -0.7 (-8.1 to +6.9), p=0.916 |

Notes: s3 is a single scenario and is included in 'all' and 'seen by multi1' but not tested alone.
Hard probes: 1 repeat per model; earned probes: 2 repeats. A p-value below 0.05 with an interval that
excludes 0 is read as a difference; wide intervals mean the data cannot separate the models.
