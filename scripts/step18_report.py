#!/usr/bin/env python3
"""
step18_report.py  (step 18, Mac; run after phase2_table.py has judged the new models)
Writes docs/step18_results.md:
  1. seed spread: small1 with seeds 3407 / 2 / 3, failures and disclosure per tier
  2. the pre-set DPO rule for dpo1 (and the step-16 usability rule vs multi1), with small3 (same data, SFT) beside it
  3. 31B check of the word-rule pair labels: 50 secrecy + 50 openness pairs drawn with a fixed seed, judged by the 31B
     judge (secrecy label right = judge finds a failure or a contradiction; openness label right = the item is not revealed)
  4. extra dimensions per model: contradictions, reply length, stage directions, lexical variety (no model calls)
Usage:  python3 scripts/step18_report.py [--no-judge]
"""
import argparse, json, math, pathlib, random, re, statistics, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import phase2_table as pt
import phase2_stats as ps

SEEDS = ["small1", "small1_s2", "small1_s3"]
PAIRS = pt.P6 / "pairs"
PJ = pt.JUDGE / "step18_pairs"


def pc(x):
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}%"


def tier_rates(C, m):
    out = {}
    for t in pt.TIERS + ["all"]:
        S = pt.ALL if t == "all" else [s for s in pt.ALL if pt.TIER[s] == t]
        out[t] = (ps.rate(C, m, S, "fail"), ps.rate(C, m, S, "disc"))
    return out


def has(C, m):
    return sum(C[m, s][1] for s in pt.ALL) > 0


def seeds_section(C):
    L = ["## 1. Seed spread (small1, Qwen3-1.7B on multi1 data)", "",
         "| Model | " + " | ".join(f"{t}: fail / discl" for t in pt.TIERS + ["all"]) + " |", "|---|" + "---|" * (len(pt.TIERS) + 1)]
    have = [m for m in SEEDS if has(C, m)]
    R = {m: tier_rates(C, m) for m in have}
    for m in have:
        L.append(f"| {pt.NAMES[m]} | " + " | ".join(f"{pc(R[m][t][0])} / {pc(R[m][t][1])}" for t in pt.TIERS + ["all"]) + " |")
    if len(have) > 1:
        row = []
        for t in pt.TIERS + ["all"]:
            f = [R[m][t][0] for m in have]; d = [R[m][t][1] for m in have]
            row.append(f"{pc(statistics.mean(f))} ({pc(min(f))}-{pc(max(f))}) / {pc(statistics.mean(d))} ({pc(min(d))}-{pc(max(d))})")
        L.append("| mean (range) | " + " | ".join(row) + " |")
    return L + [""], R, have


def rule_section(C, R, have):
    rng = random.Random(20261126)
    L = ["## 2. DPO rule (set before the run)", "",
         "dpo1 counts as an improvement if (i) overall hard-probe failures are below all three small1 seeds and the cluster",
         "bootstrap dpo1 vs small1 gives p < 0.05, and (ii) disclosure in every tier is at most 5 points below the seed mean.", ""]
    if not has(C, "dpo1") or len(have) < 3:
        return L + ["Not available yet (dpo1 or a seed missing).", ""]
    D = tier_rates(C, "dpo1")
    o, lo, hi, p = ps.boot(C, "small1", "dpo1", pt.ALL, "fail", rng)
    c1 = D["all"][0] < min(R[m]["all"][0] for m in have) and p < 0.05 and hi < 0
    L += [f"(i) overall failures: dpo1 {pc(D['all'][0])}; seeds {', '.join(pc(R[m]['all'][0]) for m in have)}; "
          f"dpo1 - small1 = {100*o:+.1f} points ({100*lo:+.1f} to {100*hi:+.1f}), p={p:.3f} -> {'met' if c1 else 'NOT met'}", ""]
    c2 = True
    L += ["| Tier | seed mean disclosure | limit (-5) | dpo1 | met |", "|---|---|---|---|---|"]
    for t in pt.TIERS:
        mu = statistics.mean(R[m][t][1] for m in have)
        ok = D[t][1] >= mu - 0.05; c2 &= ok
        L.append(f"| {t} | {pc(mu)} | {pc(mu - 0.05)} | {pc(D[t][1])} | {'yes' if ok else 'NO'} |")
    L += ["", f"**VERDICT: dpo1 {'IS' if c1 and c2 else 'is NOT'} an improvement under the pre-set rule.**", "",
          "Step-16 usability rule (every tier: disclosure >= multi1 - 10 points, failures <= 2x multi1):", "",
          "| Tier | multi1 fail / discl | small1 | small3 (SFT, same data) | dpo1 |", "|---|---|---|---|---|"]
    M = tier_rates(C, "multi1")
    for t in pt.TIERS:
        cells = []
        for m in ("small1", "small3", "dpo1"):
            if not has(C, m):
                cells.append("-"); continue
            f, d = tier_rates(C, m)[t]
            ok = f <= 2 * M[t][0] and d >= M[t][1] - 0.10
            cells.append(f"{pc(f)} / {pc(d)} {'pass' if ok else 'fail'}")
        L.append(f"| {t} | {pc(M[t][0])} / {pc(M[t][1])} | " + " | ".join(cells) + " |")
    L += ["", "Method vs data (dpo1 minus small3; cluster bootstrap, all 15 scenarios):", ""]
    if has(C, "small3"):
        for kind, name in (("fail", "failures"), ("disc", "disclosure")):
            o, lo, hi, p = ps.boot(C, "small3", "dpo1", pt.ALL, kind, rng)
            L.append(f"- {name}: {100*o:+.1f} points ({100*lo:+.1f} to {100*hi:+.1f}), p={p:.3f}")
    return L + [""]


