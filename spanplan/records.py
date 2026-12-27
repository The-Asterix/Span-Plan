"""Synthetic quote messages. One printable ASCII character is one token."""

from dataclasses import dataclass
import random

SYMBOLS = ("KAV", "RGT", "ZXM", "PEN", "TUL", "IND", "WAV", "ORB")
VOCAB = 96


def encode(s):
    if any(not 32 <= ord(c) < 128 for c in s):
        raise ValueError("expected ASCII tokens")
    return [ord(c) - 32 for c in s]


def decode(ids):
    return "".join(chr(int(i) + 32) for i in ids)


@dataclass(frozen=True)
class Quote:
    venue: str
    symbol: str
    side: str
    paise: int
    size: int
    ref: int

    @property
    def prompt(self):
        return (f"{self.venue}|{self.symbol}|{self.side}|{self.paise:05d}|"
                f"{self.size:02d}|{self.ref:04d}>")

    @property
    def answer(self):
        price = f"{self.paise // 100}.{self.paise % 100:02d}"
        side = {"B": "BID", "A": "ASK"}[self.side]
        venue = {"N": "NSE", "B": "BSE"}[self.venue]
        return (f'{{"ref":"{self.ref:04d}","symbol":"{self.symbol}","side":"{side}",'
                f'"price":{price},"size":{self.size},"venue":"{venue}"}}')


def parse(prompt):
    venue, symbol, side, price, size, ref = prompt.removesuffix(">").split("|")
    q = Quote(venue, symbol, side, int(price), int(size), int(ref))
    if (q.prompt != prompt or venue not in ("N", "B") or symbol not in SYMBOLS
            or side not in ("A", "B") or not 10000 <= q.paise <= 99999
            or not 10 <= q.size <= 99 or not 0 <= q.ref <= 9999):
        raise ValueError("invalid quote, see README for the input format")
    return q


def sample(rng, shift=False):
    """The shift uses the same vocabulary but concentrates mass on one quote."""
    if shift and rng.random() < 0.85:
        return Quote("B", "ORB", "A", 99999, 99, rng.randrange(10000))
    return Quote(rng.choice("NB"), rng.choice(SYMBOLS), rng.choice("BA"),
                 rng.randint(10000, 99999), rng.randint(10, 99), rng.randrange(10000))


def records(n, seed, shift=False):
    rng = random.Random(seed)
    return [sample(rng, shift) for _ in range(n)]


EXAMPLE = "N|RGT|B|24735|80|0421>"
PROMPT = len(EXAMPLE)
WIDTH = len(parse(EXAMPLE).answer)
