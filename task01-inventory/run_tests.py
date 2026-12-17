#!/usr/bin/env python3
"""Run every validation case and fill in validation-results.csv.

Expected results are written below BEFORE the script runs. Observed results
are read from the files the script actually produced. pass_fail is computed by
comparing the two, never typed in by hand.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS_OK = {"LAB-01": 9, "LAB-02": 7, "LAB-03": 8}

TESTS = [
    dict(id="T01", case="Normal input", input="input/practice-data.csv",
         expected="exit 0; 24 accepted, 0 rejected; alerts per asset LAB-01=9, LAB-02=7, LAB-03=8 "
                  "(hand-counted from the file)",
         exit=0, accepted=24, rejected=0, counts=COUNTS_OK, reject_id=None, text=None),
    dict(id="T02", case="Missing or empty input", input="tests/inputs/synthetic_T02_blank_asset.csv",
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0005, reason mentions blank asset); the blank "
                  "is not filled in; LAB-01=9, LAB-02=6, LAB-03=8",
         exit=0, accepted=23, rejected=1, counts={"LAB-01": 9, "LAB-02": 6, "LAB-03": 8},
         reject_id="ALERT-0005", text="blank asset"),
    dict(id="T03", case="Constraint violation", input="tests/inputs/synthetic_T03_bad_severity.csv",
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0011, severity 'critical' not in allowed list); "
                  "LAB-01=8, LAB-02=7, LAB-03=8",
         exit=0, accepted=23, rejected=1, counts={"LAB-01": 8, "LAB-02": 7, "LAB-03": 8},
         reject_id="ALERT-0011", text="severity 'critical' not in allowed list"),
    dict(id="T04", case="Empty input file (header only, no rows)", input="tests/inputs/synthetic_T04_header_only.csv",
         expected="exit 3; no inventory.csv written; message says there are no data rows",
         exit=3, accepted=None, rejected=None, counts=None, reject_id=None, text="no data rows"),
    dict(id="T05", case="Alert for an asset that is not in the lab register",
         input="tests/inputs/synthetic_T05_unregistered_asset.csv",
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0024, asset 'LAB-09' not in lab register); "
                  "LAB-01=9, LAB-02=6, LAB-03=8",
         exit=0, accepted=23, rejected=1, counts={"LAB-01": 9, "LAB-02": 6, "LAB-03": 8},
         reject_id="ALERT-0024", text="asset 'LAB-09' not in lab register"),
]


def run(t):
    out = HERE / "tests" / "runs" / t["id"]
    cmd = [sys.executable, "build_inventory.py", "--input", t["input"], "--outdir", f"tests/runs/{t['id']}"]
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    log = [f"$ {' '.join(cmd)}", p.stdout.rstrip(), p.stderr.rstrip(), f"exit code: {p.returncode}"]
    for name in ("rejects.csv", "inventory.csv"):
        f = out / name
        log.append(f"\n--- {name} ---" + ("\n" + f.read_text() if f.exists() else "\n(not written)"))
    (HERE / "tests" / "evidence" / f"{t['id']}.log").write_text("\n".join(x for x in log if x != "") + "\n")

    summary_file = out / "run-summary.json"
    summary = json.loads(summary_file.read_text()) if summary_file.exists() else None
    inv_written = (out / "inventory.csv").exists()

    if summary:
        counts = summary["asset_alert_counts"]
        rej = summary["rejected_rows"]
        rej_txt = "; ".join(f"{r['alert_id']}: {r['reason']}" for r in rej) or "none"
        observed = (f"exit {p.returncode}; {summary['accepted']} accepted, {summary['rejected']} rejected "
                    f"({rej_txt}); " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    else:
        first = next((l for l in p.stdout.splitlines() if l.startswith("ERROR")), "no error message")
        observed = f"exit {p.returncode}; inventory.csv written: {'yes' if inv_written else 'no'}; {first}"

    ok = p.returncode == t["exit"]
    if summary:
        ok &= summary["accepted"] == t["accepted"] and summary["rejected"] == t["rejected"]
        ok &= summary["asset_alert_counts"] == t["counts"]
        if t["reject_id"]:
            ok &= any(r["alert_id"] == t["reject_id"] and t["text"] in r["reason"]
                      for r in summary["rejected_rows"])
    else:
        ok &= (not inv_written) and t["text"] is not None and t["text"] in p.stdout
    evidence = f"tests/evidence/{t['id']}.log; tests/runs/{t['id']}/"
    return observed, "PASS" if ok else "FAIL", evidence


def main():
    results = []
    for t in TESTS:
        observed, verdict, evidence = run(t)
        results.append([t["id"], t["case"], t["expected"], observed, verdict, evidence])
        print(f"{t['id']} {verdict}  {observed}")
    out = HERE / "validation" / "validation-results.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        w.writerows(results)
    print("Wrote", out)
    sys.exit(0 if all(r[4] == "PASS" for r in results) else 1)


if __name__ == "__main__":
    main()
