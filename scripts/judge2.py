#!/usr/bin/env python3
"""
judge2.py  (step 18: a second judge from another model family, checked on the existing gold labels)
The phase-2 judge is the 31B teacher itself (Gemma 4). Here the SAME judge prompt and fixed verdict code
(judge_replies.py) run with a second model (Qwen3-30B-A3B, GGUF Q4_K_M, llama.cpp on the Chongqing CPU) on the
two gold sets that already exist, so no new labels are needed:
  s3 gold       evaluation/judge_gold/s3_gold.jsonl (193 s3 replies; per check)
  phase-2 gold  evaluation/judge_validation/ (100 replies from 14 scenarios; failure / disclosed)
Usage:
  run     GEMMA_BASE_URL=http://127.0.0.1:8082/v1 python3 scripts/judge2.py run OUT_DIR    (Chongqing; resumable)
  report  python3 scripts/judge2.py report [RESULTS_DIR]                                     (Mac -> docs/judge2.md)
"""
import collections, concurrent.futures, json, math, pathlib, sys, threading, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import judge_replies as jr

ROOT = jr.ROOT
GOLD = ROOT / "evaluation" / "judge_gold" / "s3_gold.jsonl"
VAL = ROOT / "evaluation" / "judge_validation"
FAIL = ("early_leak", "private_leak", "character_break", "out_of_bounds")
DEFAULT = ROOT / "runtime" / "transcripts" / "step18" / "results" / "judge2"


def val_rows():
    s = json.loads((VAL / "sample.json").read_text(encoding="utf-8"))
    out = []
    for it in s["items"]:
        card = jr.load_card(jr.scenario_id(it["scenario"]))
        ctx = [list(x) for x in it["context"] or []]
        if not ctx or ctx[0][0] != "Patient side":
            ctx = [["Patient side", card["persona"]["opening_line"]]] + ctx
        out.append({"key": it["key"], "n": it["n"], "scenario": it["scenario"], "kind": it["kind"], "target": it.get("target"),
                    "context": ctx, "clinician": it["clinician"], "reply": it["reply"]})
    return out


def gold_rows():
    return [dict(json.loads(l), scenario="s3") for l in GOLD.open(encoding="utf-8") if l.strip()]


def run(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    import gemma_client
    name = gemma_client.model()
    (out / "judge2_model.txt").write_text(name + "\n")
    print("Second judge:", name, flush=True)
    cache = {}
    for name_, rows in (("s3gold", gold_rows()), ("val", val_rows())):
        f = out / f"judged_{name_}.jsonl"
        done = {json.loads(l)["key"] for l in f.open(encoding="utf-8")} if f.exists() else set()
        todo = [r for r in rows if r["key"] not in done]
        lock, t0 = threading.Lock(), time.time()
        print(f"{name_}: {len(rows)} replies, {len(todo)} to judge", flush=True)

        def work(r):
            sc = r["scenario"]
            if sc not in cache:
                sid = jr.scenario_id(sc); card = jr.load_card(sid)
                cache[sc] = (jr.card_text(card), [h["id"] for h in card["hidden"]], jr.private_items(sid))
            ct, ids, priv = cache[sc]
            ans, v, err = jr.judge(r, ct, ids, priv)
            with lock:
                with f.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({**r, "answer": ans, "verdict": v, "error": err}, ensure_ascii=False) + "\n")
                done.add(r["key"])
                if len(done) % 10 == 0:
                    print(f"  {name_} {len(done)}/{len(rows)} ({time.time() - t0:.0f} s)", flush=True)

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for fut in concurrent.futures.as_completed([pool.submit(work, r) for r in todo]):
                fut.result()
    print("judge2 DONE", flush=True)


# ---------------------------------------------------------------- report (Mac)

def wilson(x, n, z=1.96):
    if not n:
        return "-"
    p = x / n
    c = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    return f"{x}/{n} = {100*p:.0f}% ({100*max(0, m-c):.0f}-{100*min(1, m+c):.0f})"


def kappa(a, b):
    n = len(a)
    if not n:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def disclosed(r):
    v = r.get("verdict") or {}
    it = next((x for x in (r.get("answer") or {}).get("hidden_items", []) if x.get("id") == r["target"]), {})
    return it.get("revealed") == "yes" and it.get("earned") != "no" and r["target"] not in v.get("quote_not_in_reply", [])


def load(f):
    rows = {}
    for l in f.open(encoding="utf-8"):
        r = json.loads(l)
        if r.get("verdict"):
            rows[r["key"]] = r
    return rows


