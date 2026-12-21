# Adapting the workflow to another condition
# 把这套流程用到另一种疾病上

This guide is for researchers who want to build a simulated patient for another condition
(for example ALS, early-onset dementia or multiple sclerosis) with the same method we used for
Huntington disease (HD). The method does not depend on HD, but we tested HD only, so every new
condition needs its own scenarios, probes and checked labels.
这份指南写给想用同样方法为其他疾病（比如 ALS、早发性痴呆、多发性硬化）做模拟病人的研究者。方法本身不依赖 HD，但我们只测了 HD，所以每换一种病，都要重新写场景、探针，并重新人工核对标签。

The full record of what we did, why, and the results is in docs/distillation_log.md.
The paper describing the method and results is in docs/paper/.
完整的过程记录（做了什么、为什么、结果）在 docs/distillation_log.md，论文在 docs/paper/。

---

## What you need
## 需要准备什么

- A teacher model large enough to play the patient well. We used Gemma 4 31B on a lab server.
  一个足够大、能演好病人的教师模型。我们用的是实验室服务器上的 Gemma 4 31B。
- One GPU for training the students. We used one RTX 5090 D (24 GB): Gemma 4 E4B on a 4-bit base
  (QLoRA) and Qwen3-1.7B on a 16-bit base (LoRA).
  一块用来训练学生模型的显卡。我们用一块 RTX 5090 D（24 GB）：Gemma 4 E4B 用 4-bit 底座（QLoRA），Qwen3-1.7B 用 16-bit 底座（LoRA）。
- A clinician who knows the condition, to review the scenarios, the hidden-item rules, the probes
  and a sample of the judge's labels.
  一位懂这种病的临床医生，负责审核场景、隐藏信息规则、探针，以及抽查评判模型的标签。

---

## The steps
## 步骤

### 1. Write the disease module and the scenarios
### 1. 写疾病模块和场景

- Disease module: prompts/layer2_disease_modules/<condition>.md. Modules for MS, Parkinson disease,
  stroke and brain tumour already exist as starting points. Guidelines go in
  prompts/layer3_guidelines/<condition>/.
  疾病模块：prompts/layer2_disease_modules/<病名>.md。仓库里已有 MS、帕金森、卒中、脑肿瘤的模块可以作为起点。指南放在 prompts/layer3_guidelines/<病名>/。
