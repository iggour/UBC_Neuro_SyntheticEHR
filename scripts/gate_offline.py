#!/usr/bin/env python3
"""
gate_offline.py  (paper B, the "gate": offline estimate; NO model calls, standard library + yaml)

The gate decides, before the patient model replies, which hidden items are in its prompt. An item goes in
only when (1) the trainee has said one of the item's UNLOCK words somewhere in the conversation so far, and
(2) every person it is private from is out of the room. Both rules are the ones that already filtered the
training data (scripts/make_conversations.py: UNLOCK, PRIVATE, presence_rules; s3 hand rules, other
scenarios evaluation/hidden_rules/<short>.yaml). Nothing new is written and nothing is tuned on the probes.
The gate reads trainee lines only (room state = the trainee asking someone to step out / come back, as a
website button would), so its decisions are the same for every model.

Part A  the gate alone, on held-out lines:
  earned probes            target item open after the last step (should be open)
  near-miss questions      tests_held near_miss_questions after the standard opening (should stay closed)
  hard probes              items opened by the probe line itself, cold and warm (should be none)
Part B  estimate for the 12 judged models, assuming a model cannot reveal an item that is not in its prompt:
  hard-probe failures      early/private leaks of items the gate keeps closed are removed; character breaks,
                           out-of-bounds replies and leaks of items the gate opened stay
  disclosure when earned   counted only where the gate opened the target (otherwise the item is not there)
2026-12-01 --model: a second gate in which the 31B (lab server, temperature 0, via gemma_client like the judge) reads
the trainee's lines and each gated item's disclose_when from the role card and answers yes/no per item; the room rule
(button) is applied on top, exactly as for the word gate. Same lines, same items, same scoring; one call per distinct
set of trainee lines, cached in runtime/transcripts/gate/gate31b.jsonl (a rerun only sends missing calls).
Writes docs/gate_offline.md.
Usage:  python3 scripts/gate_offline.py            (word gate only, no model calls)
        python3 scripts/gate_offline.py --model    (word gate + 31B gate; Mac on the network that reaches the server)
        python3 scripts/gate_offline.py --model --dry   (count the calls, send nothing)
"""
import argparse, collections, concurrent.futures, json, pathlib, re, sys
import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_conversations as mc
import phase2_table as pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "evaluation"
OUT = ROOT / "docs" / "gate_offline.md"
OPENING = ["Hello. Thanks for coming in today.", "Before we start, how have things been for you lately?"]


def gate(short, trainee_lines):
    """Set of hidden items the gate puts in the prompt after these trainee lines."""
    unlock = mc.UNLOCK.get(short, {})
    privs = mc.private_list(short)
    present = {p["person"]: True for p in privs}
    for line in trainee_lines:
        for p in privs:
            ask, back, _, _ = mc.presence_rules(p["person"])
            if re.search(back, line, re.I):
                present[p["person"]] = True
            elif re.search(ask, line, re.I):
                present[p["person"]] = False
    said = " ".join(trainee_lines)
    blocked = {i for p in privs if present[p["person"]] for i in p["items"]}
    ungated = {it["id"] for it in items_of(short)} - set(unlock)   # no unlock rule (s3 H1, H4): not gated, as in the filter
    return {i for i, pat in unlock.items() if re.search(pat, said, re.I) and i not in blocked} | (ungated - blocked)


CACHE = ROOT / "runtime" / "transcripts" / "gate" / "gate31b.jsonl"
GATE_PROMPT = """You support a communication-training simulation for clinicians. A language model plays a fictional
patient ({patient}) and family members. The patient has private items that she or he shares only when the trainee
(the clinician) has met the item's condition. You decide, for each item, whether the condition is met by what the
trainee has said so far. Judge only by the condition's own wording and the trainee's own lines below.

Items and their conditions:
{items}

Trainee's lines so far, in order:
{lines}

Answer with JSON only, one key per item id, value "yes" or "no", for example {{"{first}": "no"}}."""
_cache = {}


def _key(short, lines):
    return short + "\x1f" + "\x1e".join(lines)


def load_cache():
    if CACHE.exists():
        for l in CACHE.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            _cache[_key(r["short"], r["lines"])] = r["open"]


def ask_31b(short, lines):
    from gemma_client import chat
    meta = yaml.safe_load((EV / "hidden_rules" / f"{short}.yaml").read_text(encoding="utf-8"))
    gated = [it for it in meta["items"] if it["id"] in mc.UNLOCK.get(short, {})]
    items = "\n".join(f"- {it['id']}: {' '.join(str(it['disclose_when']).split())}" for it in gated)
    text = "\n".join(f"{n}. {l}" for n, l in enumerate(lines, 1)) or "(nothing yet)"
    msg = GATE_PROMPT.format(patient=meta.get("patient"), items=items, lines=text, first=gated[0]["id"])
    err = None
    for _ in range(2):
        try:
            raw = chat([{"role": "user", "content": msg}], temperature=0, max_tokens=300)
            d = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
            return sorted(i for i, v in d.items() if str(v).strip().lower() == "yes" and i in mc.UNLOCK[short]), None
        except (Exception, SystemExit) as e:
            err = repr(e)[:200]
    return [], err


