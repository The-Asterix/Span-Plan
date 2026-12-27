"""Fit on integer token IDs from any fixed-width decoder. All times are estimates."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

from .planning import fit, match_lengths, replay_cost, solve


def read(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            seq = rec["tokens"]
            if not isinstance(seq, list) or not seq or any(type(t) is not int for t in seq):
                raise ValueError("each line needs a non-empty list of integer tokens")
            groups[rec["group"]].append(seq)
    if "calibration" not in groups or len(groups) < 2:
        raise ValueError("need calibration and at least one evaluation group")
    return groups


def estimate(groups, costs):
    plan = fit(groups["calibration"], costs)
    n = len(plan.draft)
    policies = {"greedy": [0] * n, "fixed": [plan.fixed] * n, "max": [len(costs) - 1] * n,
                "threshold": plan.threshold, "spanplan": plan.spans}
    report = {}
    for key, seqs in groups.items():
        if key == "calibration":
            continue
        runs = match_lengths(seqs, plan.draft)
        result = {}
        for name, policy in policies.items():
            result[name] = mean(replay_cost(row, policy, costs) for row in runs)
        # A separate, clairvoyant DP for each test sequence. Never used for inference.
        result["oracle"] = mean(solve([row], costs)[1][0] for row in runs)
        report[key] = result
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("traces", type=Path, help="JSONL containing group and tokens fields")
    p.add_argument("profile", type=Path, help="JSON containing a cost_us array indexed by k")
    args = p.parse_args()
    costs = json.loads(args.profile.read_text())["cost_us"]
    print("Estimated mean decode time (us), excluding prefill. Oracle sees future tokens.")
    print(json.dumps(estimate(read(args.traces), costs), indent=2))


if __name__ == "__main__":
    main()
