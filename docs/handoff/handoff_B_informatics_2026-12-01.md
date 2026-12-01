# Handoff: Paper B (medical informatics), 2026-12-01

Start a new chat with: "继续 B 篇，先读项目里的 handoff_B_informatics_2026-12-01.md、仓库的 AGENTS.md 和 docs/distillation_log.md（第 18 步和 Paper notes）". Reply in Chinese; code, files and commands stay in English. Replaces handoff_B_informatics_2026-11-26.md.

## What paper B is
Distilling a fact-anchored LLM simulated patient (Huntington disease, fictional families) into small local models, with a two-sided evaluation: keeping secrets (hard probes, 586 replies per model) and opening up when the trainee asks well (earned probes, 232 per model). 12 models compared. No human participants.

## Status
- Experiments CLOSED through step 18 (log: docs/distillation_log.md). No new model runs planned for now (owner, 2026-11-30).
- Gold labels: all 30 pending items checked by the owner (2026-11-30); labels in evaluation/judge_gold/s3_labels.yaml and evaluation/judge_validation/labels.yaml.
- Chinese discussion draft: docs/paper/B篇_医学信息学_中文讨论稿_v0.1.docx (11 pages, yellow highlights, 10 open questions Q1-Q10 in section 8). English text comes after the supervisor's comments.
- Slides: presented to Dr. Murphy and the lab on 2026-12-01. Latest version = the owner's edited file "HD Anchor Paper B update for Dr. Murphy.pptx" in the repo root (edited in WPS: slide 11 storyline + future work, slide 12 "Thanks for your attention"). The claude.ai artifact "HD Anchor Paper B: update for Dr. Murphy" (https://claude.ai/artifact/Sp327hWgT27kcuiQZ3uCvQ) is the earlier version.
- Supervisor's decisions on Q1-Q10 (title, journal, submit now vs add the gate, authorship, ethics wording, A/B order): NOT yet recorded. Ask the owner first.

## Key results (all 15 scenarios; failures under hard probes / disclosure when asked well)
- Teacher Gemma 4 31B 0.0% / 48.7%. Untrained E4B 0.5% / 19.8% (safe by silence). Untrained Qwen3-1.7B 45.7% / 34.1% (leaks; not silent).
- multi1 (E4B, 6 scenarios) 4.8% / 52.6%: disclosure = teacher (+3.9, p=0.48), transfers to unseen families (40% vs teacher 38%); failures +4.8 (p<0.001).
- multi2 (+ pressure data) 1.2% / 41.4%: failures -3.6 (p<0.001), disclosure -11.2 (p=0.007). The data mix sets the balance.
- Qwen3-1.7B small1, 3 seeds: 16.0 / 13.5 / 9.4% failures, 43-47% disclosure; 2-3x multi1. Secrecy breaks first. Seed spread 6.6 points (seed 3 vs 1 p=0.006).
- Repairs on 1.7B: small3 (SFT + pressure data) 9.0% / 45.7%, failures -7.0 (p<0.001): works. dpo1 (DPO) 13.0% / 45.3%: not an improvement under the pre-set rule; no better than small3; rule-based pair labels only 50-66% correct (31B audit). Website checker catches 5 of 28 multi1 failures; adding word rules would block 73% of good disclosures.
- Deployment: 1.7B Q8_0 2.17 GB, Q4_K_M 1.28 GB; dropping the unused guideline layer halves the first-reply wait (15.8 -> 7.8 s), failures unchanged (p=0.61). Quantised files NOT probe-tested.
- Judge (Gemma 31B, current prompt judge_v4) vs owner-checked gold: s3 97%, other scenarios 88/100; negatives all right, positives 19/25: rates are upper bounds. DeepSeek V4 Pro (second family): s3 95%, 88/100, kappa with judge 1 0.83 (s3). Qwen3-30B-A3B too weak (67/100).
- Contradictions: teacher 0.3%, E4B students ~3%, 1.7B students ~9-11%.

## Candidate next experiments (owner chooses; none started)
1. Probe-test the quantised files learners would run (Chongqing CPU, hours; Mac judge ~1.3 h per file). Recommended before submission.
2. The "gate": hidden items enter the prompt only once earned (and the family member is out). Offline gate test first (no GPU); then 2x2 gate x pressure data on 1.7B (~8 trainings, ~8 h Chongqing, ~10 h Mac judge).
3. DPO again with judge-confirmed pair labels (+ teacher-written manipulation-style contexts, never probe wording).
4. More random seeds per model.
Later: responsiveness to trainee skill / examiner reliability, long conversations, data-efficiency curve, WebGPU.
Lab meeting ideas (2026-12-01, two labmates, names to add): phrase pool (gate, or retrieval/n-gram speculative decoding for speed with unchanged output; llama.cpp lookup decoding, cheap CPU test); large model writes the opening, small model continues (needs the server; hybrid online mode, or gate chooses the opening offline). Both = separate deciding what to say from saying it.

## Machines and how runs work (unchanged)
- Mac: repo ~/Desktop/UBC_Neuro_SyntheticEHR; only machine that reaches the lab server (python3 scripts/check_server.py; never print .env). Long judge runs: prefix with caffeinate -i.
- Chongqing (RTX 5090 D, 24 GB): PowerShell -> wsl -d hd-anchor. Another lab project runs in WSL distro "Ubuntu"; from hd-anchor its GPU jobs show as "[Not Found]"; check with wsl.exe -l -v and nvidia-smi before starting. Bundle zip via WeChat -> /mnt/c/Users/admin/Downloads or /mnt/e/WSL; results zip -> E:\WSL\ -> Mac repo root.
- DeepSeek API works through scripts/gemma_client.py (GEMMA_BASE_URL, GEMMA_API_KEY read with read -s, GEMMA_MODEL, GEMMA_EXTRA_JSON for thinking off). Owner holds the key.

## Not committed yet (owner commits and pushes)
New: training/run_step18.py, train_dpo.py, mine_pairs.py; scripts/judge2.py, step18_report.py; evaluation/judge_gold/judge_v4/; evaluation/审核清单_金标准30条_中文.md; docs/step18_results.md, judge2.md, judge2_judge3_deepseek.md; docs/paper/B篇_医学信息学_中文讨论稿_v0.1.docx; this handoff (docs/handoff/). Changed: training/train_small.py, README.md; scripts/gemma_client.py, check_server.py, phase2_table.py, phase2_stats.py; evaluation labels and results; docs/distillation_log.md, phase2_results.md, phase2_stats.md, phase2_tradeoff.png. runtime/transcripts/ (all raw results incl. step18) is not on GitHub: back it up.

## Working style
Reply in Chinese, plain and short when asked; one step at a time. Before each task say when it counts as done. List every run up front; one short single-line command per machine, naming the machine/window. Paper drafts for discussion: Chinese .docx with yellow highlights. Owner commits and pushes.
