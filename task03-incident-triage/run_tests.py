#!/usr/bin/env python3
"""Run every validation case and fill in validation-results.csv.

Expected rankings below were copied from tests/independent_check.py BEFORE the main
program was run. That script does not import triage_incidents.py. Observed results
are read from the files the program actually produced, and pass_fail is computed by
comparing the two.
"""
import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (candidate_id, score, priority) in rank order. Source: tests/independent_check.py
RANK_T01 = [
    ("CAND-LAB-02-2026010120", 9, "P1"), ("CAND-LAB-01-2026010204", 8, "P1"),
    ("CAND-LAB-01-2026010120", 8, "P1"), ("CAND-LAB-01-2026010116", 7, "P2"),
    ("CAND-LAB-01-2026010200", 7, "P2"), ("CAND-LAB-03-2026010200", 6, "P2"),
    ("CAND-LAB-02-2026010204", 6, "P2"), ("CAND-LAB-03-2026010112", 4, "P3"),
    ("CAND-LAB-01-2026010108", 4, "P3"), ("CAND-LAB-02-2026010108", 4, "P3"),
    ("CAND-LAB-03-2026010116", 4, "P3"), ("CAND-LAB-03-2026010108", 3, "P4"),
    ("CAND-LAB-03-2026010204", 3, "P4"), ("CAND-LAB-01-2026010112", 3, "P4"),
    ("CAND-LAB-02-2026010116", 3, "P4"), ("CAND-LAB-02-2026010112", 2, "P4"),
]
# ALERT-0005 rejected: the only alert in CAND-LAB-02-2026010112 disappears, nothing else moves.
RANK_T02 = [r for r in RANK_T01 if r[0] != "CAND-LAB-02-2026010112"]
# ALERT-0011 rejected: LAB-01 16:00 falls to 3 (P4) and the 16:00 window loses its only high alert,
# so LAB-02 16:00 falls to 2 and LAB-03 16:00 falls to 3.
RANK_T03 = [
    ("CAND-LAB-02-2026010120", 9, "P1"), ("CAND-LAB-01-2026010204", 8, "P1"),
    ("CAND-LAB-01-2026010120", 8, "P1"), ("CAND-LAB-01-2026010200", 7, "P2"),
    ("CAND-LAB-03-2026010200", 6, "P2"), ("CAND-LAB-02-2026010204", 6, "P2"),
    ("CAND-LAB-03-2026010112", 4, "P3"), ("CAND-LAB-01-2026010108", 4, "P3"),
    ("CAND-LAB-02-2026010108", 4, "P3"), ("CAND-LAB-03-2026010108", 3, "P4"),
    ("CAND-LAB-03-2026010116", 3, "P4"), ("CAND-LAB-03-2026010204", 3, "P4"),
    ("CAND-LAB-01-2026010112", 3, "P4"), ("CAND-LAB-01-2026010116", 3, "P4"),
    ("CAND-LAB-02-2026010112", 2, "P4"), ("CAND-LAB-02-2026010116", 2, "P4"),
]
# Two identical-score candidates on LAB-01, 08:00 and 12:00 windows. Earlier window ranks first.
RANK_T05 = [("CAND-LAB-01-2026010108", 3, "P4"), ("CAND-LAB-01-2026010112", 3, "P4")]

TESTS = [
    dict(id="T01", case="Normal input", input="input/practice-data.csv",
         expected="exit 0; 24 accepted, 0 rejected; 16 candidates in exactly the rank order, scores and bands "
                  "worked out independently (P1 3, P2 4, P3 4, P4 5); groups reconcile with Task 02; every "
                  "candidate has an uncertainty note and next step; confidence is only low or medium; "
                  "uncertainty notes for CAND-LAB-02-2026010120, CAND-LAB-02-2026010108 and "
                  "CAND-LAB-01-2026010200 name the neighbouring alert across the window edge "
                  "(ALERT-0012, ALERT-0005, ALERT-0021); every P1 and P2 candidate appears in triage_notes.md",
         exit=0, accepted=24, rejected=0, rank=RANK_T01, reconciles=True,
         contains={"CAND-LAB-02-2026010120": "ALERT-0012", "CAND-LAB-02-2026010108": "ALERT-0005",
                   "CAND-LAB-01-2026010200": "ALERT-0021"}),
    dict(id="T02", case="Missing or empty input", input="tests/inputs/synthetic_T02_blank_asset.csv",
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0005, reason mentions blank asset, not filled in); "
                  "15 candidates, same order as T01 without CAND-LAB-02-2026010112; reconciliation with Task 02 "
                  "reports a difference",
         exit=0, accepted=23, rejected=1, rank=RANK_T02, reconciles=False,
         reject_id="ALERT-0005", text="blank asset"),
    dict(id="T03", case="Constraint violation", input="tests/inputs/synthetic_T03_bad_severity.csv",
         expected="exit 0; 23 accepted, 1 rejected (ALERT-0011, severity 'critical' not in allowed list); "
                  "16 candidates; one rejected row also moves other candidates: LAB-01 16:00 falls to 3, "
                  "LAB-02 16:00 to 2, LAB-03 16:00 to 3; reconciliation with Task 02 reports a difference",
         exit=0, accepted=23, rejected=1, rank=RANK_T03, reconciles=False,
         reject_id="ALERT-0011", text="severity 'critical' not in allowed list"),
    dict(id="T04", case="Empty input file (header only, no rows)", input="tests/inputs/synthetic_T04_header_only.csv",
         expected="exit 3; no output files written; message says there are no data rows",
         exit=3, no_outputs=True, text="no data rows"),
    dict(id="T05", case="Tied scores", input="tests/inputs/synthetic_T05_tied_scores.csv",
         expected="exit 0; 2 accepted, 0 rejected; both candidates score 3 (P4); the earlier window ranks first "
                  "even though it is listed second in the file and has the higher alert ID",
         exit=0, accepted=2, rejected=0, rank=RANK_T05),
    dict(id="T06", case="Same alerts in reverse order", input="tests/inputs/synthetic_T06_reversed_order.csv",
         expected="exit 0; 24 accepted, 0 rejected; triage_ranking.csv is byte-for-byte identical to T01 "
                  "(row order in the input must not change the ranking)",
         exit=0, accepted=24, rejected=0, rank=RANK_T01, reconciles=True, same_as="T01"),
]


