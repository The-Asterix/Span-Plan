"""Run a compact quote through both decoders and expose each verification step."""

import argparse
import json
from pathlib import Path

from .decoding import greedy, verify
from .model import CHECKPOINT, Transformer
from .records import EXAMPLE, WIDTH, decode, encode, parse

PLAN = Path(__file__).resolve().parent.parent / "results" / "plan.json"


def example(prompt=EXAMPLE, plan_path=PLAN, weights=CHECKPOINT):
    q = parse(prompt)
    plan = json.loads(plan_path.read_text())
    model = Transformer.load(weights)
    prompt_ids = encode(prompt)
    reference = greedy(model, prompt_ids, WIDTH)
    result = {"prompt": prompt, "output": decode(reference.tokens),
              "task_correct": decode(reference.tokens) == q.answer, "greedy_calls": reference.calls}
    for name, spans in [("spanplan", plan["spans"]), ("fixed", [plan["fixed"]] * WIDTH),
                        ("threshold", plan["threshold"])]:
        trace = []
        got = verify(model, prompt_ids, plan["draft"], spans, trace)
        if got.tokens != reference.tokens:
            raise RuntimeError("verification failed")
        for step in trace:
            step["draft"] = decode(step["draft"])
            step["target"] = decode([step["target"]])
        result[name] = dict(calls=got.calls, wasted=got.wasted, trace=trace)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prompt", default=EXAMPLE)
    p.add_argument("--plan", type=Path, default=PLAN)
    p.add_argument("--weights", type=Path, default=CHECKPOINT)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    data = example(args.prompt, args.plan, args.weights)
    if args.json:
        print(json.dumps(data, indent=2))
        return
    print("Input  ", data["prompt"])
    print("Output ", data["output"])
    print("\n start   k  kept  committed text            discarded guesses")
    for s in data["spanplan"]["trace"]:
        j, guess = s["accepted"], s["draft"]
        emit = guess[:j] + s["target"]
        print(f" {s['start']:5} {len(guess):3} {j:5}  {emit!r:26} {guess[j:]!r}")
    print(f"\nGreedy {data['greedy_calls']} calls | Fixed {data['fixed']['calls']} calls | "
          f"SpanPlan {data['spanplan']['calls']} calls")
    print(f"Exact greedy match: True | Correct quote: {data['task_correct']}")


if __name__ == "__main__":
    main()
