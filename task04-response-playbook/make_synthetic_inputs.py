#!/usr/bin/env python3
"""Make the synthetic test inputs. The Task 03 triage file and the playbook rules are never modified.
Each file changes exactly one thing."""
import csv
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIAGE = HERE / "input" / "baseline" / "triage_ranking.csv"
RULES = HERE / "input" / "playbook_source"
DST = HERE / "tests" / "inputs"
DST.mkdir(parents=True, exist_ok=True)

with TRIAGE.open(newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    header = reader.fieldnames
    rows = list(reader)


def write_triage(name, new_rows):
    with (DST / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(new_rows)


def changed(cid, field, fn):
    out = []
    for r in rows:
        r = dict(r)
        if r["candidate_id"] == cid:
            r[field] = fn(r[field])
        out.append(r)
    return out


write_triage("synthetic_T02_blank_asset.csv", changed("CAND-LAB-03-2026010112", "asset_id", lambda v: ""))
write_triage("synthetic_T03_bad_priority.csv", changed("CAND-LAB-02-2026010204", "priority", lambda v: "P9"))
write_triage("synthetic_T04_header_only.csv", [])
write_triage("synthetic_T05_unsupported_event.csv",
             changed("CAND-LAB-01-2026010120", "evidence", lambda v: v.replace("login_failed", "file_deleted")))
write_triage("synthetic_T09_reversed_order.csv", list(reversed(rows)))


def rules_copy(name):
    d = DST / name
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(RULES, d)
    return d


def rewrite(path, fn):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols, rs = reader.fieldnames, list(reader)
    rs = fn(rs)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rs)


# T06: the escalation matrix has no P3 row
d = rules_copy("rules_T06_missing_P3")
rewrite(d / "escalation_matrix.csv", lambda rs: [r for r in rs if r["priority"] != "P3"])

# T07: a contain step with no approval named (login_failed step 5)
d = rules_copy("rules_T07_no_approval")


def no_approval(rs):
    for r in rs:
        if r["event_type"] == "login_failed" and r["step"] == "5":
            r["approval_needed"] = "none"
    return rs


rewrite(d / "containment_steps.csv", no_approval)

# T08: no preserve step before the first contain step (login_failed preserve step removed, rest renumbered)
d = rules_copy("rules_T08_no_preserve_before_contain")


def drop_preserve(rs):
    out, n = [], 0
    for r in rs:
        if r["event_type"] == "login_failed":
            if r["action_type"] == "preserve":
                continue
            n += 1
            r["step"] = str(n)
        out.append(r)
    return out


rewrite(d / "containment_steps.csv", drop_preserve)
print("Wrote synthetic triage files and 3 altered rule sets to", DST)