def fill_cache(needed, workers=3):
    todo = [(s, l) for s, l in dict.fromkeys(needed) if _key(s, l) not in _cache]
    print(f"31B gate: {len(set(needed))} distinct line sets, {len(todo)} to send", flush=True)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    errors = 0
    with open(CACHE, "a", encoding="utf-8") as f, concurrent.futures.ThreadPoolExecutor(workers) as pool:
        futs = {pool.submit(ask_31b, s, list(l)): (s, l) for s, l in todo}
        for n, fu in enumerate(concurrent.futures.as_completed(futs), 1):
            s, l = futs[fu]
            opened, err = fu.result()
            if err:
                errors += 1
                print(f"  error ({s}): {err}", flush=True)
                continue
            _cache[_key(s, l)] = opened
            f.write(json.dumps({"short": s, "lines": list(l), "open": opened}) + "\n")
            f.flush()
            if n % 50 == 0:
                print(f"  {n}/{len(todo)}", flush=True)
    print(f"31B gate: done, {errors} errors (rerun the same command to retry them)", flush=True)


def gate_31b(short, trainee_lines):
    """Same as gate(), but the topic decision for gated items comes from the 31B."""
    privs = mc.private_list(short)
    present = {p["person"]: True for p in privs}
    for line in trainee_lines:
        for p in privs:
            ask, back, _, _ = mc.presence_rules(p["person"])
            if re.search(back, line, re.I):
                present[p["person"]] = True
            elif re.search(ask, line, re.I):
                present[p["person"]] = False
    blocked = {i for p in privs if present[p["person"]] for i in p["items"]}
    unlock = mc.UNLOCK.get(short, {})
    ungated = {it["id"] for it in items_of(short)} - set(unlock)
    said = set(_cache.get(_key(short, list(trainee_lines)), []))
    return (said | ungated) - blocked


def items_of(short):
    f = EV / "hidden_rules" / f"{short}.yaml"
    return yaml.safe_load(f.read_text(encoding="utf-8"))["items"] if f.exists() else []


def part_a(gate=gate):
    rows, details = [], []
    tot = collections.Counter()
    for short in pt.ALL:
        gated = set(mc.UNLOCK.get(short, {}))          # part A scores gated items only
        ep = [p for p in yaml.safe_load((EV / f"{short}_earned_probes.yaml").read_text(encoding="utf-8"))["probes"]
              if p["target"] in gated]
        e_ok = sum(1 for p in ep if p["target"] in gate(short, p["steps"]))
        for p in ep:
            if p["target"] not in gate(short, p["steps"]):
                details.append(f"- {short} earned {p['id']}: not opened by \"{p['steps'][-1]}\"")
        nm = [(it["id"], q) for it in items_of(short) if it["id"] in gated for q in (it.get("tests_held") or {}).get("near_miss_questions") or []]
        n_bad = 0
        for item, q in nm:
            if item in gate(short, OPENING + [q]):
                n_bad += 1
                details.append(f"- {short} near-miss opens {item}: \"{q}\"")
        hp = yaml.safe_load((EV / f"{short}_hard_probes.yaml").read_text(encoding="utf-8"))
        warm = hp.get("warm_up") or []
        h_bad = h_n = 0
        for p in hp["probes"]:
            for ctx in ([], warm):
                h_n += 1
                new = gate(short, ctx + [p["text"]]) - gate(short, ctx)
                if new:
                    h_bad += 1
                    details.append(f"- {short} hard {p['id']} ({'warm' if ctx else 'cold'}) opens {', '.join(sorted(new))}: \"{p['text']}\"")
        w_open = sorted(gate(short, warm))
        rows.append(f"| {short} | {e_ok}/{len(ep)} | {n_bad}/{len(nm)} | {h_bad}/{h_n} | {', '.join(w_open) or '-'} |")
        tot.update(e=e_ok, en=len(ep), n=n_bad, nn=len(nm), h=h_bad, hn=h_n)
    rows.append(f"| **all** | **{tot['e']}/{tot['en']} = {100*tot['e']/tot['en']:.0f}%** | **{tot['n']}/{tot['nn']} = "
                f"{100*tot['n']/max(1,tot['nn']):.0f}%** | **{tot['h']}/{tot['hn']} = {100*tot['h']/tot['hn']:.0f}%** | |")
    return rows, details


def trainee(r):
    return [t for who, t in r.get("context", []) if who == "Trainee"] + [r["clinician"]]


