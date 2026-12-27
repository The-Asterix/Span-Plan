import random
import unittest

from spanplan.planning import fit, match_lengths, replay_cost, solve
from spanplan.replay import estimate


class PlanningTests(unittest.TestCase):
    def test_backward_scan(self):
        self.assertEqual(match_lengths([[1, 2, 9, 4]], [1, 2, 3, 4]), [[2, 1, 0, 1, 0]])

    def test_naive_recurrence(self):
        rng = random.Random(31)
        for n in range(1, 14):
            seqs = [[rng.randrange(3) for _ in range(n)] for _ in range(7)]
            costs = [rng.random() + .5 for _ in range(6)]
            plan = fit(seqs, costs)
            runs = match_lengths(seqs, plan.draft)
            expected = [0.] * (n + 1)
            for i in reversed(range(n)):
                expected[i] = min(
                    costs[k] + sum(expected[i+1+min(k, r[i])] for r in runs) / len(runs)
                    for k in range(min(n-i, len(costs)))
                )
            for got, want in zip(plan.value, expected):
                self.assertAlmostEqual(got, want)

    def test_oracle_against_exhaustive_search(self):
        run = match_lengths([[4, 8, 7, 0, 1, 2]], [4, 8, 9, 0, 1, 2])[0]
        costs = [1., 1.2, 1.5, 1.6]

        def search(i):
            if i == 6:
                return 0.
            return min(costs[k] + search(i+1+min(k, run[i])) for k in range(min(6-i, 4)))

        spans, values = solve([run], costs)
        self.assertAlmostEqual(search(0), values[0])
        self.assertAlmostEqual(replay_cost(run, spans, costs), values[0])

    def test_expensive_guesses_revert_to_greedy(self):
        plan = fit([[1] * 9], [1, 3, 5, 7])
        self.assertEqual(plan.spans, [0] * 9)
        self.assertEqual(plan.fixed, 0)

    def test_cheap_guesses_cross_repetition(self):
        plan = fit([[7] * 8] * 3, [10, 11, 12, 13])
        self.assertEqual(plan.spans[0], 3)
        self.assertEqual(plan.value[0], 26)

    def test_shape_and_cost_errors(self):
        for data, costs in [([], [1]), ([[1], [2, 1]], [1]), ([[1]], [0]),
                            ([[1]], [float("nan")]), ([[]], [1]), ([[1]], [])]:
            with self.assertRaises(ValueError):
                fit(data, costs)

    def test_replay_uses_only_calibration(self):
        groups = {"calibration": [[5] * 12], "new": [[9] * 12]}
        result = estimate(groups, [1., 1.1, 1.2])["new"]
        self.assertGreater(result["spanplan"], result["greedy"])
        self.assertEqual(result["oracle"], result["greedy"])