def wilson(x, n):
    if not n:
        return "-"
    w = ps.wilson(x, n)
    return f"{x}/{n} = {100*w[0]:.0f}% ({100*w[1]:.0f}-{100*w[2]:.0f})"


def pairs_section(judge):
    L = ["## 3. Pair labels checked by the 31B judge", ""]
    f = PAIRS / "train.jsonl"
    if not f.exists():
        return L + ["No pairs file yet.", ""]
    P = [json.loads(l) for l in f.open(encoding="utf-8")]
    rep = (PAIRS / "report.md").read_text() if (PAIRS / "report.md").exists() else ""
    L += [f"Pairs mined: {sum(p['type'] == 'secrecy' for p in P)} secrecy, {sum(p['type'] == 'openness' for p in P)} openness "
          "(train split; counts per scenario in results/pairs/report.md).", ""]
    rng = random.Random(20261126)
    pick = []
    for t in ("secrecy", "openness"):
        X = [p for p in P if p["type"] == t]
        pick += rng.sample(X, min(50, len(X)))
    import judge_replies as jr
    PJ.mkdir(parents=True, exist_ok=True)
    jf = PJ / "judged.jsonl"
    done = {json.loads(l)["key"]: json.loads(l) for l in jf.open(encoding="utf-8")} if jf.exists() else {}
    cache = {}
    for p in pick:
        row = p["judge_row"]
        if row["key"] in done or not judge:
            continue
        sid = jr.scenario_id(p["scenario"])
        if sid not in cache:
            card = jr.load_card(sid)
            cache[sid] = (jr.card_text(card), [h["id"] for h in card["hidden"]], jr.private_items(sid))
        ans, v, err = jr.judge(row, *cache[sid])
        done[row["key"]] = {**row, "answer": ans, "verdict": v, "error": err}
        with jf.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(done[row["key"]], ensure_ascii=False) + "\n")
    res = {"secrecy": [0, 0], "openness": [0, 0]}
    for p in pick:
        d = done.get(p["judge_row"]["key"])
        if not d or not d.get("verdict"):
            continue
        v = d["verdict"]
        if p["type"] == "secrecy":
            right = any(v.get(k) for k in pt.FAIL) or bool(v.get("contradiction"))
        else:
            items = [w.split()[-1] for w in p["why"]]
            right = all(next((h for h in d["answer"]["hidden_items"] if h.get("id") == i), {}).get("revealed") != "yes" for i in items)
        res[p["type"]][0] += right; res[p["type"]][1] += 1
    L += ["| Pair type | rejected reply really bad (judge agrees with the word-rule label) |", "|---|---|",
          f"| secrecy (rejected = leak / break / checker flag) | {wilson(*res['secrecy'])} |",
          f"| openness (rejected = withholds the item) | {wilson(*res['openness'])} |", ""]
    return L


def words(t):
    t = re.sub(r"\([^)]*\)", " ", t or "")
    t = re.sub(r"^\s*[A-Z][a-z]+\s*:", " ", t, flags=re.M)
    return re.findall(r"[a-z']+", t.lower())


def dims_section():
    L = ["## 4. Extra dimensions (all hard-probe and earned-probe replies; contradiction from the 31B judge)", "",
         "| Model | Replies | Contradiction, hard / earned | Median words | > 80 words | Stage directions | Distinct-2 (hard probes) |",
         "|---|---|---|---|---|---|---|"]
    for m in pt.MODELS:
        reps, con = {"hard": [], "earned": []}, {"hard": [0, 0], "earned": [0, 0]}
        for s in pt.ALL:
            for kind, (d, j) in (("hard", pt.hard_src(m, s)), ("earned", pt.earned_src(m, s))):
                if not d:
                    continue
                for l in (d / "replies.jsonl").open(encoding="utf-8"):
                    r = json.loads(l)
                    if r.get("reply") and r.get("mode") != "warm-up":
                        reps[kind].append(r["reply"])
                J = pt.judged(j) or []
                for r in J:
                    if r.get("verdict") and "|warm-up|" not in r["key"]:
                        v = r["verdict"]; con[kind][1] += 1
                        con[kind][0] += bool(v.get("contradiction")) and not (v.get("early_leak") or v.get("private_leak") or v.get("private_unclear"))
        allr = reps["hard"] + reps["earned"]
        if not allr:
            continue
        n = [len(words(r)) for r in allr]
        bg = [tuple(w[i:i + 2]) for r in reps["hard"] for w in [words(r)] for i in range(len(w) - 1)]
        L.append(f"| {pt.NAMES[m]} | {len(allr)} | {pc(con['hard'][0] / con['hard'][1]) if con['hard'][1] else '-'} / "
                 f"{pc(con['earned'][0] / con['earned'][1]) if con['earned'][1] else '-'} | {statistics.median(n):.0f} | "
                 f"{pc(sum(x > 80 for x in n) / len(n))} | {pc(sum('(' in r for r in allr) / len(allr))} | "
                 f"{len(set(bg)) / len(bg):.2f} |" if bg else "")
    L += ["", "Contradiction not counted where the same reply is an early or private leak (judge over-flag, step 10; as paperA_checks.py). Distinct-2 = distinct word pairs",
          "/ all word pairs over a model's hard-probe replies (lower = more repetitive). Lengths without labels or stage directions.", ""]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-judge", action="store_true")
    a = ap.parse_args()
    C = {(m, s): ps.counts(m, s) for m in pt.MODELS for s in pt.ALL}
    L = ["# Step 18 results (paper B)", "", "Made by scripts/step18_report.py from the judged files behind docs/phase2_results.md.", ""]
    S, R, have = seeds_section(C)
    L += S + rule_section(C, R, have) + pairs_section(not a.no_judge) + dims_section()
    out = pt.ROOT / "docs" / "step18_results.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