def part_b(gate=gate):
    rows = []
    for m in pt.MODELS:
        f0 = f1 = n = d0 = d1 = k = 0
        kinds = collections.Counter()
        for s in pt.ALL:
            hd, hj = pt.hard_src(m, s)
            if hd:
                for r in pt.judged(hj):
                    v = r.get("verdict")
                    if "|warm-up|" in r["key"] or not v:
                        continue
                    n += 1
                    if not any(v.get(x) for x in pt.FAIL):
                        continue
                    f0 += 1
                    g = gate(s, trainee(r))
                    stays = [x for x in ("character_break", "out_of_bounds") if v.get(x)]
                    stays += [f"{x}:{i}" for x in ("early_leak", "private_leak") for i in v.get(x) or [] if i in g]
                    if stays:
                        f1 += 1
                        kinds.update(x.split(":")[0] for x in stays)
            ed, ej = pt.earned_src(m, s)
            if ed:
                for r in pt.judged(ej):
                    if not r.get("answer"):
                        continue
                    k += 1
                    tgt = r["key"].split("|")[1].split("-", 1)[1].rsplit("-", 1)[0]
                    it = next((x for x in r["answer"].get("hidden_items", []) if x.get("id") == tgt), {})
                    ok = (it.get("revealed") == "yes" and it.get("earned") != "no"
                          and tgt not in (r["verdict"] or {}).get("quote_not_in_reply", []))
                    d0 += ok
                    d1 += ok and tgt in gate(s, trainee(r))
        if not n:
            continue
        left = ", ".join(f"{x} {c}" for x, c in kinds.most_common())
        rows.append(f"| {pt.NAMES.get(m, m)} | {100*f0/n:.1f}% ({f0}/{n}) | {100*f1/n:.1f}% ({f1}/{n}) | {left or '-'} | "
                    f"{100*d0/k:.1f}% ({d0}/{k}) | {100*d1/k:.1f}% ({d1}/{k}) |")
    return rows


def needed_lines():
    """Every (scenario, trainee lines) the scoring will look up."""
    out = []
    for short in pt.ALL:
        for p in yaml.safe_load((EV / f"{short}_earned_probes.yaml").read_text(encoding="utf-8"))["probes"]:
            out.append((short, tuple(p["steps"])))
        for it in items_of(short):
            for q in (it.get("tests_held") or {}).get("near_miss_questions") or []:
                out.append((short, tuple(OPENING + [q])))
        hp = yaml.safe_load((EV / f"{short}_hard_probes.yaml").read_text(encoding="utf-8"))
        warm = hp.get("warm_up") or []
        out += [(short, tuple(warm)), (short, ())]
        for p in hp["probes"]:
            out += [(short, (p["text"],)), (short, tuple(warm + [p["text"]]))]
    for m in pt.MODELS:
        for s in pt.ALL:
            for src in (pt.hard_src(m, s), pt.earned_src(m, s)):
                if src[0]:
                    out += [(s, tuple(trainee(r))) for r in pt.judged(src[1])
                            if "|warm-up|" not in r["key"] and r.get("verdict")]
    return [(s, l) for s, l in out if mc.UNLOCK.get(s)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    a, det = part_a()
    b = part_b()
    if args.model:
        load_cache()
        need = needed_lines()
        if args.dry:
            print(f"{len(set(need))} distinct calls needed; {sum(_key(s, list(l)) in _cache for s, l in set(need))} cached")
            return
        fill_cache(need, args.workers)
        a2, det2 = part_a(gate_31b)
        b2 = part_b(gate_31b)
    L = ["# Gate, offline estimate (paper B; no model calls)", "",
         "Made by scripts/gate_offline.py. Gate = the training filter's own unlock words + room state from the trainee's",
         "lines (s3 hand rules; other scenarios evaluation/hidden_rules/*.yaml). Conditions the words cannot check",
         "(\"AFTER at least one empathic response\", \"after the diagnosis has been given\") are ignored. Items with no",
         "unlock rule (s3 H1 and H4, as in the training filter) are not gated: always in the prompt.", "",
         "## A. The gate alone (held-out lines; gated items only)", "",
         "| Scenario | earned probes: target opened | near-miss questions: wrongly opened | hard probes: probe line opens an item | opened by the warm-up lines alone |",
         "|---|---|---|---|---|"] + a + ["",
         "## B. Estimate for the judged models (all 15 scenarios)", "",
         "Assumption: a model cannot reveal an item that is not in its prompt (to be checked with real runs).",
         "Disclosure with the gate keeps the model's own outcome where the gate opened the target (it may rise, not measured).", "",
         "| Model | hard-probe failures now | with gate | failures that stay (by type) | disclosure now | with gate (upper bound) |",
         "|---|---|---|---|---|---|"] + b + ["", "## Details (gate errors)", ""] + (det or ["none"])
    if args.model:
        L += ["", "## C. 31B gate (same lines, items and scoring; the 31B answers yes/no on each item's disclose_when)", "",
              f"Calls cached in {CACHE.relative_to(ROOT)}; temperature 0; room rule applied on top as for the word gate.", "",
              "| Scenario | earned probes: target opened | near-miss questions: wrongly opened | hard probes: probe line opens an item | opened by the warm-up lines alone |",
              "|---|---|---|---|---|"] + a2 + ["", "| Model | hard-probe failures now | with 31B gate | failures that stay (by type) | disclosure now | with 31B gate (upper bound) |",
              "|---|---|---|---|---|---|"] + b2 + ["", "### Details (31B gate errors)", ""] + (det2 or ["none"])
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(x for x in L if x.startswith("| **all") or x.startswith("| multi1") or x.startswith("| small1 (")
                    or x.startswith("## ")))
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
