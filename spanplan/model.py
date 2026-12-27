"""Small pre-norm causal Transformer, shared by training and incremental decoding."""

from pathlib import Path

import numpy as np

from .records import PROMPT, VOCAB, WIDTH

CHECKPOINT = Path(__file__).resolve().parent.parent / "weights" / "quotes.npz"
HEADS = 2
CONTEXT = PROMPT + WIDTH


def initialise(seed=17, d=48, layers=2):
    rng = np.random.default_rng(seed)

    def normal(n, m, scale=None):
        return rng.normal(0, scale or n**-0.5, (n, m)).astype(np.float32)

    w = {"embed": normal(VOCAB, d, .1), "pos": normal(CONTEXT, d, .1),
         "out": normal(d, VOCAB)}
    for i in range(layers):
        w[f"{i}.qkv"] = normal(d, d * 3)
        w[f"{i}.proj"] = normal(d, d, .3 * d**-0.5)
        w[f"{i}.up"] = normal(d, 2 * d)
        w[f"{i}.down"] = normal(2 * d, d, .3 * (2 * d)**-0.5)
    return w


def norm(x):
    scale = (np.mean(x * x, axis=-1, keepdims=True) + 1e-5) ** -.5
    return x * scale, scale


def softmax(x):
    ex = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return ex / ex.sum(axis=-1, keepdims=True)


def heads(x):
    b, length, d = x.shape
    return x.reshape(b, length, HEADS, d // HEADS).transpose(0, 2, 1, 3)


def merge(x):
    b, h, length, dim = x.shape
    return x.transpose(0, 2, 1, 3).reshape(b, length, h * dim)


class Transformer:
    def __init__(self, weights):
        self.w = weights
        self.layers = sum(k.endswith(".qkv") for k in weights)
        self.d = weights["out"].shape[0]
        self.scale = (self.d // HEADS) ** -.5
        self.mask = np.triu(np.full((CONTEXT, CONTEXT), -np.inf, np.float32), k=1)

    @classmethod
    def load(cls, path=CHECKPOINT):
        with np.load(path, allow_pickle=False) as data:
            return cls(dict(data))

    def cache(self):
        # Axis 1 separates key and value. A request owns all of its KV storage.
        return np.empty((self.layers, 2, 1, HEADS, CONTEXT, self.d // HEADS), np.float32)

    def forward(self, ids, start=0, cache=None, tape=None):
        """ids is [batch, time]. With a cache, write the block at absolute start."""
        w = self.w
        end = start + ids.shape[1]
        if start < 0 or end > CONTEXT or (start and cache is None):
            raise ValueError("invalid context range")
        if cache is not None and (tape is not None or len(ids) != 1):
            raise ValueError("KV cache requires unbatched inference")
        x = w["embed"][ids] + w["pos"][start:end]
        for i in range(self.layers):
            u, su = norm(x)
            qkv = u @ w[f"{i}.qkv"]
            q, k, v = (heads(z) for z in np.split(qkv, 3, axis=-1))
            if cache is not None:
                cache[i, 0, :, :, start:end] = k
                cache[i, 1, :, :, start:end] = v
                k, v = cache[i, :, :, :, :end]
            scores = (q @ k.swapaxes(-2, -1)) * self.scale
            if end - start > 1:
                scores += self.mask[start:end, :end]
            p = softmax(scores)
            a = merge(p @ v)
            x = x + a @ w[f"{i}.proj"]
            z, sz = norm(x)
            h = np.maximum(z @ w[f"{i}.up"], 0)
            x = x + h @ w[f"{i}.down"]
            if tape is not None:
                tape.append((u, su, q, k, v, p, a, z, sz, h))
        y, sy = norm(x)
        if tape is not None:
            tape.append((y, sy))
        return y @ w["out"]

    def predict(self, tokens, start, cache):
        ids = np.asarray(tokens, dtype=np.int32)[None, :]
        return self.forward(ids, start, cache)[0].argmax(axis=-1).tolist()
