"""Profile a verifier, fit on greedy traces, then time paired held-out requests."""

import argparse
import csv
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import platform
import random
from statistics import median
from time import perf_counter_ns

import numpy as np

from .decoding import greedy, verify
from .model import CHECKPOINT, Transformer
from .planning import fit
from .records import PROMPT, WIDTH, encode, records

THREAD_KEYS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")


def profile(model, max_k, sample, repeats=101):
    """Median warm call at varied prefix lengths, randomising order within rounds."""
    ids = encode(sample.prompt + sample.answer)
    rng = random.Random(113)
    samples = [[] for _ in range(max_k + 1)]
    cache = model.cache()
    order = list(range(max_k + 1))
    for r in range(repeats + 3):
        start = rng.randint(PROMPT - 1, len(ids) - max_k - 1)
        model.predict(ids[:start], 0, cache)
        rng.shuffle(order)
        for k in order:
            tokens = ids[start:start + k + 1]
            before = perf_counter_ns()
            model.predict(tokens, start, cache)
            elapsed = (perf_counter_ns() - before) / 1000
            if r >= 3:
                samples[k].append(elapsed)
    return [median(x) for x in samples]


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def analyse(rows, names, seed=3109):
    """Collapse repetitions within each prompt before bootstrapping prompts."""
    result = {}
    for group in sorted({r["group"] for r in rows}):
        times = {name: {} for name in names}
        group_rows = [r for r in rows if r["group"] == group]
        for row in group_rows:
            times[row["policy"]].setdefault(row["case"], []).append(row["us"])
        samples = {name: np.asarray([median(t[i]) for i in sorted(t)]) for name, t in times.items()}
        n = len(samples["greedy"])
        resample = np.random.default_rng(seed).integers(n, size=(3000, n))
        report = {}
        for name, values in samples.items():
            subset = [r for r in group_rows if r["policy"] == name]
            report[name] = {
                "p50_ms": float(np.median(values) / 1000),
                "p95_ms": float(np.percentile(values, 95) / 1000),
                "mean_ms": float(np.mean(values) / 1000),
                "mean_calls": float(np.mean([r["calls"] for r in subset])),
                "mean_waste": float(np.mean([r["waste"] for r in subset])),
                "exact_greedy": sum(r["equal"] for r in subset if r["repeat"] == 0),
                "exact_task": sum(r["correct"] for r in subset if r["repeat"] == 0),
                "n": n,
            }
            for baseline in ("greedy", "fixed", "threshold"):
                ratio = samples[baseline] / values
                lo, hi = np.percentile(np.median(ratio[resample], axis=1), [2.5, 97.5])
                report[name]["vs_" + baseline] = [float(x) for x in (np.median(ratio), lo, hi)]
        result[group] = report
    return result


def bench(args):
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    model = Transformer.load(args.weights)
    calibration = records(args.calibration, 101)
    tests = {"uniform": records(args.n, args.seed), "shift": records(args.n, args.seed + 1, True)}
    seen = {q.prompt for q in calibration}
    if any(q.prompt in seen for group in tests.values() for q in group):
        raise ValueError("overlapping calibration and test prompts, change --seed")
    # Measure setup separately. The same model and modal draft serve all policies.
    clock = perf_counter_ns()
    costs = profile(model, args.max_k, calibration[0])
    profile_ms = (perf_counter_ns() - clock) / 1e6
    clock = perf_counter_ns()
    outputs = [greedy(model, encode(q.prompt), WIDTH).tokens for q in calibration]
    calibration_ms = (perf_counter_ns() - clock) / 1e6
    clock = perf_counter_ns()
    plan = fit(outputs, costs)
    planning_ms = (perf_counter_ns() - clock) / 1e6
    policies = {"greedy": None, "fixed": [plan.fixed] * WIDTH, "max": [args.max_k] * WIDTH,
                "threshold": plan.threshold, "spanplan": plan.spans}
    print(f"Locked plan on {len(outputs)} traces. Best fixed k = {plan.fixed}", flush=True)
    config = dict(python=platform.python_version(), numpy=np.__version__, machine=platform.machine(),
                  os=platform.system(), threads={k: os.getenv(k) for k in THREAD_KEYS},
                  weights_sha256=hashlib.sha256(args.weights.read_bytes()).hexdigest(),
                  parameters=sum(w.size for w in model.w.values()), width=WIDTH, prompt=PROMPT,
                  max_k=args.max_k, seed=args.seed, n=args.n, repeats=args.repeat,
                  calibration=len(outputs), calibration_seed=101, profile_ms=profile_ms,
                  calibration_ms=calibration_ms, planning_ms=planning_ms)
    dump(out / "plan.json", dict(config=config, cost_us=costs, **asdict(plan)))
    rng = random.Random(759)
    jobs = [(group, idx, q) for group, qs in tests.items() for idx, q in enumerate(qs)]
    rng.shuffle(jobs)
    rows, traces = [], []
    for group, idx, q in jobs:
        prompt, gold = encode(q.prompt), encode(q.answer)
        ref = greedy(model, prompt, WIDTH).tokens
        for r in range(args.repeat):
            order = list(policies)
            rng.shuffle(order)
            for name in order:
                spans = policies[name]
                before = perf_counter_ns()
                if spans is None:
                    result = greedy(model, prompt, WIDTH)
                else:
                    result = verify(model, prompt, plan.draft, spans)
                elapsed = (perf_counter_ns() - before) / 1000
                if result.tokens != ref:
                    raise RuntimeError(f"divergence at {group}/{idx} for {name}")
                rows.append(dict(group=group, case=idx, repeat=r, policy=name, us=elapsed,
                                 calls=result.calls, waste=result.wasted, equal=int(result.tokens == ref),
                                 correct=int(result.tokens == gold)))
        traces.append(dict(group=group, case=idx, prompt=q.prompt, tokens=ref))
    with (out / "timings.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (out / "traces.jsonl").open("w") as f:
        for seq in outputs:
            print(json.dumps(dict(group="calibration", tokens=seq)), file=f)
        for record in traces:
            print(json.dumps(record), file=f)
    report = analyse(rows, policies)
    dump(out / "summary.json", report)
    for group, data in report.items():
        print(f"\n{group:10}  p50 ms   p95 ms   calls   waste   vs greedy   matches")
        for name, row in data.items():
            print(f"{name:10}  {row['p50_ms']:6.2f}   {row['p95_ms']:6.2f}   "
                  f"{row['mean_calls']:5.1f}   {row['mean_waste']:5.1f}     "
                  f"{row['vs_greedy'][0]:5.2f}x     {row['exact_greedy']}/{row['n']}")
        delta = data["greedy"]["mean_ms"] - data["spanplan"]["mean_ms"]
        if delta > 0:
            print(f"Setup amortised after about {int(np.ceil((profile_ms+calibration_ms+planning_ms)/delta))} requests")
    print(f"Raw data written to {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("runs/latest"))
    p.add_argument("--weights", type=Path, default=CHECKPOINT)
    p.add_argument("--n", type=int, default=24, help="test prompts per group")
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--repeat", type=int, default=3)
    p.add_argument("--max-k", type=int, default=24)
    p.add_argument("--calibration", type=int, default=96)
    args = p.parse_args()
    if not 0 < args.max_k < WIDTH or min(args.n, args.repeat, args.calibration) < 1:
        p.error("positive counts and 0 < max-k < output length required")
    bench(args)


if __name__ == "__main__":
    main()
