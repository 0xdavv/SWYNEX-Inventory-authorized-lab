#!/usr/bin/env python3
"""Response playbook builder for Swynex Task 04 (fictional practice lab).

Does three things, and never touches any system:
  1. Checks the playbook source rules (input/playbook_source) against written safety rules.
  2. Renders the playbook document from those rules and the prose template.
  3. Applies the playbook to the Task 03 triage ranking, giving each candidate a response card.

Writes:
  response_playbook.md   THE DELIVERABLE: the playbook
  response_plan.md       the playbook applied to the triage run (cards for P1 and P2)
  response_plan.csv      one row per triage candidate
  rejects.csv            triage rows that failed a check, with the reason
  run-summary.json       counts for this run

Exit codes: 0 ok, 2 file not found, 3 empty input / no data rows, 4 wrong header,
            6 invalid playbook rules, 7 an output contains an address, link or code block.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

PRIORITIES = ["P1", "P2", "P3", "P4"]
ACTION_TYPES = {"verify", "preserve", "decide", "contain", "escalate"}
REQUIRED_ROLES = {"SOC Analyst", "Incident Lead", "Lab Manager"}
TRIAGE_COLS = ["rank", "candidate_id", "asset_id", "window_start", "priority", "score", "highest_severity",
               "alert_count", "confidence", "related_candidates", "evidence", "uncertainty"]
CAND_RE = re.compile(r"^CAND-LAB-\d{2}-\d{10}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
EVIDENCE_RE = re.compile(r"^(ALERT-\d{4}) (low|medium|high) (\w+) \(([\w-]+)\) ")
HYGIENE = {  # things that must never appear in a playbook that is not to be run
    "an IP address": re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"),
    "a web link": re.compile(r"https?://", re.I),
    "an email address": re.compile(r"\S+@\S+\.\S+"),
    "a code block or command": re.compile(r"`"),
}
OUTPUT_FILES = ["response_playbook.md", "response_plan.md", "response_plan.csv", "rejects.csv", "run-summary.json"]


def fail(code, msg):
    print(f"ERROR: {msg}")
    sys.exit(code)


def read_rows(path):
    if not path.is_file():
        fail(2, f"file not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def load_register(path):
    _, rows = read_rows(path)
    return {r["asset_id"]: r for r in rows}


def load_rules(rules_dir):
    out = {}
    for name in ("roles", "escalation_matrix", "events", "containment_steps"):
        cols, rows = read_rows(rules_dir / f"{name}.csv")
        out[name] = rows
    template = rules_dir / "playbook_template.md"
    if not template.is_file():
        fail(2, f"file not found: {template}")
    out["template"] = template.read_text(encoding="utf-8")
    return out


def validate_rules(rules):
    """Safety rules for the playbook itself. Returns a list of problems."""
    problems = []
    roles = {r["role"] for r in rules["roles"]}
    for missing in sorted(REQUIRED_ROLES - roles):
        problems.append(f"roles.csv has no row for the role '{missing}'")
    for r in rules["roles"] + rules["events"] + rules["escalation_matrix"] + rules["containment_steps"]:
        for k, v in r.items():
            if v is None or not str(v).strip():
                problems.append(f"a blank value in column '{k}' (row starting {list(r.values())[0]})")
    seen = Counter(r["priority"] for r in rules["escalation_matrix"])
    for p in PRIORITIES:
        if seen[p] != 1:
            problems.append(f"escalation_matrix.csv has no row for priority {p}" if seen[p] == 0
                            else f"escalation_matrix.csv has {seen[p]} rows for priority {p}")
    events = {r["event_type"] for r in rules["events"]}
    for r in rules["events"]:
        if r["applies_when"] not in ("any", "high_only"):
            problems.append(f"events.csv: {r['event_type']} has applies_when '{r['applies_when']}'")
    step_events = {r["event_type"] for r in rules["containment_steps"]}
    for e in sorted(events - step_events):
        problems.append(f"containment_steps.csv has no steps for event {e}")
    for e in sorted(step_events - events):
        problems.append(f"containment_steps.csv has steps for event {e} that is not in events.csv")
    for e in sorted(events & step_events):
        steps = sorted((r for r in rules["containment_steps"] if r["event_type"] == e), key=lambda r: int(r["step"]))
        if [int(s["step"]) for s in steps] != list(range(1, len(steps) + 1)):
            problems.append(f"containment_steps.csv: {e} step numbers are not 1 to {len(steps)} with no gaps")
        first_contain = None
        for s in steps:
            n, kind = int(s["step"]), s["action_type"]
            if kind not in ACTION_TYPES:
                problems.append(f"{e} step {n} has unknown action type '{kind}'")
            if kind == "contain":
                if s["approval_needed"].strip().lower() == "none":
                    problems.append(f"{e} step {n} is a contain step with no approval named")
                if s["reversible"].strip().lower() != "yes":
                    problems.append(f"{e} step {n} is a contain step that is not reversible")
                if first_contain is None:
                    first_contain = n
        if first_contain is not None:
            before = [s["action_type"] for s in steps if int(s["step"]) < first_contain]
            for need in ("verify", "preserve"):
                if need not in before:
                    problems.append(f"{e} has a contain step (step {first_contain}) before any {need} step")
        if not any(s["action_type"] == "escalate" for s in steps):
            problems.append(f"{e} has no escalate step")
    return problems


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def step_line(s, prefix=""):
    line = f"{prefix}{s['step']}. **{s['action_type']}.** {s['action']}"
    if s["action_type"] == "contain":
        line += f" Approval needed: {s['approval_needed']}. Reversible: {s['reversible']}."
    return line + f" Why: {s['why']}"


def steps_for(rules, event):
    return sorted((r for r in rules["containment_steps"] if r["event_type"] == event), key=lambda r: int(r["step"]))


def render_playbook(rules, register):
    roles = md_table(["Role", "Filled by", "Does what"],
                     [[r["role"], r["filled_by"], r["responsibility"]] for r in rules["roles"]])
    owners = md_table(["Asset", "Hostname", "Machine role", "Owner role", "Owner", "Criticality"],
                      [[a, r["hostname"], r["role"], r["owner_role"], r["owner_name"], r["criticality"]]
                       for a, r in register.items()])
    esc = []
    for p in PRIORITIES:
        m = next(r for r in rules["escalation_matrix"] if r["priority"] == p)
        esc += [f"### {p}: {m['meaning']}", "", f"- Respond within: {m['respond_within']}", f"- Notify: {m['notify']}",
                f"- Escalate further if: {m['escalate_further_if']}", f"- Updates: {m['updates']}",
                f"- Close when: {m['close_when']}", ""]
    cont = []
    for e in rules["events"]:
        cont += [f"### {e['event_type']}", "", f"What it means: {e['what_it_means']}", "", f"When to use: {e['when_to_use']}", ""]
        cont += [step_line(s) for s in steps_for(rules, e["event_type"])] + [""]
    text = rules["template"]
    for key, val in (("{{ROLES_TABLE}}", roles), ("{{ASSET_OWNERS_TABLE}}", owners),
                     ("{{ESCALATION_SECTIONS}}", "\n".join(esc).rstrip()),
                     ("{{CONTAINMENT_SECTIONS}}", "\n".join(cont).rstrip())):
        text = text.replace(key, val)
    return text


def check_triage_row(row, seen, register, matrix_priorities, event_names):
    reasons = []
    for col in ("candidate_id", "asset_id", "window_start", "priority", "rank", "score", "confidence"):
        if not (row.get(col) or "").strip():
            reasons.append(f"blank {col}")
    cid = (row.get("candidate_id") or "").strip()
    if cid and not CAND_RE.match(cid):
        reasons.append(f"candidate_id '{cid}' not in CAND-LAB-00-0000000000 format")
    elif cid in seen:
        reasons.append(f"duplicate candidate_id '{cid}'")
    asset = (row.get("asset_id") or "").strip()
    if asset and asset not in register:
        reasons.append(f"asset '{asset}' not in lab register")
    ws = (row.get("window_start") or "").strip()
    if ws and not TS_RE.match(ws):
        reasons.append(f"window_start '{ws}' is not UTC ISO 8601")
    pr = (row.get("priority") or "").strip()
    if pr and pr not in matrix_priorities:
        reasons.append(f"priority '{pr}' has no entry in the escalation matrix")
    for col in ("rank", "score"):
        v = (row.get(col) or "").strip()
        if v and not v.lstrip("-").isdigit():
            reasons.append(f"{col} '{v}' is not a whole number")
    conf = (row.get("confidence") or "").strip()
    if conf and conf not in ("low", "medium"):
        reasons.append(f"confidence '{conf}' is not low or medium")
    items = [EVIDENCE_RE.match(x.strip()) for x in (row.get("evidence") or "").split(";") if x.strip()]
    if not items or any(m is None for m in items):
        reasons.append("evidence is not in the expected format")
    else:
        for e in sorted({m.group(3) for m in items}):
            if e not in event_names:
                reasons.append(f"event '{e}' has no containment steps in the playbook")
    return reasons, items


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--triage", default=str(HERE / "input" / "baseline" / "triage_ranking.csv"))
    ap.add_argument("--register", default=str(HERE / "input" / "baseline" / "lab-register.csv"))
    ap.add_argument("--rules", default=str(HERE / "input" / "playbook_source"))
    ap.add_argument("--outdir", default=str(HERE / "output"))
    args = ap.parse_args()
    triage_path, outdir = Path(args.triage), Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for name in OUTPUT_FILES:  # remove stale results so an old run is never mistaken for this one
        (outdir / name).unlink(missing_ok=True)

    register = load_register(Path(args.register))
    rules = load_rules(Path(args.rules))
    problems = validate_rules(rules)
    if problems:
        fail(6, "playbook rules invalid: " + "; ".join(problems) + ". No output written.")
    matrix = {r["priority"]: r for r in rules["escalation_matrix"]}
    events = {r["event_type"]: r for r in rules["events"]}
    playbook = render_playbook(rules, register)

    cols, rows = read_rows(triage_path)
    if cols is None:
        fail(3, "triage file is empty (no header row). No output written.")
    missing = [c for c in TRIAGE_COLS if c not in cols]
    if missing:
        fail(4, f"triage file is missing columns {missing}. No output written.")
    if not rows:
        fail(3, "triage file has a header but no data rows. No output written, because an empty "
                "response plan could be mistaken for 'nothing needs a response'.")

    accepted, rejected, seen = [], [], set()
    for i, row in enumerate(rows, start=2):
        reasons, items = check_triage_row(row, seen, register, set(matrix), set(events))
        if (row.get("candidate_id") or "").strip():
            seen.add(row["candidate_id"].strip())
        if reasons:
            rejected.append({"line_number": i, "candidate_id": (row.get("candidate_id") or "").strip(),
                             "reason": "; ".join(reasons)})
            continue
        evs = {m.group(3) for m in items}
        high_health = any(m.group(2) == "high" and m.group(3) == "health_check" for m in items)
        high_events = {m.group(3) for m in items if m.group(2) == "high"}
        sections = [e for e in events
                    if e in evs and (events[e]["applies_when"] == "any" or e in high_events)]
        sections.sort(key=lambda e: (e not in high_events, list(events).index(e)))
        reg = register[row["asset_id"].strip()]
        related = [x for x in (row.get("related_candidates") or "").split(";") if x.strip()]
        notes = []
        if related:
            who = []
            for x in related:
                m = re.match(r"CAND-(LAB-\d{2})-", x)
                a = m.group(1) if m else "unknown asset"
                who.append(f"{x} ({a} owner: {register[a]['owner_role'] if a in register else 'not in register'})")
            notes.append(f"Handle together with {', '.join(who)} under one Incident Lead. "
                         "Notify the owner of each asset involved.")
        if len(sections) > 1 and sections[0] in high_events:
            notes.append(f"Start with {sections[0]}, which holds the high alert.")
        if len(sections) > 1:
            notes.append("More than one section applies: finish the verify and preserve steps of every section "
                         "before the first contain step of any section, then ask for approval once.")
        if row["confidence"].strip() == "low":
            notes.append("Low confidence in the triage: finish the verify steps before any containment step.")
        if row["priority"].strip() in ("P1", "P2") and not sections:
            notes.append("No event-specific steps apply. Follow the priority handling only.")
        accepted.append({"rank": int(row["rank"]), "id": row["candidate_id"].strip(), "asset": row["asset_id"].strip(),
                         "host": reg["hostname"], "owner": reg["owner_name"], "owner_role": reg["owner_role"],
                         "window": row["window_start"].strip(), "priority": row["priority"].strip(),
                         "score": row["score"].strip(), "confidence": row["confidence"].strip(),
                         "related": related, "sections": sections, "notes": " ".join(notes),
                         "uncertainty": (row.get("uncertainty") or "").strip(), "label": reg["data_label"]})
    accepted.sort(key=lambda c: c["rank"])
    bands = Counter(c["priority"] for c in accepted)
    cards = [c for c in accepted if c["priority"] in ("P1", "P2")]

    plan = ["# Response plan for the Task 03 triage run", "",
            "Synthetic practice data only. This applies the response playbook to the ranked candidates. Nothing was run on any system.", "",
            f"- Triage file: {triage_path.name} ({len(rows)} rows read, {len(accepted)} accepted, {len(rejected)} rejected)",
            "- Candidates by band: " + ", ".join(f"{p} {bands.get(p, 0)}" for p in PRIORITIES),
            f"- Response cards below: {len(cards)} (P1 and P2). P3 and P4 are in the table at the end.", "",
            "How to use a card: follow the priority handling in the playbook (section 4), then work through every section "
            "listed on the card. Steps are copied from the playbook and keep their numbers.", ""]
    for c in cards:
        m = matrix[c["priority"]]
        plan += [f"## Rank {c['rank']}: {c['id']} ({c['priority']}, score {c['score']}, confidence {c['confidence']})", "",
                 f"- Asset: {c['asset']} ({c['host']}). Owner: {c['owner']}, {c['owner_role']}",
                 f"- Window starting: {c['window']}",
                 f"- Respond within: {m['respond_within']}", f"- Notify: {m['notify']}",
                 f"- Escalate further if: {m['escalate_further_if']}", f"- Updates: {m['updates']}"]
        if c["notes"]:
            plan.append(f"- Handling note: {c['notes']}")
        plan.append(f"- Playbook sections to follow: {', '.join(c['sections']) or 'none'}")
        if c["uncertainty"]:
            plan.append(f"- What the triage could not tell us: {c['uncertainty']}")
        plan.append("")
        for e in c["sections"]:
            plan += [f"**{e}**", ""] + [step_line(s) for s in steps_for(rules, e)] + [""]
    rest = [c for c in accepted if c["priority"] in ("P3", "P4")]
    plan += ["## P3 and P4 candidates", ""]
    plan.append(md_table(["Rank", "Candidate", "Asset", "Band", "Respond within", "Notify"],
                         [[c["rank"], c["id"], c["asset"], c["priority"], matrix[c["priority"]]["respond_within"],
                           matrix[c["priority"]]["notify"]] for c in rest]) if rest else "None.")
    if rejected:
        plan += ["", "## Rows left out", "", "These triage rows failed a check and have no response card. See rejects.csv.", ""]
        plan += [f"- Line {r['line_number']} {r['candidate_id'] or '(no ID)'}: {r['reason']}" for r in rejected]
    plan_text = "\n".join(plan) + "\n"

    for label, text in (("response_playbook.md", playbook), ("response_plan.md", plan_text)):
        for what, rx in HYGIENE.items():
            if rx.search(text):
                fail(7, f"{label} contains {what}. This playbook must stay free of addresses, links and commands. No output written.")

    (outdir / "response_playbook.md").write_text(playbook, encoding="utf-8")
    (outdir / "response_plan.md").write_text(plan_text, encoding="utf-8")
    with (outdir / "response_plan.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["rank", "candidate_id", "priority", "score", "asset_id", "hostname", "owner_role", "owner_name",
                    "respond_within", "notify", "playbook_sections", "related_candidates", "handling_note", "data_label"])
        for c in accepted:
            m = matrix[c["priority"]]
            w.writerow([c["rank"], c["id"], c["priority"], c["score"], c["asset"], c["host"], c["owner_role"], c["owner"],
                        m["respond_within"], m["notify"], ";".join(c["sections"]), ";".join(c["related"]), c["notes"], c["label"]])
    with (outdir / "rejects.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["line_number", "candidate_id", "reason"])
        w.writerows([[r["line_number"], r["candidate_id"], r["reason"]] for r in rejected])
    summary = {"triage_file": str(triage_path), "rows_read": len(rows), "accepted": len(accepted),
               "rejected": len(rejected), "cards": len(cards), "bands": {p: bands.get(p, 0) for p in PRIORITIES},
               "sections": {c["id"]: c["sections"] for c in accepted},
               "rejected_rows": [{"line": r["line_number"], "candidate_id": r["candidate_id"], "reason": r["reason"]}
                                 for r in rejected]}
    (outdir / "run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Triage file    : {triage_path.name}")
    print(f"Rows read      : {len(rows)}")
    print(f"Accepted       : {len(accepted)}")
    print(f"Rejected       : {len(rejected)}")
    print("Bands          : " + ", ".join(f"{p} {bands.get(p, 0)}" for p in PRIORITIES))
    print(f"Response cards : {len(cards)} (P1 and P2)")
    for c in cards:
        print(f"  {c['rank']:>2}. {c['id']}  {c['priority']}  sections: {', '.join(c['sections']) or 'none'}")
    for r in rejected:
        print(f"REJECTED line {r['line_number']} {r['candidate_id']}: {r['reason']}")
    print(f"Wrote results to {outdir}")


if __name__ == "__main__":
    main()
