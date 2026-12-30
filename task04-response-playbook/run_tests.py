#!/usr/bin/env python3
"""Run every validation case and fill in validation-results.csv.

Expected results are written below BEFORE the program is run. They come from reading the
Task 03 triage evidence and the playbook rules by hand, not from build_playbook.py.
Observed results are read from the files the program produced, and pass_fail is computed
by comparing the two.
"""
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTS = ["response_playbook.md", "response_plan.md", "response_plan.csv"]

# Expected playbook sections for each P1 and P2 candidate, in the order the card must list them.
SECTIONS = {
    "CAND-LAB-02-2026010120": ["login_failed", "policy_denied"],   # high login_failed, low denials
    "CAND-LAB-01-2026010204": ["health_check", "policy_denied"],   # high health_check, low denial
    "CAND-LAB-01-2026010120": ["login_failed"],                    # high login_failed
    "CAND-LAB-01-2026010116": ["health_check"],                    # high health_check (+ low one)
    "CAND-LAB-01-2026010200": ["login_failed"],                    # medium login_failed, low health_check does not apply
    "CAND-LAB-03-2026010200": ["policy_denied", "login_failed"],   # high denial, medium login_failed
    "CAND-LAB-02-2026010204": ["policy_denied"],                   # high denial
}
OWNER_ROLE = {"LAB-01": "Lab Network Lead", "LAB-02": "Application Owner", "LAB-03": "Lab Desktop Support"}
RESPOND = {"P1": "15 minutes", "P2": "1 hour", "P3": "1 working day", "P4": "Weekly review"}
BANDS_T01 = {"P1": 3, "P2": 4, "P3": 4, "P4": 5}
TRIAGE = "input/baseline/triage_ranking.csv"


def minus(d, key):
    return {k: v for k, v in d.items() if k != key}


TESTS = [
    dict(id="T01", case="Normal input", triage=TRIAGE,
         expected="exit 0; 16 accepted, 0 rejected; bands P1 3, P2 4, P3 4, P4 5; 7 response cards with exactly the "
                  "expected playbook sections in the expected order (the section holding the high alert first); "
                  "owner role and response time on every plan row match the asset and band; playbook has all 4 bands "
                  "and all 3 event types; all 4 contain steps show an approver and 'Reversible: yes'; no IP address, "
                  "link, email address or code block in the playbook or plan",
         exit=0, accepted=16, rejected=0, bands=BANDS_T01, sections=SECTIONS, full_check=True),
    dict(id="T02", case="Missing or empty input", triage="tests/inputs/synthetic_T02_blank_asset.csv",
         expected="exit 0; 15 accepted, 1 rejected (CAND-LAB-03-2026010112, reason mentions blank asset_id, not filled "
                  "in); 7 cards; bands P1 3, P2 4, P3 3, P4 5",
         exit=0, accepted=15, rejected=1, bands={"P1": 3, "P2": 4, "P3": 3, "P4": 5}, sections=SECTIONS,
         reject_id="CAND-LAB-03-2026010112", text="blank asset_id"),
    dict(id="T03", case="Constraint violation", triage="tests/inputs/synthetic_T03_bad_priority.csv",
         expected="exit 0; 15 accepted, 1 rejected (CAND-LAB-02-2026010204, priority 'P9' has no entry in the "
                  "escalation matrix); 6 cards; bands P1 3, P2 3, P3 4, P4 5",
         exit=0, accepted=15, rejected=1, bands={"P1": 3, "P2": 3, "P3": 4, "P4": 5},
         sections=minus(SECTIONS, "CAND-LAB-02-2026010204"),
         reject_id="CAND-LAB-02-2026010204", text="priority 'P9' has no entry in the escalation matrix"),
    dict(id="T04", case="Empty triage file (header only, no rows)", triage="tests/inputs/synthetic_T04_header_only.csv",
         expected="exit 3; no output files written; message says there are no data rows",
         exit=3, no_outputs=True, text="no data rows"),
    dict(id="T05", case="Alert type the playbook does not cover", triage="tests/inputs/synthetic_T05_unsupported_event.csv",
         expected="exit 0; 15 accepted, 1 rejected (CAND-LAB-01-2026010120, event 'file_deleted' has no containment "
                  "steps in the playbook); 6 cards; bands P1 2, P2 4, P3 4, P4 5",
         exit=0, accepted=15, rejected=1, bands={"P1": 2, "P2": 4, "P3": 4, "P4": 5},
         sections=minus(SECTIONS, "CAND-LAB-01-2026010120"),
         reject_id="CAND-LAB-01-2026010120", text="event 'file_deleted' has no containment steps in the playbook"),
    dict(id="T06", case="Playbook rules: a priority band has no escalation entry", triage=TRIAGE,
         rules="tests/inputs/rules_T06_missing_P3",
         expected="exit 6; no output files written; message says escalation_matrix.csv has no row for priority P3",
         exit=6, no_outputs=True, text="no row for priority P3"),
    dict(id="T07", case="Playbook rules: a containment step with no approver", triage=TRIAGE,
         rules="tests/inputs/rules_T07_no_approval",
         expected="exit 6; no output files written; message names login_failed step 5 as a contain step with no approval",
         exit=6, no_outputs=True, text="login_failed step 5 is a contain step with no approval named"),
    dict(id="T08", case="Playbook rules: containment before evidence is saved", triage=TRIAGE,
         rules="tests/inputs/rules_T08_no_preserve_before_contain",
         expected="exit 6; no output files written; message says login_failed has a contain step (step 4) before any "
                  "preserve step",
         exit=6, no_outputs=True, text="login_failed has a contain step (step 4) before any preserve step"),
    dict(id="T09", case="Same triage rows in reverse order", triage="tests/inputs/synthetic_T09_reversed_order.csv",
         expected="exit 0; 16 accepted, 0 rejected; response_plan.csv is byte-for-byte identical to T01 and "
                  "response_plan.md is identical apart from the one line that names the input file "
                  "(row order in the file must not change the plan)",
         exit=0, accepted=16, rejected=0, bands=BANDS_T01, sections=SECTIONS, same_as="T01"),
]


