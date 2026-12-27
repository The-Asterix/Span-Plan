"""Train the quote model from scratch using explicit NumPy reverse-mode derivatives."""

import argparse
from pathlib import Path
import random
import time

import numpy as np

from .model import Transformer, heads, initialise, merge, softmax
from .records import PROMPT, encode, records, sample


def norm_grad(dy, y, scale):
    return scale * (dy - y * (dy * y).mean(axis=-1, keepdims=True))


def outer(x, dy):
    return x.reshape(-1, x.shape[-1]).T @ dy.reshape(-1, dy.shape[-1])


def loss_grad(model, batch):
    ids = np.asarray([encode(q.prompt + q.answer) for q in batch])
    x, target = ids[:, :-1], ids[:, 1:]
    tape = []
    logits = model.forward(x, tape=tape)
    prob = softmax(logits[:, PROMPT - 1:])
    rows = prob.reshape(-1, prob.shape[-1])
    gold = target[:, PROMPT - 1:].ravel()
    ix = (np.arange(len(rows)), gold)
    loss = -np.log(rows[ix] + 1e-30).mean()
    errors = (rows.argmax(axis=-1) != gold).sum()
    rows[ix] -= 1
    dl = np.zeros_like(logits)
    dl[:, PROMPT - 1:] = rows.reshape(prob.shape) / len(gold)

    w = model.w
    y, scale = tape.pop()
    grad = {"out": outer(y, dl)}
    dx = norm_grad(dl @ w["out"].T, y, scale)
    for i in reversed(range(model.layers)):
        u, su, q, k, v, p, a, z, sz, h = tape.pop()
        grad[f"{i}.down"] = outer(h, dx)
        dh = (dx @ w[f"{i}.down"].T) * (h > 0)
        grad[f"{i}.up"] = outer(z, dh)
        dx = dx + norm_grad(dh @ w[f"{i}.up"].T, z, sz)

        grad[f"{i}.proj"] = outer(a, dx)
        da = heads(dx @ w[f"{i}.proj"].T)
        dv = p.swapaxes(-2, -1) @ da
        dp = da @ v.swapaxes(-2, -1)
        ds = p * (dp - (dp * p).sum(axis=-1, keepdims=True)) * model.scale
        dq = ds @ k
        dk = ds.swapaxes(-2, -1) @ q
        dqkv = np.concatenate([merge(t) for t in (dq, dk, dv)], axis=-1)
        grad[f"{i}.qkv"] = outer(u, dqkv)
        dx = dx + norm_grad(dqkv @ w[f"{i}.qkv"].T, u, su)

    grad["pos"] = np.zeros_like(w["pos"])
    grad["pos"][:x.shape[1]] = dx.sum(axis=0)
    grad["embed"] = np.zeros_like(w["embed"])
    np.add.at(grad["embed"], x, dx)
    return float(loss), int(errors), grad


def train(steps, batch_size, output, seed):
    model = Transformer(initialise(seed))
    rng = random.Random(seed)
    val = records(48, 71)
    m = {k: np.zeros_like(w) for k, w in model.w.items()}
    v = {k: np.zeros_like(w) for k, w in model.w.items()}
    start = time.perf_counter()
    for t in range(1, steps + 1):
        batch = [sample(rng) for _ in range(batch_size)]
        loss, _, grad = loss_grad(model, batch)
        lr = .003 * min(1., t / 30, .1 + 3 * (1 - t / steps))
        for k, w in model.w.items():
            g = grad[k]
            m[k] = .9 * m[k] + .1 * g
            v[k] = .99 * v[k] + .01 * g * g
            w -= lr * (m[k] / (1 - .9**t)) / (np.sqrt(v[k] / (1 - .99**t)) + 1e-8)
        if t % 100 == 0 or t == steps or t == 1:
            _, errors, _ = loss_grad(model, val)
            print(f"{t:5}  loss={loss:.6f}  val_wrong_chars={errors:4}  "
                  f"elapsed={time.perf_counter() - start:.1f}s", flush=True)
    output.parent.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(output, **model.w)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--steps", type=int, default=1100)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--output", type=Path, default=Path("runs/quotes.npz"))
    args = p.parse_args()
    train(args.steps, args.batch, args.output, args.seed)
