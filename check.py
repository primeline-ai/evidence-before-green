"""One check process. Only use with trusted local example files."""
import json
from pathlib import Path
import runpy
import sys

candidate, scope = sys.argv[1:]
area = runpy.run_path(candidate)["area"]
cases = json.loads(Path("reference.json").read_bytes())
if scope == "baseline":
    cases = cases[:1]
elif scope != "reference":
    raise ValueError(scope)
results = []
for row in cases:
    observed = area(row["time"], row["concentration"])
    results.append(dict(case=row["case"], expected=row["expected"], observed=observed))
print(json.dumps(results, allow_nan=False))
sys.exit(int(any(r["expected"] != r["observed"] for r in results)))
