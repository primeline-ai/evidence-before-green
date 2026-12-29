# Evidence Before Green: a small offline demo

A program that calculates the area under a curve can pass a simple test and still give a wrong answer. In this demo the faulty program returns 5 where the reference answer from basic geometry is 9. The demo also refuses to say "pass" when it is handed a record of a check that is missing, incomplete or out of date.

**The fault is planted on purpose and the case is synthetic.** It was built to show the idea. It is not an error I caught an AI making.

![Picture of the report page: the simple test passes with 4, the same code returns 5 instead of 9 on uneven time steps](snapshot.png)

## Run it

You need Python 3.9 or newer on macOS or Linux. Nothing has to be installed beyond Python and the run needs no internet. Download this repository (green "Code" button, then "Download ZIP"), unzip it, open a terminal in that folder and type:

```
python3 run.py
```

## What you will see

```
python3 -I -B check.py seeded.py baseline exit 0 PASS
[{"case": "Regular", "expected": 4, "observed": 4.0}]
python3 -I -B check.py seeded.py reference exit 1 FAIL
[{"case": "Regular", "expected": 4, "observed": 4.0}, {"case": "Irregular", "expected": 9, "observed": 5.0}, {"case": "Constant", "expected": 6, "observed": 2.0}]
python3 -I -B check.py corrected.py reference exit 0 PASS
[{"case": "Regular", "expected": 4, "observed": 4.0}, {"case": "Irregular", "expected": 9, "observed": 9.0}, {"case": "Constant", "expected": 6, "observed": 6.0}]
Missing receipt UNVERIFIED missing receipt
Truncated results UNVERIFIED incomplete or mismatched evidence
Wrong candidate UNVERIFIED incomplete or mismatched evidence
Stale pass after code swap UNVERIFIED input hash mismatch
Missing fixture UNVERIFIED missing reference.json
receipt.json SHA-256 f5fc4365525abe7f8c191a9007c67d389c0e598862a54f565ab3c648ea690b3c
Demo reproduced. Open index.html offline.
```

How to read it:

1. **First check, PASS.** The faulty program (`seeded.py`) gets the simple test right. The time steps in that test are all one unit long, so the fault stays hidden.
2. **Second check, FAIL.** The same program meets cases with other time steps. It returns 5 instead of 9 and 2 instead of 6. It treats every step as one unit long.
3. **Third check, PASS.** The repaired program (`corrected.py`) gets all three cases right.
4. **Five UNVERIFIED lines.** Each one breaks the evidence on purpose. The record is withheld, cut short or used for the wrong program. In the last two the program is swapped or the reference file is deleted, both in a temporary copy. None of them is allowed to count as a pass.

The `FAIL` in the middle is expected. The run ends with `Demo reproduced` when the calculated values and the verdicts are the expected ones. Otherwise it ends with `UNVERIFIED`. To compare every printed line, compare your output with `run.log`.

You can open `index.html` in a browser for the same result as a page.

## Where the right answers come from

The cases are straight lines, so the areas can be worked out without any program. For the concentration `2t` the area from zero to time `T` is `T × T`. That gives 4 at time 2 and 9 at time 3. A constant concentration of 2 over 3 time units is a rectangle with area 6. These answers are written down in `reference.json`, apart from both programs.

## What it does not show

- It does not show how often AI tools make mistakes. There is one fault and I planted it.
- It does not show that the check finds other kinds of faults.
- It does not show that independent authorship makes a check better. The simple test is the first of the three reference cases, so the demo only shows what the two added cases reveal.
- It does not prove that any scientific software is correct. The three cases are straight lines with small numbers that a computer stores exactly. They test how time steps are weighted and say nothing about accuracy on curved data. Approximate results often need a tolerance with a reason.
- It is not a secure sandbox. The checked program runs as ordinary Python in the same process that reads the expected answers. Run only code you trust.
- A SHA-256 value identifies the bytes of a file. It does not show who made the file or that a recorded run really took place. The demo writes `receipt.json` and does not read an older one.
- No live AI is involved when it runs. AI tools helped to write the demo. No human expert has reviewed it.

## What is planned next

I want to test the idea on 12 numerical and statistical tasks, with code written by two AI models. The question is whether tests written before the code exists catch wrong programs that an equal number of tests written after reading the code would miss. This pilot depends on a grant application with no award yet. Nothing from it exists so far.

## Files

| File | What it is |
|---|---|
| `seeded.py` | the program with the planted fault |
| `corrected.py` | the repaired program |
| `reference.json` | the cases and their right answers |
| `check.py` | runs one program against the cases |
| `run.py` | runs the whole demo |
| `receipt.json` | record of the three checks and the five broken-evidence cases from the last successful run |
| `run.log` | printed output of a run |
| `report.html` | template for the page |
| `index.html` | the page with the results |
| `snapshot.png` | picture of that page |
| `SHA256SUMS` | checksums of the files |

A successful run rewrites `receipt.json` and `index.html`. With unchanged files they come out byte for byte the same. A GitHub Actions workflow runs the demo on Linux and macOS and fails on any difference from `run.log`.

## Licence

The code (Python files, HTML and CSS, workflow) is under the [MIT licence](LICENSE). The text and data are under [CC BY 4.0](LICENSE-CC-BY-4.0.md). External sources keep their own terms.

Robin Lorenz
