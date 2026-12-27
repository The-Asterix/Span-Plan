"""Choose a verification width at each position from example target continuations."""

from collections import Counter
from dataclasses import dataclass
from math import isfinite


@dataclass
class Plan:
    draft: list
    spans: list
    value: list
    fixed: int
    fixed_costs: list
    threshold: list


def match_lengths(sequences, draft):
    """runs[s][i] counts consecutive matches to the draft starting at i."""
    n = len(draft)
    runs = []
    for seq in sequences:
        if len(seq) != n:
            raise ValueError("all traces must have the same output length")
        row = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            if seq[i] == draft[i]:
                row[i] = row[i+1] + 1
        runs.append(row)
    return runs


def solve(runs, costs):
    """Bellman sweep. A cost at index k pays for k guesses plus one target row."""
    n = len(runs[0]) - 1
    value = [0.] * (n + 1)
    spans = [0] * n
    for i in range(n - 1, -1, -1):
        # Mismatches with run length < k have already landed on their next
        # state. All longer runs reach i+k+1. Share their sum across choices.
        cap = min(len(costs) - 1, n - i - 1)
        counts = [0] * (cap + 1)
        for row in runs:
            counts[min(row[i], cap)] += 1
        best = float("inf")
        landed, left = 0., len(runs)
        for k, count in enumerate(counts):
            future = (landed + left * value[i+k+1]) / len(runs)
            if costs[k] + future < best:
                best = costs[k] + future
                spans[i] = k
            landed += count * value[i+k+1]
            left -= count
        value[i] = best
    return spans, value


def replay_cost(run, spans, costs):
    """Counterfactual time under the measured cost curve, in microseconds."""
    i, total = 0, 0.
    n = len(run) - 1
    while i < n:
        k = min(spans[i], n - i - 1)
        total += costs[k]
        i += 1 + min(k, run[i])
    return total


def fit(sequences, costs, threshold=.8):
    if not sequences or not sequences[0] or not costs:
        raise ValueError("need calibration sequences and block costs")
    if any(c <= 0 or not isfinite(c) for c in costs):
        raise ValueError("block costs must be finite and positive")
    # Most frequent token per column. Ties use the first observation.
    modes = [Counter(col).most_common(1)[0] for col in zip(*sequences)]
    draft = [token for token, _ in modes]
    runs = match_lengths(sequences, draft)
    spans, value = solve(runs, costs)
    n = len(draft)
    fixed_costs = []
    for k in range(len(costs)):
        fixed = [k] * n
        fixed_costs.append(sum(replay_cost(r, fixed, costs) for r in runs) / len(runs))
    best = min(range(len(costs)), key=fixed_costs.__getitem__)
    # Strong, cost-blind baseline. Stop at the first low-agreement column.
    confident = [0] * n
    for i in range(n - 2, -1, -1):
        if modes[i][1] >= threshold * len(sequences):
            confident[i] = min(len(costs) - 1, 1 + confident[i+1])
    return Plan(draft, spans, value, best, fixed_costs, confident)
