"""Offline reproduction. Exit zero means the demonstration behaved as specified."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import os
from html import escape

os.chdir(Path(__file__).resolve().parent)
FIXTURE = "fdd18d4e11e2b6d9889d20fe87f115ca323fc550304b17204b2959f0de5873f9"
FILES = ["seeded.py", "corrected.py", "reference.json", "check.py", "run.py", "report.html"]
SCENARIOS = [("seeded.py", "baseline"), ("seeded.py", "reference"), ("corrected.py", "reference")]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(root):
    return {f: sha((root/f).read_bytes()) for f in FILES}


def execute(root, name, scope):
    before = manifest(root)
    if before["reference.json"] != FIXTURE:
        raise ValueError("unexpected fixture")
    cmd = ["python3", "-I", "-B", "check.py", name, scope]
    p = subprocess.run(cmd, cwd=root, capture_output=True, timeout=10)
    if manifest(root) != before or p.returncode not in (0, 1) or p.stderr:
        raise ValueError("unstable inputs or process error")
    rows = json.loads(p.stdout)
    cases = json.loads((root/"reference.json").read_bytes())
    if scope == "baseline":
        cases = cases[:1]
    if len(rows) != len(cases):
        raise ValueError("incomplete output")
    for r, case in zip(rows, cases):
        if (r["case"], r["expected"]) != (case["case"], case["expected"]) or type(r["observed"]) not in (float, int):
            raise ValueError("unexpected result")
    failed = any(r["observed"] != r["expected"] for r in rows)
    if p.returncode != int(failed):
        raise ValueError("inconsistent exit")
    return dict(candidate=name, scope=scope, sha256=before, argv=cmd, exit=p.returncode,
                stdout=p.stdout.decode(), stderr=p.stderr.decode(), results=rows,
                verdict="FAIL" if failed else "PASS")


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"


def verify(root, scenario, receipt):
    # Replay against the requested inputs. Never rely on a stored verdict alone.
    try:
        if not receipt:
            return "UNVERIFIED", "missing receipt"
        current = manifest(root)
        if receipt.get("sha256") != current:
            return "UNVERIFIED", "input hash mismatch"
        fresh = execute(root, *scenario)
        if encode(fresh) != encode(receipt):
            return "UNVERIFIED", "incomplete or mismatched evidence"
        return fresh["verdict"], "exact replay"
    except FileNotFoundError as e:
        return "UNVERIFIED", "missing " + Path(e.filename).name
    except Exception as e:
        return "UNVERIFIED", type(e).__name__


def demo():
    root = Path(".")
    initial = manifest(root)
    records = []
    for scenario in SCENARIOS:
        rec = execute(root, *scenario)
        status, note = verify(root, scenario, rec)
        if status != rec["verdict"]:
            raise ValueError(note)
        records.append(rec)
        print(*rec["argv"], "exit", rec["exit"], status)
        print(rec["stdout"].strip())
    checks = {}
    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)
        for f in FILES:
            (sandbox/f).write_bytes(Path(f).read_bytes())
        good = records[2]
        checks["Missing receipt"] = verify(sandbox, SCENARIOS[2], None)
        partial = dict(good, results=good["results"][:1])
        checks["Truncated results"] = verify(sandbox, SCENARIOS[2], partial)
        checks["Wrong candidate"] = verify(sandbox, SCENARIOS[1], good)
        (sandbox/"corrected.py").write_bytes(Path("seeded.py").read_bytes())
        checks["Stale pass after code swap"] = verify(sandbox, SCENARIOS[2], good)
        (sandbox/"corrected.py").write_bytes(Path("corrected.py").read_bytes())
        (sandbox/"reference.json").unlink()
        checks["Missing fixture"] = verify(sandbox, SCENARIOS[2], good)
    for label, (status, note) in checks.items():
        print(label, status, note)
    actual = [[r["observed"] for r in rec["results"]] for rec in records]
    if (actual != [[4], [4, 5, 2], [4, 9, 6]] or
            [r["verdict"] for r in records] != ["PASS", "FAIL", "PASS"] or
            any(v[0] != "UNVERIFIED" for v in checks.values()) or manifest(root) != initial):
        raise ValueError("demonstration expectations changed")
    data = encode(dict(release="1.1", records=records, controls=checks,
                       replay="matched all three executed checks", hash="SHA-256"))
    Path("receipt.json").write_bytes(data)
    print("receipt.json SHA-256", sha(data))
    cases = json.loads(Path("reference.json").read_bytes())
    table = ""
    for case, seed, fix in zip(cases, *actual[1:]):
        ref = case["expected"]
        state = "PASS" if seed == ref else "FAIL"
        table += (f'<tr><th scope="row">{case["case"]}</th><td>{case["time"]}</td>'
                  f'<td>{case["concentration"]}</td><td>{ref}</td>'
                  f'<td class="{state}">{seed:g} {state}</td><td class="PASS">{fix:g} PASS</td></tr>')
    report = Path("report.html").read_text(encoding="utf8")
    for key, val in {"ROWS":table, "BASE":str(int(actual[0][0])), "BAD":str(int(actual[1][1])),
                     "REF":str(cases[1]["expected"]), "HASH":sha(data), "RAW":escape(data.decode()),
                     "CONTROLS":"".join(f'<li>{k} · <b>{s}</b> ({v})</li>' for k,(s,v) in checks.items())}.items():
        report = report.replace("@"+key+"@", val)
    Path("index.html").write_bytes(report.encode())
    print("Demo reproduced. Open index.html offline.")


if __name__ == "__main__":
    try:
        demo()
    except Exception as e:
        print("UNVERIFIED", type(e).__name__)
        sys.exit(2)
