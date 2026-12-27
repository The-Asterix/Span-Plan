"""Refresh the offline trace viewer using the published run."""

import json
from pathlib import Path

from .demo import PLAN, example
from .records import EXAMPLE

if __name__ == "__main__":
    root = PLAN.parent.parent
    data = {
        "examples": [example(p) for p in [EXAMPLE, "B|ORB|A|99999|99|8994>", "N|KAV|A|57410|32|2385>"]],
        "summary": json.loads((root / "results" / "summary.json").read_text()),
        "fixed": json.loads(PLAN.read_text())["fixed"],
    }
    (root / "docs" / "data.js").write_text("const run = " + json.dumps(data, indent=2) + ";\n")
