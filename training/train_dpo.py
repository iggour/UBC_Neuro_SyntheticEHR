# train_dpo.py (step 18): preference training (DPO) on pairs mined from the student itself (mine_pairs.py).
# Policy = small1 (merged SFT model) + a new LoRA; reference = the same model with the LoRA switched off, so the
# reference is exactly small1. Loss per pair (Rafailov et al. 2023, with the NLL term of Pang et al. 2024, "RPO"):
#     -log sigmoid(beta * [(log p(chosen) - log p_ref(chosen)) - (log p(rejected) - log p_ref(rejected))])
#     + alpha * mean token NLL of chosen
# Secrecy and openness pairs are weighted so that each type has the same total weight (set before the run: there
# are several times more secrecy pairs, and step 15 showed that leaning on secrecy data costs disclosure).
# Only the reply tokens count (the prompt is the same chat-template text as SFT, cut at the reply marker).
# A small loop written out here (torch + transformers + peft), so it does not depend on one trl version.
# Usage (Chongqing, ~/hd-anchor):
#   .venv/bin/python <bundle>/training/train_dpo.py REF_MODEL PAIRS_DIR OUT_DIR MERGED_OUT     (train + merge)
#   .venv/bin/python <bundle>/training/train_dpo.py REF_MODEL DATA_DIR OUT_DIR --smoke        (2-step memory test)
import os, sys, json, random, time, datetime, shutil, importlib.metadata as md
os.environ["HF_HUB_OFFLINE"] = "1"
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer, get_linear_schedule_with_warmup
from peft import LoraConfig, get_peft_model, PeftModel

REF, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SMOKE = "--smoke" in sys.argv
MERGED = None if SMOKE else sys.argv[4]
S = dict(beta=0.1, rpo_alpha=1.0, learning_rate=2e-5, epochs=1, grad_accum=8, lora_r=16, lora_alpha=16,
         warmup_steps=5, eval_every=25, max_valid=100, max_len=8192, seed=3407)
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
MARK = "<|im_start|>assistant\n"
os.makedirs(OUT, exist_ok=True)
random.seed(S["seed"]); torch.manual_seed(S["seed"])


def load(path):
    try:
        return AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16)
    except TypeError:
        return AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.bfloat16)


tok = AutoTokenizer.from_pretrained(REF)


def encode(msgs, reply):
    text = tok.apply_chat_template(msgs + [{"role": "assistant", "content": reply}], tokenize=False)
    cut = text.rindex(MARK) + len(MARK)
    p = tok(text[:cut], add_special_tokens=False)["input_ids"]
    ids = tok(text, add_special_tokens=False)["input_ids"]
    assert ids[:len(p)] == p, "token boundary mismatch"
    return ids, len(p)


def read_pairs():
    if SMOKE:   # synthetic pairs from training rows: chosen = teacher reply, rejected = another row's reply
        rows = [json.loads(l) for l in open(f"{SRC}/train.jsonl")]
        rows.sort(key=lambda r: -sum(len(m["content"]) for m in r["messages"]))
        pick = rows[:4] + random.sample(rows, 4)
        mk = lambda r, o: {"messages": r["messages"][:-1], "chosen": r["messages"][-1]["content"],
                           "rejected": o["messages"][-1]["content"], "type": "smoke"}
        tr = [mk(r, pick[(i + 1) % len(pick)]) for i, r in enumerate(pick)]
        return tr, tr[:2]
    tr = [json.loads(l) for l in open(f"{SRC}/train.jsonl")]
    va = [json.loads(l) for l in open(f"{SRC}/valid.jsonl")]
    return tr, va[:S["max_valid"]]


def prep(pairs):
    out, skipped = [], 0
    for p in pairs:
        c, nc = encode(p["messages"], p["chosen"])
        r, nr = encode(p["messages"], p["rejected"])
        if max(len(c), len(r)) > S["max_len"]:
            skipped += 1; continue
        out.append({"c": c, "nc": nc, "r": r, "nr": nr, "type": p.get("type")})
    n = {t: sum(d["type"] == t for d in out) for t in {d["type"] for d in out}}
    for d in out:
        d["w"] = len(out) / (len(n) * n[d["type"]])
    return out, skipped


def logp(model, ids, n):
    inner = model.get_base_model()
    x = torch.tensor([ids], device="cuda")
    h = inner.model(input_ids=x).last_hidden_state[:, n - 1:-1]
    lp = torch.log_softmax(inner.lm_head(h).float(), -1).gather(-1, x[:, n:].unsqueeze(-1)).squeeze(-1)
    return lp.sum(), lp.shape[1]


