"""Batch-one greedy decoding and a verifier that can roll back failed guesses."""

from dataclasses import dataclass


@dataclass
class Result:
    tokens: list
    calls: int
    rows: int

    @property
    def wasted(self):
        # Each output consumes one useful logit row, including a correction.
        return self.rows - len(self.tokens)


def greedy(model, prompt, width):
    """Independent, cached one-token baseline. Both paths exclude prefill from calls."""
    if not prompt or width < 1:
        raise ValueError("expected a prompt and a positive width")
    cache = model.cache()
    if len(prompt) > 1:
        model.predict(prompt[:-1], 0, cache)
    last, pos = prompt[-1], len(prompt) - 1
    tokens = []
    for i in range(width):
        last = model.predict([last], pos + i, cache)[0]
        tokens.append(last)
    return Result(tokens, width, width)


def verify(model, prompt, draft, spans, trace=None):
    """spans[i] is the number of guesses at output index i, capped at the last slot."""
    width = len(draft)
    if not prompt or not width or len(spans) != width or min(spans) < 0:
        raise ValueError("invalid prompt or schedule")
    cache = model.cache()
    if len(prompt) > 1:
        model.predict(prompt[:-1], 0, cache)
    last, pos = prompt[-1], len(prompt) - 1
    tokens = []
    calls = rows = 0
    while len(tokens) < width:
        i = len(tokens)
        k = min(spans[i], width - i - 1)
        guesses = draft[i:i+k]
        predictions = model.predict([last] + guesses, pos + i, cache)
        calls += 1
        rows += k + 1
        j = 0
        while j < k and predictions[j] == guesses[j]:
            j += 1
        # Input rows 0..j are valid. Row j predicts a correction or a bonus.
        # The next block starts at pos+i+j+1, overwriting any rejected tail.
        tokens.extend(guesses[:j])
        last = predictions[j]
        tokens.append(last)
        if trace is not None:
            trace.append(dict(start=i, draft=guesses, accepted=j, target=last))
    return Result(tokens, calls, rows)