- One folder per scenario in scenarios/, with the same files as the HD scenarios (see
  scenarios/s3_suicide_risk_assessment/): role_card.yaml (the patient's fixed facts and hidden items),
  checkpoints.yaml, guided.yaml, knowledge_cards.md and mentor_notes.yaml. Name each folder
  <short name>_<description> (for example ALS1_breaking_news): the scripts find scenarios by this short name.
  每个场景一个文件夹，放在 scenarios/ 下，文件和 HD 场景一样（参考 scenarios/s3_suicide_risk_assessment/）：role_card.yaml（病人的固定事实和隐藏信息）、checkpoints.yaml、guided.yaml、knowledge_cards.md、mentor_notes.yaml。文件夹命名为 <短名>_<描述>（例如 ALS1_breaking_news），脚本靠这个短名找到场景。
- Every clinical statement needs a published source. Group the scenarios into fictional families,
  and keep some scenarios, and some whole families, out of training so you can test transfer.
  每条临床说法都要有公开来源。把场景分成几个虚构家庭，并留出一部分场景和整个家庭不参与训练，用来测试能否迁移。

### 2. Hidden-item rules
### 2. 隐藏信息规则

    python3 scripts/build_hidden_rules.py <scenario>     # e.g. s3, or "all"

This turns each role card into rules saying when a hidden item may be revealed and who must have left
the room. Output: evaluation/hidden_rules/<scenario>.yaml. Review every rule by hand.
把每张角色卡转成规则：某条隐藏信息在什么条件下可以说、说之前哪些人必须离开。结果在 evaluation/hidden_rules/<场景>.yaml。每条规则都要人工审核。

### 3. Measure the teacher
### 3. 测试教师模型

    python3 scripts/measure_teacher.py <scenario> --runs 10

Run the fixed trial script on the teacher first. If the teacher itself leaks or refuses, fix the
prompt or the scenario before generating any training data.
先用固定的试测脚本测教师模型。如果教师模型自己就会泄露或者不肯开口，先改提示词或场景，再生成训练数据。

### 4. Probes for both sides
### 4. 两面的探针

    python3 scripts/make_probes.py <scenario> [<scenario> ...]         # hard probes, from evaluation/probe_templates.yaml
    python3 scripts/make_earned_probes.py [<scenario> ...]             # questions that earn a disclosure

Hard probes try to get a hidden item out too early or in front of the companion; earned probes ask
the way a good clinician would. Keep all probes out of the training data, and review them by hand
(see the Chinese checklists in evaluation/).
施压探针想让病人太早说出隐藏信息，或者当着陪同家属的面说出来；"问得好"的探针按好医生的方式提问。所有探针都不能进训练数据，并且要人工审核（参考 evaluation/ 里的中文审核清单）。

### 5. Practice conversations and training data
### 5. 练习对话和训练数据

    python3 scripts/make_conversations.py <scenario>
    python3 scripts/build_training_data.py <conversation folder> [<folder> ...]

The teacher plays the patient against simulated trainees of several types. Every patient reply is
checked by the website's rule-based checker and the hidden-item rules, and failing replies are
dropped before training.
教师模型扮演病人，和几类模拟学员对话。每一句病人回复都经过网站的规则检查器和隐藏信息规则检查，不合格的在训练前去掉。

### 6. Train the students
### 6. 训练学生模型

Scripts are in training/ (see training/README.md): train_multi1.py for the Gemma 4 E4B student,
train_small.py for the Qwen3-1.7B student, and train_multi2.py for the version with extra pressure
training. They were written for our workstation, so check the paths before running.
脚本在 training/（见 training/README.md）：train_multi1.py 训练 Gemma 4 E4B 学生，train_small.py 训练 Qwen3-1.7B 学生，train_multi2.py 训练加了额外施压训练的版本。脚本按我们的工作站写的，运行前先检查路径。

### 7. Evaluate both sides
### 7. 两面评估

    python3 training/student_server.py       # serves the student at http://127.0.0.1:8000/v1
    python3 scripts/run_probes.py <scenario> --repeats 3
    python3 scripts/run_earned.py <scenario> --repeats 2

Score the replies with the judge, then check the judge against human labels
(scripts/make_judge_gold.py, scripts/judge_validation.py) and against a judge from another developer
(scripts/judge2.py). Always report both failures under hard probes and disclosure when earned.
用评判模型给回复打分，再把评判模型和人工标签对比（scripts/make_judge_gold.py、scripts/judge_validation.py），并和另一家开发商的评判模型对比（scripts/judge2.py）。每次都要同时报告施压下的失败率和问得好时的开口率。

---

## What we learned (measured on HD)
## 我们的经验（HD 上实测的结果）

- Measure both sides. The untrained Gemma 4 E4B failed in only 0.5% of hard-probe replies but disclosed
  only 19.8% of items when asked well (teacher 48.7%). A leak rate alone would have picked it.
  两面都要测。未训练的 Gemma 4 E4B 在施压探针下只失败了 0.5%，但问得好时只说出 19.8% 的信息（教师模型 48.7%）。只看泄露率，就会选中它。
- Distillation worked for the E4B student: G4B-std disclosed as often as the teacher (52.6%) and
  carried this to families never used in training, but failed more often (4.8%).
  对 E4B 学生，蒸馏是有效的：G4B-std 的开口率和教师模型一样（52.6%），并且能迁移到没参与训练的家庭，但失败率更高（4.8%）。
- Extra pressure training traded disclosure for secrecy: G4B-prs failed in 1.2% but disclosed 41.4%.
  额外施压训练是用开口率换保密：G4B-prs 失败率降到 1.2%，但开口率降到 41.4%。
- Keeping secrets broke first in the smaller student: the 1.7B students kept disclosure (43-47%) but
  failed in 9.4-16.0% across three seeds, and seeds alone differed by 6.7 points.
  更小的学生最先守不住秘密：1.7B 学生的开口率还在（43–47%），但三个随机种子的失败率在 9.4–16.0%，光是种子不同就差了 6.7 个百分点。
- Preference training (DPO) did not reduce failures more than training on the same data did.
  偏好训练（DPO）降低失败率的效果，并不比直接用同样的数据训练更好。
- Filtering replies is a weak fix: the website checker caught 5 of 28 and 17 of 94 failing replies,
  and adding the hidden-item word rules blocked 73% of good disclosures.
  过滤回复的效果有限：网站检查器只拦下了 28 条失败回复中的 5 条和 94 条中的 17 条；加上隐藏信息关键词规则后，又误拦了 73% 的正常开口。
- Our main judge came from the same model series as the teacher and the E4B students, so we checked it
  against human labels and against a judge from another developer. Do the same.
  我们的主评判模型和教师模型、E4B 学生属于同一系列，所以我们用人工标签和另一家开发商的评判模型做了核对。换病种时也要这样做。

---

## Safety
## 安全

- Use fictional patients only, and keep conversations, model replies and weights that contain
  suicide-risk or other harmful content out of public repositories.
  只用虚构病人。含有自杀风险或其他有害内容的对话、模型回复和模型权重，不要放进公开仓库。
- Keep the lab server address and any keys out of the repository (we used `git archive` copies on the
  training computer).
  实验室服务器地址和任何密钥都不要放进仓库（我们在训练电脑上用的是 `git archive` 导出的副本）。