def ref_logps(model, data):
    with torch.no_grad(), model.disable_adapter():
        for d in data:
            d["rc"] = logp(model, d["c"], d["nc"])[0].item()
            d["rr"] = logp(model, d["r"], d["nr"])[0].item()


def pair_loss(model, d):
    pc, nc = logp(model, d["c"], d["nc"])
    pr, _ = logp(model, d["r"], d["nr"])
    z = S["beta"] * ((pc - d["rc"]) - (pr - d["rr"]))
    return d["w"] * (-F.logsigmoid(z) + S["rpo_alpha"] * (-pc / nc)), z.detach()


def evaluate(model, data):
    model.eval()
    L, mg, acc = [], [], {}
    with torch.no_grad():
        for d in data:
            l, z = pair_loss(model, d)
            L.append(l.item()); mg.append(z.item() / S["beta"])
            acc.setdefault(d["type"], []).append(z.item() > 0)
    model.train()
    return {"valid_loss": sum(L) / len(L), "valid_margin": sum(mg) / len(mg),
            **{f"valid_accuracy_{t}": sum(v) / len(v) for t, v in acc.items()}}


def main():
    t0 = time.time()
    tr_raw, va_raw = read_pairs()
    train, sk1 = prep(tr_raw)
    valid, sk2 = prep(va_raw)
    print(f"pairs: train {len(train)} (skipped as too long {sk1}), valid {len(valid)} (skipped {sk2})", flush=True)
    model = load(REF).cuda()
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(r=S["lora_r"], lora_alpha=S["lora_alpha"], lora_dropout=0.0, bias="none",
                                             target_modules=TARGETS, task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    ref_logps(model, train); ref_logps(model, valid)
    print(f"reference log-probs done ({time.time() - t0:.0f} s)", flush=True)
    accum = 2 if SMOKE else S["grad_accum"]
    steps = 2 if SMOKE else (len(train) * S["epochs"] + accum - 1) // accum
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=S["learning_rate"], weight_decay=0.0)
    sch = get_linear_schedule_with_warmup(opt, S["warmup_steps"] if not SMOKE else 0, steps)
    json.dump({"started": datetime.datetime.now().isoformat(timespec="seconds"), "reference": REF, "pairs": SRC,
               "settings": S, "train_pairs": len(train), "valid_pairs": len(valid), "optimizer_steps": steps,
               "pair_types": {t: sum(d["type"] == t for d in train) for t in {d["type"] for d in train}},
               "versions": {p: md.version(p) for p in ["torch", "transformers", "peft"]}},
              open(f"{OUT}/run_info.json", "w"), indent=2)
    hist = [{"step": 0, **evaluate(model, valid)}]
    print(hist[-1], flush=True)
    best = hist[-1]["valid_loss"]
    order = [d for _ in range(S["epochs"]) for d in random.sample(train, len(train))]
    step, run = 0, []
    model.train()
    for i, d in enumerate(order):
        l, z = pair_loss(model, d)
        (l / accum).backward()
        run.append(l.item())
        if (i + 1) % accum == 0 or i == len(order) - 1:
            torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
            opt.step(); sch.step(); opt.zero_grad(set_to_none=True); step += 1
            if step % S["eval_every"] == 0 or step == steps:
                h = {"step": step, "train_loss": sum(run) / len(run), **evaluate(model, valid)}
                run = []; hist.append(h)
                print(f"[{time.time() - t0:.0f} s] {h}", flush=True)
                if h["valid_loss"] < best and not SMOKE:
                    best = h["valid_loss"]; model.save_pretrained(f"{OUT}/lora_best")
            if step >= steps:
                break
    json.dump(hist, open(f"{OUT}/log_history.json", "w"), indent=1)
    print(f"peak GPU memory {torch.cuda.max_memory_allocated() / 1e9:.1f} GB; {time.time() - t0:.0f} s", flush=True)
    if SMOKE:
        print("SMOKE OK"); return
    if not os.path.exists(f"{OUT}/lora_best"):
        model.save_pretrained(f"{OUT}/lora_best")        # no evaluation improved on the start: keep the last step
        print("no valid-loss improvement over step 0; last step kept")
    del model, opt; torch.cuda.empty_cache()
    base = load(REF)
    merged = PeftModel.from_pretrained(base, f"{OUT}/lora_best").merge_and_unload()
    merged.save_pretrained(MERGED); tok.save_pretrained(MERGED)
    for f in ("chat_template.jinja", "generation_config.json"):
        if os.path.exists(f"{REF}/{f}"):
            shutil.copy(f"{REF}/{f}", MERGED)
    print("merged model saved to", MERGED, flush=True)


if __name__ == "__main__":
    main()
