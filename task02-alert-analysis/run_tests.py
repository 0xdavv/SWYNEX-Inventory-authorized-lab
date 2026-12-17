#!/usr/bin/env python3
"""Run every validation case and fill in validation-results.csv.

Expected results are written below BEFORE the script runs. They were worked out by
hand from practice-data.csv with a separate throwaway check, not by analyze_alerts.py.
Observed results are read from the files the script actually produced, and pass_fail
is computed by comparing the two.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = "2026-01-01T{}:00:00Z"
WJ2 = "2026-01-02T{}:00:00Z"

# Expected (window_start, asset, alert_count) for the original file, 4-hour windows.
GROUPS_T01 = [
    (W.format("08"), "LAB-01", 1), (W.format("08"), "LAB-02", 1), (W.format("08"), "LAB-03", 2),
    (W.format("12"), "LAB-01", 1), (W.format("12"), "LAB-02", 1), (W.format("12"), "LAB-03", 2),
    (W.format("16"), "LAB-01", 2), (W.format("16"), "LAB-02", 1), (W.format("16"), "LAB-03", 1),
    (W.format("20"), "LAB-01", 1), (W.format("20"), "LAB-02", 3),
    (WJ2.format("00"), "LAB-01", 2), (WJ2.format("00"), "LAB-03", 2),
    (WJ2.format("04"), "LAB-01", 2), (WJ2.format("04"), "LAB-02", 1), (WJ2.format("04"), "LAB-03", 1),
]
FLAGS_T01 = [W.format("20"), WJ2.format("04")]
# T02: ALERT-0005 (LAB-02, 12:00 window, the only alert in that cell) is rejected.
GROUPS_T02 = [g for g in GROUPS_T01 if g != (W.format("12"), "LAB-02", 1)]
# T03: ALERT-0011 (LAB-01, 16:00 window) is rejected, so that cell drops from 2 to 1.
GROUPS_T03 = [(w, a, 1) if (w, a) == (W.format("16"), "LAB-01") else (w, a, n) for w, a, n in GROUPS_T01]
# T05: four alerts on window edges.
GROUPS_T05 = [(W.format("08"), "LAB-01", 1), (W.format("12"), "LAB-01", 2), (W.format("16"), "LAB-01", 1)]

TESTS = [
    dict(id="T01", case="Normal input", input="input/practice-data.csv", args=[],
         expected="exit 0; 24 accepted, 0 rejected; 16 asset-window groups matching the hand-worked table "
                  "(all 24 alerts grouped); 6 windows; windows 2026-01-01T20:00:00Z and 2026-01-02T04:00:00Z "
                  "flagged; totals reconcile with Task 01 inventory",
         exit=0, accepted=24, rejected=0, groups=GROUPS_T01, windows=6, flags=FLAGS_T01, reconciles=True),
    dict(id="T02", case="Missing or empty input", input="tests/inputs/synthetic_T02_blank_asset.csv", args=[],
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0005, reason mentions blank asset, not filled in); "
                  "15 groups (the LAB-02 12:00 group disappears); 6 windows; same 2 flags; "
                  "reconciliation with Task 01 reports a difference",
         exit=0, accepted=23, rejected=1, reject_id="ALERT-0005", text="blank asset",
         groups=GROUPS_T02, windows=6, flags=FLAGS_T01, reconciles=False),
    dict(id="T03", case="Constraint violation", input="tests/inputs/synthetic_T03_bad_severity.csv", args=[],
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0011, severity 'critical' not in allowed list); "
                  "16 groups with LAB-01 16:00 dropping from 2 to 1; 6 windows; same 2 flags; "
                  "reconciliation with Task 01 reports a difference",
         exit=0, accepted=23, rejected=1, reject_id="ALERT-0011", text="severity 'critical' not in allowed list",
         groups=GROUPS_T03, windows=6, flags=FLAGS_T01, reconciles=False),
    dict(id="T04", case="Empty input file (header only, no rows)", input="tests/inputs/synthetic_T04_header_only.csv",
         args=[], expected="exit 3; no output files written; message says there are no data rows",
         exit=3, no_outputs=True, text="no data rows"),
    dict(id="T05", case="Alerts exactly on window edges", input="tests/inputs/synthetic_T05_window_boundaries.csv",
         args=[], expected="exit 0; 4 accepted, 0 rejected; 11:59:59 goes in the 08:00 window, 12:00:00 and 15:59:59 "
                           "in the 12:00 window, 16:00:00 in the 16:00 window: groups 08:00=1, 12:00=2, 16:00=1; "
                           "3 windows; no flags",
         exit=0, accepted=4, rejected=0, groups=GROUPS_T05, windows=3, flags=[]),
    dict(id="T06", case="Same alerts in reverse order", input="tests/inputs/synthetic_T06_reversed_order.csv",
         args=[], expected="exit 0; 24 accepted, 0 rejected; alert_analysis.csv is byte-for-byte identical to T01 "
                           "(order of rows in the input must not matter)",
         exit=0, accepted=24, rejected=0, groups=GROUPS_T01, windows=6, flags=FLAGS_T01, reconciles=True,
         same_as="T01"),
    dict(id="T07", case="Invalid window size (5 hours does not divide 24)", input="input/practice-data.csv",
         args=["--window-hours", "5"], expected="exit 5; no output files written; message names --window-hours",
         exit=5, no_outputs=True, text="--window-hours"),
]


def read_csv(path):
    return list(csv.DictReader(path.open(newline=""))) if path.exists() else None


def run(t):
    out = HERE / "tests" / "runs" / t["id"]
    cmd = [sys.executable, "analyze_alerts.py", "--input", t["input"],
           "--outdir", f"tests/runs/{t['id']}"] + t["args"]
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    log = [f"$ {' '.join(cmd)}", p.stdout.rstrip(), p.stderr.rstrip(), f"exit code: {p.returncode}"]
    for name in ("alert_analysis.csv", "window_summary.csv", "rejects.csv"):
        f = out / name
        log.append(f"\n--- {name} ---\n" + (f.read_text() if f.exists() else "(not written)"))
    (HERE / "tests" / "evidence" / f"{t['id']}.log").write_text("\n".join(x for x in log if x != "") + "\n")

    sfile = out / "run-summary.json"
    summary = json.loads(sfile.read_text()) if sfile.exists() else None
    evidence = f"tests/evidence/{t['id']}.log; tests/runs/{t['id']}/"
    ok = p.returncode == t["exit"]

    if summary is None:
        written = [n for n in ("alert_analysis.csv", "window_summary.csv", "asset_window_matrix.csv")
                   if (out / n).exists()]
        first = next((l for l in p.stdout.splitlines() if l.startswith("ERROR")), "no error message")
        observed = f"exit {p.returncode}; output files written: {'yes' if written else 'no'}; {first}"
        ok &= bool(t.get("no_outputs")) and not written and t["text"] in p.stdout
        return observed, ("PASS" if ok else "FAIL"), evidence

    analysis = read_csv(out / "alert_analysis.csv") or []
    wsum = read_csv(out / "window_summary.csv") or []
    groups = [(r["window_start"], r["asset_id"], int(r["alert_count"])) for r in analysis]
    flags = [r["window_start"] for r in wsum if r["flag"]]
    total = sum(g[2] for g in groups)
    rej = "; ".join(f"{r['alert_id']}: {r['reason']}" for r in summary["rejected_rows"]) or "none"

    ok &= summary["accepted"] == t["accepted"] and summary["rejected"] == t["rejected"]
    ok &= total == summary["accepted"]                      # every accepted alert is grouped exactly once
    ok &= groups == t["groups"] and len(wsum) == t["windows"] and flags == t["flags"]
    if t.get("reject_id"):
        ok &= any(r["alert_id"] == t["reject_id"] and t["text"] in r["reason"] for r in summary["rejected_rows"])
    if "reconciles" in t:
        ok &= summary["reconciles_with_task01"] == t["reconciles"]
    parts = [f"exit {p.returncode}", f"{summary['accepted']} accepted, {summary['rejected']} rejected ({rej})",
             f"{len(groups)} groups, grouped total {total}", f"{len(wsum)} windows",
             f"flagged windows: {', '.join(flags) or 'none'}",
             f"reconciles with Task 01: {summary['reconciles_with_task01']}",
             f"groups match expected table: {'yes' if groups == t['groups'] else 'no'}"]
    if t.get("same_as"):
        ref = HERE / "tests" / "runs" / t["same_as"] / "alert_analysis.csv"
        same = ref.exists() and ref.read_bytes() == (out / "alert_analysis.csv").read_bytes()
        ok &= same
        parts.append(f"alert_analysis.csv identical to {t['same_as']}: {'yes' if same else 'no'}")
    return "; ".join(parts), ("PASS" if ok else "FAIL"), evidence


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