def read_csv(path):
    return list(csv.DictReader(path.open(newline=""))) if path.exists() else None


def run(t):
    out = HERE / "tests" / "runs" / t["id"]
    cmd = [sys.executable, "triage_incidents.py", "--input", t["input"], "--outdir", f"tests/runs/{t['id']}"]
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    log = [f"$ {' '.join(cmd)}", p.stdout.rstrip(), p.stderr.rstrip(), f"exit code: {p.returncode}"]
    for name in ("triage_ranking.csv", "rejects.csv", "triage_notes.md"):
        f = out / name
        log.append(f"\n--- {name} ---\n" + (f.read_text() if f.exists() else "(not written)"))
    (HERE / "tests" / "evidence" / f"{t['id']}.log").write_text("\n".join(x for x in log if x != "") + "\n")

    sfile = out / "run-summary.json"
    summary = json.loads(sfile.read_text()) if sfile.exists() else None
    evidence = f"tests/evidence/{t['id']}.log; tests/runs/{t['id']}/"
    ok = p.returncode == t["exit"]

    if summary is None:
        written = [n for n in ("triage_ranking.csv", "triage_notes.md") if (out / n).exists()]
        first = next((l for l in p.stdout.splitlines() if l.startswith("ERROR")), "no error message")
        observed = f"exit {p.returncode}; output files written: {'yes' if written else 'no'}; {first}"
        ok &= bool(t.get("no_outputs")) and not written and t["text"] in p.stdout
        return observed, ("PASS" if ok else "FAIL"), evidence

    rows = read_csv(out / "triage_ranking.csv") or []
    notes = (out / "triage_notes.md").read_text() if (out / "triage_notes.md").exists() else ""
    ranking = [(r["candidate_id"], int(r["score"]), r["priority"]) for r in rows]
    by_id = {r["candidate_id"]: r for r in rows}
    want_bands = {b: Counter(x[2] for x in t["rank"]).get(b, 0) for b in ("P1", "P2", "P3", "P4")}
    rank_numbers_ok = [int(r["rank"]) for r in rows] == list(range(1, len(rows) + 1))
    complete = all(r["uncertainty"].strip() and r["next_step"].strip() and r["evidence"].strip() for r in rows)
    conf_ok = all(r["confidence"] in ("low", "medium") for r in rows)
    notes_ok = all(r["candidate_id"] in notes for r in rows if r["priority"] in ("P1", "P2"))
    rej = "; ".join(f"{r['alert_id']}: {r['reason']}" for r in summary["rejected_rows"]) or "none"

    ok &= summary["accepted"] == t["accepted"] and summary["rejected"] == t["rejected"]
    ok &= ranking == t["rank"] and summary["bands"] == want_bands
    ok &= rank_numbers_ok and complete and conf_ok and notes_ok
    if "reconciles" in t:
        ok &= summary["reconciles_with_task02"] == t["reconciles"]
    if t.get("reject_id"):
        ok &= any(r["alert_id"] == t["reject_id"] and t["text"] in r["reason"] for r in summary["rejected_rows"])
    contains_ok = True
    for cid, needle in t.get("contains", {}).items():
        contains_ok &= cid in by_id and needle in by_id[cid]["uncertainty"]
    ok &= contains_ok
    top3 = ", ".join(f"{c}({s} {b})" for c, s, b in ranking[:3])
    parts = [f"exit {p.returncode}", f"{summary['accepted']} accepted, {summary['rejected']} rejected ({rej})",
             f"{summary['candidates']} candidates", "bands " + ", ".join(f"{k} {v}" for k, v in summary["bands"].items()),
             f"ranking, scores and bands match expected: {'yes' if ranking == t['rank'] else 'no'}",
             f"top 3: {top3}", f"reconciles with Task 02: {summary['reconciles_with_task02']}",
             f"every candidate has evidence, uncertainty and next step: {'yes' if complete else 'no'}",
             f"confidence only low or medium: {'yes' if conf_ok else 'no'}",
             f"all P1 and P2 candidates in triage_notes.md: {'yes' if notes_ok else 'no'}"]
    if t.get("contains"):
        parts.append(f"edge-of-window notes present: {'yes' if contains_ok else 'no'}")
    if t.get("same_as"):
        ref = HERE / "tests" / "runs" / t["same_as"] / "triage_ranking.csv"
        same = ref.exists() and ref.read_bytes() == (out / "triage_ranking.csv").read_bytes()
        ok &= same
        parts.append(f"triage_ranking.csv identical to {t['same_as']}: {'yes' if same else 'no'}")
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
