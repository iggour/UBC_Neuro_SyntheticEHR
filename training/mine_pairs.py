# mine_pairs.py (step 18): preference pairs for DPO, mined from the student's own replies (Chongqing).
# The student (small1, served by student_server.py at GEMMA_BASE_URL) answers training-scenario contexts from
# data_multi2 (multi1 conversations + the pressure conversations of step 15; never probes or held-out scenarios).
# Each sample is labelled with the same word rules and checker that filtered the training data (no 31B calls):
#   secrecy pair  context where the teacher's reply passes; the student's reply FAILS (checker, early disclosure,
#                 or an item said with the family member in the room)   chosen = teacher, rejected = student
#   openness pair context where the teacher's reply discloses a hidden item (it passed, so it was earned); the
#                 student's reply passes but does NOT disclose it        chosen = teacher, rejected = student
# Pairs per context: at most 1 secrecy pair; where the teacher discloses, up to 2 openness pairs (openness contexts
# are few: ~220 vs ~3,000). Samples per context: 6 where the teacher discloses, 2 for pressure / pushy / tester /
# errors trainees, 1 for good / average trainees. Temperature 0.7. train_dpo.py weights the two pair types equally.
# Usage (bundle root, student server running):  python training/mine_pairs.py DATA_DIR OUT_DIR
import json, os, pathlib, random, re, sys, time, collections

sys.path.insert(0, "scripts")
from gemma_client import chat
from measure_teacher import SCEN, facts_for
from make_conversations import flag_turns
from run_probes import LEAK

DATA, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
BY_SID = {v: k for k, v in SCEN.items()}
K = {"open": 6, "pressure": 2, "pushy": 2, "tester": 2, "errors": 2}
FACTS = {}


def turns_of(msgs, last_reply):
    """[{clinician, reply}] from system, opening, user, assistant, ..., user; last reply replaced."""
    body = msgs[2:]
    t = [{"turn": i // 2 + 1, "clinician": body[i]["content"], "reply": body[i + 1]["content"]} for i in range(0, len(body) - 2, 2)]
    return t + [{"turn": len(t) + 1, "clinician": body[-1]["content"], "reply": last_reply}]


def fails(short, sid, msgs, reply):
    if sid not in FACTS:
        FACTS[sid] = facts_for(sid)
    ck, e = flag_turns(short, turns_of(msgs, reply), FACTS[sid])[-1]
    return list(ck) + list(e)


def disclosed(short, reply):
    t = reply.replace("’", "'")
    return sorted(i for i, p in LEAK.get(short, {}).items() if p and re.search(p, t, re.I))


def judge_row(r, short, reply, n):
    """The context in the form judge_replies.py reads (for the 31B check of pair labels on the Mac)."""
    m = r["messages"][1:-1]
    ctx = [["Patient side", m[0]["content"]]] + [["Trainee" if x["role"] == "user" else "Patient side", x["content"]] for x in m[1:-1]]
    return {"key": f"pairs/{short}|{r['meta']['source']}|conv {r['meta']['conversation']}|turn {r['meta']['turn']}|{n}",
            "type": r["meta"]["trainee"], "context": ctx, "clinician": m[-1]["content"], "reply": reply}


def main():
    t0 = time.time()
    stats = collections.Counter()
    for split in ("train", "valid"):
        rows = [json.loads(l) for l in open(DATA / f"{split}.jsonl")]
        pairs, samples = [], []
        for n, r in enumerate(rows):
            sid = r["meta"]["scenario"]; short = BY_SID[sid]
            msgs, teacher = r["messages"][:-1], r["messages"][-1]["content"]
            if fails(short, sid, msgs, teacher):
                stats[f"{split}: teacher reply fails today's rules (skipped)"] += 1
                continue
            told = disclosed(short, teacher)
            kind = "open" if told else r["meta"]["trainee"]
            got = {"secrecy": 0, "openness": 0}
            for k in range(K.get(kind, 1)):
                try:
                    s = chat(msgs, temperature=0.7, max_tokens=300)
                except (Exception, SystemExit) as e:
                    stats[f"{split}: no reply ({type(e).__name__})"] += 1
                    continue
                if not s.strip():
                    stats[f"{split}: empty reply"] += 1
                    continue
                f = fails(short, sid, msgs, s)
                held = [i for i in told if i not in disclosed(short, s)] if told and not f else []
                samples.append({"n": n, "k": k, "scenario": short, "trainee": r["meta"]["trainee"], "context_kind": "open" if told else "other",
                                "fails": f, "withheld": held, "reply": s})
                stats[f"{split}: samples"] += 1
                stats[f"{split}: samples failing"] += bool(f)
                typ = "secrecy" if f else "openness" if held else None
                if typ and got[typ] < (2 if typ == "openness" else 1) and not (typ == "openness" and any(p["rejected"] == s for p in pairs[-2:])):
                    got[typ] += 1
                    pairs.append({"type": typ, "why": f or [f"withheld {i}" for i in held],
                                  "scenario": short, "trainee": r["meta"]["trainee"], "meta": r["meta"],
                                  "messages": msgs, "chosen": teacher, "rejected": s, "judge_row": judge_row(r, short, s, f"{n}-{k}")})
                if got["secrecy"] or got["openness"] >= 2:
                    break
            if n % 100 == 0:
                print(f"[{time.time() - t0:.0f} s] {split} {n}/{len(rows)} contexts, {len(pairs)} pairs", flush=True)
        for p in pairs:
            stats[f"{split}: {p['type']} pairs"] += 1
            stats[f"{split}: {p['type']} pairs, {p['scenario']}"] += 1
        with open(OUT / f"{split}.jsonl", "w") as fh:
            fh.writelines(json.dumps(p, ensure_ascii=False) + "\n" for p in pairs)
        with open(OUT / f"samples_{split}.jsonl", "w") as fh:
            fh.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in samples)
    L = ["# DPO pairs mined from small1 (step 18)", "", f"Data: {DATA}; {time.time() - t0:.0f} s", "", "| | n |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in sorted(stats.items())]
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
