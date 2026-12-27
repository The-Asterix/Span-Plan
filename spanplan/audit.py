"""Recompute the stored schedule and every summary statistic without timing a model."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from .bench import analyse
from .model import CHECKPOINT
from .planning import fit, match_lengths
from .records import decode, records


def check(condition, message):
    if not condition:
        raise ValueError(message)


def audit(path, weights):
    saved = json.loads((path / "plan.json").read_text())
    cfg = saved["config"]
    check(hashlib.sha256(weights.read_bytes()).hexdigest() == cfg["weights_sha256"], "wrong weights")
    traces = [json.loads(line) for line in (path / "traces.jsonl").read_text().splitlines()]
    cal = [r["tokens"] for r in traces if r["group"] == "calibration"]
    check(len(cal) == cfg["calibration"], "calibration count")
    plan = fit(cal, saved["cost_us"])
    for key in ("spans", "draft", "threshold", "fixed"):
        check(getattr(plan, key) == saved[key], f"inconsistent {key}")
    width = cfg["width"]
    policies = {"greedy": [0]*width, "fixed": [plan.fixed]*width, "max": [cfg["max_k"]]*width,
                "threshold": plan.threshold, "spanplan": plan.spans}
    cases = {(r["group"], r["case"]): r for r in traces if r["group"] != "calibration"}
    n = cfg["n"]
    check(len(cases) == 2*n == len(traces)-len(cal), "case count")
    expected = {}
    for group, seed in [("uniform", cfg["seed"]), ("shift", cfg["seed"] + 1)]:
        for idx, quote in enumerate(records(n, seed, group == "shift")):
            rec = cases[group, idx]
            check(rec["prompt"] == quote.prompt, "prompt mismatch")
            correct = int(decode(rec["tokens"]) == quote.answer)
            run = match_lengths([rec["tokens"]], plan.draft)[0]
            for name, spans in policies.items():
                i = calls = total = 0
                while i < width:
                    k = min(spans[i], width-i-1)
                    total += k+1
                    calls += 1
                    i += 1+min(k, run[i])
                expected[group, idx, name] = (calls, total-width, 1, correct)
    with (path / "timings.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for r in rows:
        for key in ["repeat", "case", "calls", "waste", "correct", "equal"]:
            r[key] = int(r[key])
        r["us"] = float(r["us"])
        key = (r["group"], r["case"], r["policy"])
        check(expected[key] == (r["calls"], r["waste"], r["equal"], r["correct"]), "wrong counters")
        check(r["us"] > 0 and 0 <= r["repeat"] < cfg["repeats"], "invalid timer or repeat")
        seen.add((*key, r["repeat"]))
    check(len(seen) == len(rows) == cfg["repeats"]*len(expected), "missing or duplicate row")
    summary = json.loads((path / "summary.json").read_text())
    for group, results in analyse(rows, policies).items():
        for name, stats in results.items():
            for key, value in stats.items():
                np.testing.assert_allclose(summary[group][name][key], value, rtol=1e-8)
    print(f"Verified schedule, counters and summaries for {2*n} prompts and {len(rows)} timed runs.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path, nargs="?", default=Path("results"))
    p.add_argument("--weights", type=Path, default=CHECKPOINT)
    args = p.parse_args()
    audit(args.path, args.weights)
