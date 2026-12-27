import unittest
import numpy as np

from spanplan.model import Transformer, initialise
from spanplan.records import EXAMPLE, PROMPT, WIDTH, encode, parse, records
from spanplan.train import loss_grad


class ModelTests(unittest.TestCase):
    def test_prompt_roundtrip(self):
        for q in records(100, 275):
            self.assertEqual(q, parse(q.prompt))
            self.assertEqual(len(q.prompt), PROMPT)
            self.assertEqual(len(q.answer), WIDTH)
        with self.assertRaises(ValueError):
            parse("N|BAD|B|24735|00|0421>")

    def test_causal_attention(self):
        model = Transformer.load()
        ids = np.asarray([encode(EXAMPLE)])
        other = ids.copy()
        other[0, 10:] = 1
        np.testing.assert_allclose(model.forward(ids)[:, :10], model.forward(other)[:, :10],
                                   rtol=1e-5, atol=1e-5)

    def test_cache_matches_full_logits(self):
        model = Transformer.load()
        ids = np.asarray([encode(EXAMPLE + parse(EXAMPLE).answer)])
        full = model.forward(ids)
        cache = model.cache()
        parts = []
        start = 0
        for stop in [5, 6, 19, 47, 48, 49, ids.shape[1]]:
            parts.append(model.forward(ids[:, start:stop], start, cache))
            start = stop
        np.testing.assert_allclose(full, np.concatenate(parts, axis=1), rtol=5e-5, atol=4e-5)

    def test_gradients(self):
        # Float64 makes finite differences useful even for tiny QKV gradients.
        model = Transformer({k: v.astype(np.float64) for k, v in initialise(d=12, layers=1).items()})
        batch = records(2, 40)
        _, _, grad = loss_grad(model, batch)
        eps = 1.e-6
        for name, w in model.w.items():
            index = np.unravel_index(np.argmax(np.abs(grad[name])), w.shape)
            original = w[index]
            w[index] = original + eps
            high = loss_grad(model, batch)[0]
            w[index] = original - eps
            low = loss_grad(model, batch)[0]
            w[index] = original
            self.assertAlmostEqual(grad[name][index], (high-low)/(2*eps), places=6, msg=name)
