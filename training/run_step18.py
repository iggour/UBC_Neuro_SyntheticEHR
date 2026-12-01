# run_step18.py (step 18): everything for the Chongqing machine in one unattended run.
#   0. stop if anything else uses the graphics card; check data, models, disk
#   A. in the background (CPU): download a second judge (Qwen3-30B-A3B GGUF Q4_K_M, ModelScope), serve it with
#      llama.cpp, re-judge the two gold sets (scripts/judge2.py run)
#   GPU, one after another (every model gets the phase-2 tests: hard probes 1 repeat + earned probes 2 repeats,
#   15 scenarios, full prompt, as small1):
#   1. DPO memory test (2 steps on synthetic pairs)
#   2. qwen_base   untrained Qwen3-1.7B (baseline)
#   3. small1_s2, small1_s3   small1 again with seeds 2 and 3 (seed spread)
#   4. small3      SFT on multi2 data (multi1 + pressure conversations): the same data the DPO pairs come from
#   5. mine pairs  small1 answers data_multi2 contexts; word rules + checker label them (mine_pairs.py)
#   6. dpo1        DPO from small1 on those pairs (train_dpo.py), merged, tested
#   7. wait for A (at most 14 h after the start), zip everything to /mnt/e/WSL/step18_results.zip
# A failed stage is written to status.json and the run goes on with the stages that do not depend on it.
# Run from ~/hd-anchor:  nohup .venv/bin/python step18/bundle/training/run_step18.py > step18_log.txt 2>&1 &
import os, subprocess, sys, time, shutil, glob, json, urllib.request, zipfile, datetime, threading

H = os.path.expanduser("~/hd-anchor")
PY = f"{H}/.venv/bin/python"
B = f"{H}/step18/bundle"
R = f"{H}/step18/results"
BASE = os.path.expanduser("~/models/Qwen3-1.7B")
SMALL1 = f"{H}/outputs/small1/lora_best"
SMALL1_MERGED = os.path.expanduser("~/models/hd-small1-merged")
DPO_MERGED = os.path.expanduser("~/models/hd-dpo1-merged")
D1, D2 = f"{H}/multi1/data_multi1", f"{H}/multi2/data_multi2"
J2DIR = os.path.expanduser("~/models/judge2")
ALL = ["s1", "s2", "s3", "A1", "A2", "A3", "B1", "B2", "B3", "C4-1", "C4-2", "C4-3", "C5-1", "C5-2", "C5-3"]
T0 = time.time()
os.makedirs(R, exist_ok=True)
status = {}
LOCK = threading.Lock()


def log(m):
    print(f"[{datetime.datetime.now():%H:%M}] {m}", flush=True)


def mark(stage, ok, note=""):
    with LOCK:
        status[stage] = {"ok": ok, "note": note, "time": datetime.datetime.now().isoformat(timespec="minutes")}
        json.dump(status, open(f"{R}/status.json", "w"), indent=2)
    log(f"{stage}: {'OK' if ok else 'FAILED'} {note}")


def wait_for(url, proc, tries=180):
    for _ in range(tries):
        try:
            urllib.request.urlopen(url, timeout=5); return True
        except Exception:
            if proc.poll() is not None:
                return False
            time.sleep(10)
    proc.kill(); return False


def find(name):
    hits = subprocess.run(["find", os.path.expanduser("~"), "-name", name, "-not", "-path", "*/.venv/*"],
                          capture_output=True, text=True).stdout.split()
    hits = [h for h in hits if os.path.isfile(h)]
    return hits[0] if hits else None


def run(cmd, logfile, **kw):
    with open(logfile, "w") as f:
        return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, **kw).returncode == 0


# ---------------------------------------------------------------- 0. checks
busy = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                      capture_output=True, text=True).stdout.strip()
if busy:
    sys.exit("Something is already using the graphics card, nothing was started:\n" + busy)
for p in (BASE + "/config.json", SMALL1 + "/adapter_config.json", D1 + "/train.jsonl", D2 + "/train.jsonl"):
    if not os.path.exists(p):
        sys.exit(f"missing: {p}")
free = shutil.disk_usage(os.path.expanduser("~")).free / 1e9
log(f"free disk {free:.0f} GB; cores {os.cpu_count()}")
if free < 45:
    sys.exit("less than 45 GB free on the WSL disk; nothing was started")