def read_csv(path):
    return list(csv.DictReader(path.open(newline=""))) if path.exists() else None


def hygiene_problems(text):
    bad = []
    if re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text):
        bad.append("IP address")
    if re.search(r"https?://", text, re.I):
        bad.append("link")
    if re.search(r"\S+@\S+\.\S+", text):
        bad.append("email address")
    if "`" in text:
        bad.append("code block")
    return bad


def run(t):
    out = HERE / "tests" / "runs" / t["id"]
    cmd = [sys.executable, "build_playbook.py", "--triage", t["triage"], "--outdir", f"tests/runs/{t['id']}"]
    if t.get("rules"):
        cmd += ["--rules", t["rules"]]
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    log = [f"$ {' '.join(cmd)}", p.stdout.rstrip(), p.stderr.rstrip(), f"exit code: {p.returncode}"]
    for name in ("response_plan.csv", "rejects.csv"):
        f = out / name
        log.append(f"\n--- {name} ---\n" + (f.read_text() if f.exists() else "(not written)"))
    (HERE / "tests" / "evidence" / f"{t['id']}.log").write_text("\n".join(x for x in log if x != "") + "\n")

    sfile = out / "run-summary.json"
    summary = json.loads(sfile.read_text()) if sfile.exists() else None
    evidence = f"tests/evidence/{t['id']}.log; tests/runs/{t['id']}/"
    ok = p.returncode == t["exit"]

    if summary is None:
        written = [n for n in OUTS if (out / n).exists()]
        first = next((l for l in p.stdout.splitlines() if l.startswith("ERROR")), "no error message")
        observed = f"exit {p.returncode}; output files written: {'yes' if written else 'no'}; {first}"
        ok &= bool(t.get("no_outputs")) and not written and t["text"] in p.stdout
        return observed, ("PASS" if ok else "FAIL"), evidence

    plan = read_csv(out / "response_plan.csv") or []
    plan_md = (out / "response_plan.md").read_text()
    book = (out / "response_playbook.md").read_text()
    p12 = {r["candidate_id"]: r["playbook_sections"].split(";") if r["playbook_sections"] else [] for r in plan
           if r["priority"] in ("P1", "P2")}
    sections_ok = p12 == t["sections"]
    cards_in_md = len(re.findall(r"^## Rank \d+:", plan_md, re.M))
    rej = "; ".join(f"{r['candidate_id']}: {r['reason']}" for r in summary["rejected_rows"]) or "none"

    ok &= summary["accepted"] == t["accepted"] and summary["rejected"] == t["rejected"]
    ok &= summary["bands"] == t["bands"] and sections_ok and cards_in_md == len(t["sections"])
    if t.get("reject_id"):
        ok &= any(r["candidate_id"] == t["reject_id"] and t["text"] in r["reason"] for r in summary["rejected_rows"])
    parts = [f"exit {p.returncode}", f"{summary['accepted']} accepted, {summary['rejected']} rejected ({rej})",
             "bands " + ", ".join(f"{k} {v}" for k, v in summary["bands"].items()),
             f"{cards_in_md} response cards", f"sections and order match expected: {'yes' if sections_ok else 'no'}"]

    if t.get("full_check"):
        rows_ok = all(r["owner_role"] == OWNER_ROLE[r["asset_id"]] and r["respond_within"] == RESPOND[r["priority"]]
                      for r in plan) and len(plan) == t["accepted"]
        book_ok = all(f"### {x}" in book for x in ("P1", "P2", "P3", "P4", "login_failed", "policy_denied", "health_check"))
        contain = [l for l in book.splitlines() if re.match(r"^\d+\. \*\*contain\.\*\*", l)]
        contain_ok = len(contain) == 4 and all("Approval needed:" in l and "Reversible: yes" in l for l in contain)
        hyg = hygiene_problems(book) + hygiene_problems(plan_md)
        related_ok = any(r["candidate_id"] == "CAND-LAB-02-2026010120" and "CAND-LAB-01-2026010120" in r["related_candidates"]
                         for r in plan)
        ok &= rows_ok and book_ok and contain_ok and not hyg and related_ok
        parts += [f"owner role and response time correct on all {len(plan)} plan rows: {'yes' if rows_ok else 'no'}",
                  f"playbook has all 4 bands and 3 event types: {'yes' if book_ok else 'no'}",
                  f"{len(contain)} contain steps, each with an approver and 'Reversible: yes': {'yes' if contain_ok else 'no'}",
                  f"related candidate linked for rank 1: {'yes' if related_ok else 'no'}",
                  f"no IP address, link, email address or code block in either document: {'yes' if not hyg else 'no (' + ', '.join(hyg) + ')'}"]
    if t.get("same_as"):
        ref = HERE / "tests" / "runs" / t["same_as"]
        def body(path):  # the plan names its input file on one line, which is meant to differ
            return [l for l in path.read_text().splitlines() if not l.startswith("- Triage file:")]
        same_csv = (ref / "response_plan.csv").read_bytes() == (out / "response_plan.csv").read_bytes()
        same_md = body(ref / "response_plan.md") == body(out / "response_plan.md")
        ok &= same_csv and same_md
        parts.append(f"response_plan.csv identical to {t['same_as']}: {'yes' if same_csv else 'no'}; "
                     f"response_plan.md identical apart from the line naming the input file: {'yes' if same_md else 'no'}")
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
