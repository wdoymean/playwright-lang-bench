"""Runs every benchmark and writes results/raw.json and results/summary.md.

    python run.py [--rounds 3] [--startup-runs 10] [--suite-runs 3]

Expects the test page to be served at BENCH_URL (default http://127.0.0.1:8765/):
    python -m http.server 8765 --bind 127.0.0.1 --directory site

Languages are interleaved and their order is shuffled every round, so a slow minute of the
machine (an update, a virus scan) is spread over all of them instead of hitting one.
"""
import argparse
import json
import os
import platform
import random
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = os.environ.get("BENCH_URL", "http://127.0.0.1:8765/")
PY = str(ROOT / "python" / ".venv" / "Scripts" / "python.exe") if os.name == "nt" else str(ROOT / "python" / ".venv" / "bin" / "python")
NODE = shutil.which("node")
MVN = shutil.which("mvn")
JAVA_CP = os.pathsep.join([str(ROOT / "java" / "target" / "classes"), (ROOT / "java" / "cp.txt").read_text().strip()])

BASE_ENV = {**os.environ, "BENCH_URL": URL, "NODE_USE_SYSTEM_CA": "0"}

STARTUP = {
    "node": ([NODE, "bench.mjs", "startup"], "node", {}),
    "python-sync": ([PY, "bench_sync.py", "startup"], "python", {}),
    "python-async": ([PY, "bench_async.py", "startup"], "python", {}),
    "java": (["java", "-cp", JAVA_CP, "bench.Bench", "startup"], "java", {}),
    "java-skip-install": (["java", "-cp", JAVA_CP, "bench.Bench", "startup"], "java",
                          {"PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1"}),
    "java-skip-install-system-node": (["java", "-cp", JAVA_CP, "bench.Bench", "startup"], "java",
                                      {"PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1", "PLAYWRIGHT_NODEJS_PATH": NODE}),
}

BENCH = {
    "node": ([NODE, "bench.mjs"], "node"),
    "python-sync": ([PY, "bench_sync.py"], "python"),
    "python-async": ([PY, "bench_async.py"], "python"),
    "java": (["java", "-cp", JAVA_CP, "bench.Bench"], "java"),
}


def suite_cmd(lang, workers):
    if lang == "node":
        return [NODE, "node_modules/@playwright/test/cli.js", "test"], "node", {"WORKERS": str(workers)}
    if lang == "python":
        xdist = ["-p", "no:xdist"] if workers == 1 else ["-n", str(workers)]
        return [PY, "-m", "pytest", *xdist, "--base-url", URL.rstrip("/")], "python", {}
    if lang == "java":
        return [MVN, "-o", "-q", "surefire:test",
                f"-Djunit.jupiter.execution.parallel.config.fixed.parallelism={workers}",
                f"-Djunit.jupiter.execution.parallel.config.fixed.max-pool-size={workers}"], "java", {}
    raise ValueError(lang)


def timed(cmd, cwd, extra_env=None):
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=ROOT / cwd, env={**BASE_ENV, **(extra_env or {})},
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    elapsed = (time.perf_counter() - t0) * 1000
    if proc.returncode != 0:
        sys.exit(f"FAILED {cmd} in {cwd}\n{proc.stdout[-3000:]}\n{proc.stderr[-3000:]}")
    return elapsed, proc.stdout


def shuffled(items):
    items = list(items)
    random.shuffle(items)
    return items


def med(xs):
    return statistics.median(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--startup-runs", type=int, default=10)
    ap.add_argument("--suite-runs", type=int, default=3)
    args = ap.parse_args()

    raw = {
        "env": {
            "platform": platform.platform(),
            "cpu": platform.processor(),
            "node": subprocess.run([NODE, "--version"], capture_output=True, text=True).stdout.strip(),
            "python": sys.version.split()[0],
            "java": subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0],
            "started": time.strftime("%Y-%m-%d %H:%M:%S"),
        },
        "startup": {k: [] for k in STARTUP},
        "bench": {k: [] for k in BENCH},
        "suite": {},
        "maven_overhead": [],
    }

    # Warm the OS file cache once per language so the first measured run is not a disk read,
    # and run every suite once: Maven resolves the Surefire provider on its first test run.
    for name, (cmd, cwd, env) in STARTUP.items():
        timed(cmd, cwd, env)
    for lang in ("node", "python", "java"):
        timed(*suite_cmd(lang, 1))
    raw["env"]["cpus"] = os.cpu_count()

    print("startup", flush=True)
    for i in range(args.startup_runs):
        for name in shuffled(STARTUP):
            cmd, cwd, env = STARTUP[name]
            ms, _ = timed(cmd, cwd, env)
            raw["startup"][name].append(ms)
        print(f"  run {i + 1}/{args.startup_runs}", flush=True)

    print("bench", flush=True)
    for r in range(args.rounds):
        for name in shuffled(BENCH):
            cmd, cwd = BENCH[name]
            _, out = timed(cmd, cwd)
            raw["bench"][name].append(json.loads(out.strip().splitlines()[-1])["scenarios"])
            print(f"  round {r + 1}/{args.rounds} {name}", flush=True)

    print("suite", flush=True)
    for workers in (1, 4):
        key = f"workers={workers}"
        raw["suite"][key] = {lang: [] for lang in ("node", "python", "java")}
        for i in range(args.suite_runs):
            for lang in shuffled(("node", "python", "java")):
                cmd, cwd, env = suite_cmd(lang, workers)
                ms, _ = timed(cmd, cwd, env)
                raw["suite"][key][lang].append(ms)
            print(f"  {key} run {i + 1}/{args.suite_runs}", flush=True)
    for _ in range(args.suite_runs):
        ms, _ = timed([MVN, "-o", "-q", "validate"], "java")
        raw["maven_overhead"].append(ms)

    raw["env"]["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "raw.json").write_text(json.dumps(raw, indent=1))
    (ROOT / "results" / "summary.md").write_text(summary(raw), encoding="utf-8")
    print(summary(raw))


def summary(raw):
    out = [f"Environment: {json.dumps(raw['env'])}", "", "## Startup, wall time of the process, ms (median, min-max)", ""]
    for name, xs in raw["startup"].items():
        out.append(f"- {name}: {med(xs):.0f} ({min(xs):.0f}-{max(xs):.0f})")

    out += ["", "## Scenarios, ms: warm median (cold median)", ""]
    langs = list(raw["bench"])
    scenarios = list(raw["bench"][langs[0]][0])
    out.append("| scenario | " + " | ".join(langs) + " |")
    out.append("|---" * (len(langs) + 1) + "|")
    for s in scenarios:
        cells = []
        for lang in langs:
            warm = [w for rnd in raw["bench"][lang] for w in rnd[s]["warm"]]
            cold = [rnd[s]["cold"] for rnd in raw["bench"][lang]]
            cells.append(f"{med(warm):.0f} ({med(cold):.0f})")
        out.append(f"| {s} | " + " | ".join(cells) + " |")

    out += ["", "## Suite of 40 tests through the native runner, wall time ms (median, min-max)", ""]
    for key, by_lang in raw["suite"].items():
        for lang, xs in by_lang.items():
            out.append(f"- {key} {lang}: {med(xs):.0f} ({min(xs):.0f}-{max(xs):.0f})")
    xs = raw["maven_overhead"]
    out.append(f"- maven `-o -q validate` alone: {med(xs):.0f} ({min(xs):.0f}-{max(xs):.0f})")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