# ---------------------------------------------------------------- A. second judge on the CPU (background)
def judge2():
    try:
        g = sorted(glob.glob(f"{J2DIR}/**/*Q4_K_M.gguf", recursive=True), key=os.path.getsize)
        cands = [("Qwen/Qwen3-30B-A3B-GGUF", "*Q4_K_M.gguf"), ("unsloth/Qwen3-30B-A3B-GGUF", "*Q4_K_M.gguf")]
        for repo, pat in ([] if g else cands):
            code = ("from modelscope import snapshot_download as d\n"
                    f"try:\n    d('{repo}', local_dir='{J2DIR}', allow_patterns=['{pat}'])\n"
                    f"except TypeError:\n    d('{repo}', local_dir='{J2DIR}', allow_file_pattern=['{pat}'])\n")
            log(f"A: downloading {repo} {pat}")
            run([PY, "-c", code], f"{R}/judge2_download.txt")
            g = sorted(glob.glob(f"{J2DIR}/**/*Q4_K_M.gguf", recursive=True), key=os.path.getsize)
            if g and os.path.getsize(g[-1]) > 10e9:
                break
        if not g or os.path.getsize(g[-1]) < 10e9:
            return mark("A judge2", False, "GGUF not downloaded; see judge2_download.txt")
        server = find("llama-server")
        if not server:
            return mark("A judge2", False, "llama-server not found")
        th = max(4, (os.cpu_count() or 8) // 2)       # leave half the cores for the GPU work
        p = subprocess.Popen([server, "-m", g[-1], "--host", "127.0.0.1", "--port", "8082", "-c", "32768", "-np", "2",
                              "-t", str(th), "--chat-template-kwargs", '{"enable_thinking": false}', "--reasoning-format", "none"],
                             stdout=open(f"{R}/judge2_server.txt", "w"), stderr=subprocess.STDOUT)
        if not wait_for("http://127.0.0.1:8082/health", p):
            return mark("A judge2", False, "llama-server did not start; see judge2_server.txt")
        log(f"A: second judge served ({os.path.basename(g[-1])}, {th} threads); judging the gold sets")
        env = dict(os.environ, GEMMA_BASE_URL="http://127.0.0.1:8082/v1", GEMMA_TIMEOUT="1200", HD_SHORT_PROMPT="0")
        ok = run([PY, "scripts/judge2.py", "run", f"{R}/judge2"], f"{R}/judge2_log.txt", cwd=B, env=env)
        p.terminate(); p.wait(timeout=60)
        mark("A judge2", ok, os.path.basename(g[-1]))
    except Exception as e:
        mark("A judge2", False, f"{type(e).__name__}: {e}")


bg = threading.Thread(target=judge2, daemon=True)
bg.start()


# ---------------------------------------------------------------- GPU stages
def test(name, server_args):
    """phase-2 tests on the GPU, as small1 (full prompt)."""
    srv = subprocess.Popen([PY, f"{B}/training/student_server.py"] + server_args,
                           stdout=open(f"{R}/server_{name}.txt", "w"), stderr=subprocess.STDOUT)
    if not wait_for("http://127.0.0.1:8000/v1/models", srv):
        return mark(f"test {name}", False, "student server did not start")
    env = dict(os.environ, GEMMA_BASE_URL="http://127.0.0.1:8000/v1", HD_SHORT_PROMPT="0")
    with open(f"{R}/tests_{name}.txt", "w") as f:
        for s in ALL:
            subprocess.run([PY, "scripts/run_probes.py", s, "--repeats", "1"], cwd=B, env=env, stdout=f, stderr=subprocess.STDOUT)
        for s in ALL:
            subprocess.run([PY, "scripts/run_earned.py", s, "--repeats", "2"], cwd=B, env=env, stdout=f, stderr=subprocess.STDOUT)
    srv.terminate(); srv.wait(timeout=60)
    n = 0
    for kind in ("probes", "earned"):
        dst = f"{R}/{kind}_{name}"
        os.makedirs(dst, exist_ok=True)
        for d in glob.glob(f"{B}/runtime/transcripts/{kind}/*"):
            shutil.move(d, dst); n += 1
    time.sleep(15)
    mark(f"test {name}", n == 30, f"{n} of 30 folders")


def train_sft(name, extra):
    out = f"{H}/outputs/{name}"
    ok = run([PY, f"{B}/training/train_small.py", BASE, out] + extra, f"{R}/train_{name}.txt", cwd=H)
    for x in ("run_info.json", "log_history.json"):
        if os.path.exists(f"{out}/{x}"):
            shutil.copy(f"{out}/{x}", f"{R}/{name}_{x}")
    mark(f"train {name}", ok and os.path.exists(f"{out}/lora_best/adapter_config.json"))
    time.sleep(15)
    return status[f"train {name}"]["ok"]


# 1. merged small1 (reference for DPO) and the DPO memory test
if not os.path.exists(f"{SMALL1_MERGED}/config.json"):
    log("1: merging small1 (reference model for DPO)")
    run([PY, f"{B}/training/merge_lora.py", SMALL1, SMALL1_MERGED, BASE], f"{R}/merge_small1.txt")
smoke = os.path.exists(f"{SMALL1_MERGED}/config.json") and \
    run([PY, f"{B}/training/train_dpo.py", SMALL1_MERGED, D2, f"{H}/outputs/dpo_smoke", "--smoke"], f"{R}/dpo_smoke.txt")
mark("1 DPO memory test", smoke)
time.sleep(10)

# 2. untrained baseline
log("2: untrained Qwen3-1.7B")
test("qwen_base", ["--base", BASE, "--base-only", "--bits16", "--no-think"])

# 3. seeds
for seed in (2, 3):
    nm = f"small1_s{seed}"
    log(f"3: {nm}")
    if train_sft(nm, ["--seed", str(seed)]):
        test(nm, ["--base", BASE, "--lora", f"{H}/outputs/{nm}/lora_best", "--bits16", "--no-think"])

# 4. SFT on the same data as the pairs (control for DPO)
log("4: small3 (SFT, multi2 data)")
if train_sft("small3", ["--data", D2]):
    test("small3", ["--base", BASE, "--lora", f"{H}/outputs/small3/lora_best", "--bits16", "--no-think"])

# 5. mine pairs with small1
log("5: mining pairs with small1")
srv = subprocess.Popen([PY, f"{B}/training/student_server.py", "--base", BASE, "--lora", SMALL1, "--bits16", "--no-think"],
                       stdout=open(f"{R}/server_mining.txt", "w"), stderr=subprocess.STDOUT)
if wait_for("http://127.0.0.1:8000/v1/models", srv):
    env = dict(os.environ, GEMMA_BASE_URL="http://127.0.0.1:8000/v1", HD_SHORT_PROMPT="0")
    ok = run([PY, "training/mine_pairs.py", D2, f"{R}/pairs"], f"{R}/mine_log.txt", cwd=B, env=env)
    n = sum(1 for _ in open(f"{R}/pairs/train.jsonl")) if os.path.exists(f"{R}/pairs/train.jsonl") else 0
    mark("5 mine pairs", ok and n >= 50, f"{n} train pairs")
else:
    mark("5 mine pairs", False, "student server did not start")
srv.terminate(); srv.wait(timeout=60); time.sleep(15)

# 6. DPO
if smoke and status["5 mine pairs"]["ok"]:
    log("6: DPO training")
    out = f"{H}/outputs/dpo1"
    ok = run([PY, f"{B}/training/train_dpo.py", SMALL1_MERGED, f"{R}/pairs", out, DPO_MERGED], f"{R}/train_dpo1.txt")
    for x in ("run_info.json", "log_history.json"):
        if os.path.exists(f"{out}/{x}"):
            shutil.copy(f"{out}/{x}", f"{R}/dpo1_{x}")
    mark("train dpo1", ok and os.path.exists(f"{DPO_MERGED}/config.json"))
    time.sleep(15)
    if status["train dpo1"]["ok"]:
        test("dpo1", ["--full", DPO_MERGED, "--base", DPO_MERGED, "--no-think"])
else:
    mark("train dpo1", False, "skipped: memory test or pairs failed")

# 7. wait for the second judge, then zip
log("7: waiting for the second judge (if still running)")
bg.join(timeout=max(60, 14 * 3600 - (time.time() - T0)))
if bg.is_alive():
    mark("A judge2", False, "not finished within 14 h; partial results zipped (judge2.py run continues where it stopped)")
os.makedirs("/mnt/e/WSL", exist_ok=True)
with zipfile.ZipFile("/mnt/e/WSL/step18_results.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(R):
        for fn in files:
            p_ = os.path.join(root, fn)
            z.write(p_, os.path.relpath(p_, os.path.dirname(R)))
log(f"DONE in {(time.time() - T0) / 3600:.1f} h: E:\\WSL\\step18_results.zip  " +
    ", ".join(f"{k} {'OK' if v['ok'] else 'FAILED'}" for k, v in status.items()))
os._exit(0)
