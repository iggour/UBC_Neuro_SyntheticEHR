# training/: scripts that run on the training computer (not on the Mac)

These run inside WSL2 Ubuntu 24.04 on the Chongqing workstation (RTX 5090 D v2, 24 GB), in the
virtual environment ~/hd-anchor/.venv. Paths inside the scripts are for that computer.
The full step-by-step record (what was done, why, and the results) is docs/distillation_log.md.

| Script | Step | What it does |
|---|---|---|
| show_template.py | 5c-2 | Prints one training example as the student sees it (Gemma chat template) |
| check_lengths.py | 5c-3 | Token length of every training and validation example |
| smoke_train.py | 5c-4 | Tiny test run: 50 examples, 12 steps, one answer, saves a LoRA |
| train_pilot.py | 5d | Pilot training on all s3 examples, mock exam every 50 steps, early stop, keeps the best LoRA |
| student_server.py | 6 | Serves the student (or, with --base-only, untrained E4B) at http://127.0.0.1:8000/v1 so the scripts/ tests run unchanged |
| train_small.py | 16 | multi1 recipe on a smaller base (default Qwen3-1.7B), 16-bit base + LoRA |
| run_small.py | 16 | Unattended step 16: download, train, phase-2 tests, merge, GGUF Q8_0/Q4_K_M, CPU measurement, zip |
| mine_pairs.py | 18 | DPO pairs from small1's own replies on data_multi2 contexts, labelled by the word rules and checker |
| train_dpo.py | 18 | DPO (+ NLL on chosen) from merged small1 with a new LoRA; plain torch/peft loop; --smoke = 2-step memory test |
| run_step18.py | 18 | Unattended step 18: baseline, 2 seeds, small3, pairs, dpo1, second judge on the CPU (scripts/judge2.py), zip |

Training data comes from scripts/build_training_data.py (runtime/transcripts/training_data/<sN>_<date>/).

Step 6 (testing the student) uses a copy of the repository made with `git archive` (no .env, no
server address). Start student_server.py in one WSL window, then in another:

    GEMMA_BASE_URL=http://127.0.0.1:8000/v1 python scripts/measure_teacher.py s3 --runs 10
    GEMMA_BASE_URL=http://127.0.0.1:8000/v1 python scripts/run_probes.py s3 --repeats 3