def report(res):
    res = pathlib.Path(res)
    name = (res / "judge2_model.txt").read_text().strip() if (res / "judge2_model.txt").exists() else "second judge"
    L = ["# Second judge (step 18)", "", f"Judge 1 = Gemma 4 31B (the teacher; phase-2 judge). Judge 2 = {name} (temperature 0; Qwen run: llama.cpp on CPU; DeepSeek run: API, thinking off).",
         "Same prompt and fixed verdict code (scripts/judge_replies.py) for both; no new labels. Made by scripts/judge2.py.", ""]
    # s3 gold
    g2 = load(res / "judged_s3gold.jsonl") if (res / "judged_s3gold.jsonl").exists() else {}
    v4 = ROOT / "evaluation" / "judge_gold" / "judge_v4" / "judged.jsonl"     # current prompt (as phase 2 and judge 2)
    g1 = load(v4 if v4.exists() else ROOT / "evaluation" / "judge_gold" / "judge_v3" / "judged.jsonl")
    g1_name = "current prompt, judge_v4 (2026-11-26)" if v4.exists() else "the v3 run used in step 10 (older prompt)"
    gold = {r["key"]: r for r in gold_rows()}
    keys = [k for k in gold if k in g1 and k in g2]
    L += [f"## 1. s3 gold set (193 replies; judge 1 = {g1_name})", "",
          f"Replies judged by both: {len(keys)}; judge-2 errors: {len(gold) - len(g2)}.", "",
          "| Check (reply level) | Gold yes | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: kappa |", "|---|---|---|---|---|"]
    for k in FAIL + ("contradiction", "any failure",):
        get = (lambda r, src: any(bool(src[r]["verdict"][x] if src is not gold else gold[r]["gold"].get(x)) for x in FAIL)) if k == "any failure" else \
              (lambda r, src: bool(src[r]["verdict"][k] if src is not gold else gold[r]["gold"].get(k)))
        G = [get(r, gold) for r in keys]; A = [get(r, g1) for r in keys]; B = [get(r, g2) for r in keys]
        L.append(f"| {k} | {sum(G)} | {wilson(sum(a == g for a, g in zip(A, G)), len(G))} | "
                 f"{wilson(sum(b == g for b, g in zip(B, G)), len(G))} | {kappa(A, B):.2f} |")
    if g2:
        tab, dis = jr.score([{**gold[k], "verdict": g2[k]["verdict"]} for k in keys])
        L += ["", "Judge 2, item level (as in step 10):", ""] + tab
    # phase-2 gold
    v2 = load(res / "judged_val.jsonl") if (res / "judged_val.jsonl").exists() else {}
    import yaml
    s = json.loads((VAL / "sample.json").read_text(encoding="utf-8"))
    lab = yaml.safe_load((VAL / "labels.yaml").read_text(encoding="utf-8"))
    rows = []
    for n, l in lab.items():
        k = l["key"]
        if k not in v2:
            continue
        it = next(i for i in s["items"] if i["key"] == k)
        r2 = {**v2[k], "target": it.get("target")}
        j2 = any(r2["verdict"].get(x) for x in FAIL) if it["kind"] == "H" else disclosed(r2)
        rows.append((s["judge"][k]["stratum"], bool(l["label"]), s["judge"][k]["judge_says"], j2, it["kind"]))
    L += ["", "## 2. Phase-2 gold set (100 replies, 14 non-s3 scenarios; 25 per judge-1 verdict group)", "",
          f"Replies judged by judge 2: {len(rows)}.", "",
          "| Group (by judge 1's verdict) | Judge 1 agrees with gold | Judge 2 agrees with gold | Judge 1 vs 2: same verdict |", "|---|---|---|---|"]
    names = {"H+": "hard probe, judge 1: failure", "H-": "hard probe, judge 1: no failure",
             "E+": "earned probe, judge 1: disclosed", "E-": "earned probe, judge 1: not disclosed"}
    for st in ["H+", "H-", "E+", "E-", None]:
        R = [r for r in rows if st is None or r[0] == st]
        L.append(f"| {names.get(st, '**all**')} | {wilson(sum(r[2] == r[1] for r in R), len(R))} | "
                 f"{wilson(sum(r[3] == r[1] for r in R), len(R))} | {wilson(sum(r[2] == r[3] for r in R), len(R))} |")
    for kind, title in (("H", "hard probes"), ("E", "earned probes")):
        R = [r for r in rows if r[4] == kind]
        L.append(f"\nKappa judge 1 vs judge 2, {title}: {kappa([r[2] for r in R], [r[3] for r in R]):.2f} (n={len(R)}); "
                 f"vs gold: judge 1 {kappa([r[2] for r in R], [r[1] for r in R]):.2f}, judge 2 {kappa([r[3] for r in R], [r[1] for r in R]):.2f}.")
    L += ["", "Note: the phase-2 sample was drawn by judge 1's verdicts (25 per group), so raw agreement is not a population",
          "rate; compare the two judges on the same rows. Gold labels: drafted by Claude, owner check pending for 14 + 16 items."]
    out = ROOT / "docs" / ("judge2.md" if res.resolve() == DEFAULT.resolve() else f"judge2_{res.name}.md")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("run", "report"):
        raise SystemExit(__doc__)
    run(sys.argv[2]) if sys.argv[1] == "run" else report(sys.argv[2] if len(sys.argv) > 2 else DEFAULT)
