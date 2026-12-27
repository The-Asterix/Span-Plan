import random
import unittest

from spanplan.decoding import greedy, verify
from spanplan.model import Transformer
from spanplan.records import EXAMPLE, WIDTH, decode, encode, parse, records


class PrefixSumModel:
    """A prediction depends on every previous token, including stale cache entries."""

    def cache(self):
        return [0] * 128

    def predict(self, tokens, start, cache):
        out = []
        for i, token in enumerate(tokens, start=start):
            cache[i] = token
            out.append((sum(cache[:i+1]) + 1) % 13)
        return out


class DecoderTests(unittest.TestCase):
    def test_one_slot_left(self):
        model = PrefixSumModel()
        self.assertEqual(verify(model, [8], [1], [1000]), greedy(model, [8], 1))

    def test_first_mismatch_discards_tail(self):
        model = PrefixSumModel()
        gold = greedy(model, [2, 6], 15)
        for bad in range(14):
            draft = gold.tokens.copy()
            draft[bad] += 1
            trace = []
            result = verify(model, [2, 6], draft, [14]*15, trace)
            self.assertEqual(trace[0]["accepted"], bad)
            self.assertEqual(result.tokens, gold.tokens)
            self.assertEqual(result.wasted, 14 - bad)

    def test_random_schedules(self):
        model = PrefixSumModel()
        rng = random.Random(43)
        for _ in range(300):
            n = rng.randint(1, 72)
            prompt = [3, rng.randrange(13)]
            gold = greedy(model, prompt, n)
            draft = [tok if rng.random() < .7 else rng.randrange(13) for tok in gold.tokens]
            got = verify(model, prompt, draft, [rng.randrange(26) for _ in draft])
            self.assertEqual(got.tokens, gold.tokens)
            self.assertLessEqual(got.calls, n)
            self.assertGreaterEqual(got.wasted, 0)

    def test_full_match_bonus(self):
        model = Transformer.load()
        prompt = encode(EXAMPLE)
        gold = greedy(model, prompt, WIDTH)
        self.assertEqual(decode(gold.tokens), parse(EXAMPLE).answer)
        result = verify(model, prompt, gold.tokens, [WIDTH] * WIDTH)
        self.assertEqual(result.calls, 1)
        self.assertEqual(result.tokens, gold.tokens)

    def test_real_rollback(self):
        model = Transformer.load()
        for q in records(4, 14):
            prompt = encode(q.prompt)
            gold = greedy(model, prompt, WIDTH)
            draft = gold.tokens.copy()
            for i in range(1, WIDTH, 3):
                draft[i] = (draft[i] + 1) % 96
            self.assertEqual(verify(model, prompt, draft, [16]*WIDTH).tokens, gold.tokens)

    def test_invalid_schedule(self):
        for spans in ([], [1], [-1, 2]):
            with self.assertRaises(ValueError):
                verify(PrefixSumModel(), [1], [2, 3], spans)
