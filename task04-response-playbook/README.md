# Task 04: Write response playbook

Swynex Cyber Security Internship, Curriculum V2.
All data in this project is synthetic or fictional. No real systems, people, credentials or client records are used.

## What this project does

Task 03 ranked what to look at first. This task says **what to do about it**: how to contain a problem, who has to approve each step, and when to escalate.

The brief says to write the playbook **without live testing**. So nothing here is run against any system. The program only reads CSV files and writes text. The playbook is written as decisions, checks and approvals, with no commands, addresses or links in it.

The deliverable is `output/response_playbook.md`. A second document, `output/response_plan.md`, applies the playbook to the 16 candidates from Task 03 and gives each P1 and P2 candidate a response card.

## Files and workflow

```
input/practice-data.csv                 original, untouched (24 alerts)
input/data-dictionary.csv               original, untouched
input/validation-template.csv           original, untouched
input/baseline/lab-register.csv         copy of the Task 01 synthetic asset owner table
input/baseline/triage_ranking.csv       copy of the Task 03 deliverable (see FROM-PREVIOUS-TASKS.txt)
input/playbook_source/                  the playbook, written as data and prose:
    roles.csv                             who does what
    escalation_matrix.csv                 what each priority band means for response and escalation
    events.csv                            the alert types covered and when each section applies
    containment_steps.csv                 the steps for each alert type, with approvers
    playbook_template.md                  the prose around the tables
        |
        v   python3 build_playbook.py
        |
output/response_playbook.md             THE DELIVERABLE: the playbook
output/response_plan.md                 the playbook applied to the Task 03 run (response cards)
output/response_plan.csv                one row per triage candidate
output/rejects.csv                      triage rows that failed a check (empty on the real data)
output/run-summary.json, run.log        counts and console output

tabletop/tabletop_walkthrough.md        paper walkthrough of the top candidate, with the gaps it found
make_synthetic_inputs.py -> tests/inputs/   five altered triage files and three altered rule sets
run_tests.py             -> validation/validation-results.csv, tests/evidence/*.log, tests/runs/*
```

## How to reproduce

Needs Python 3.8 or newer. No packages to install. On Windows use `python` or `py` instead of `python3`.

```
python3 build_playbook.py          # builds the playbook and the response plan
python3 make_synthetic_inputs.py   # recreates the synthetic test files
python3 run_tests.py               # runs all 9 tests and rewrites validation/validation-results.csv
```

## What the playbook contains

Ten sections: purpose and scope, ground rules, roles and asset owners, priority bands with response targets, handling uncertainty, containment steps for each alert type, alerts on more than one asset, evidence and communication, closing an incident, and what it does not cover.

The ground rules that shape everything else:
1. Verify first, then save evidence, then change anything.
2. Every containment step has a named approver and can be undone.
3. When the data is thin, pick the reversible step and escalate. Do not guess.
4. No hitting back at a source, no touching anything outside the three lab assets, no deleting logs, no loosening a policy to silence an alert.

Containment steps exist for `login_failed`, `policy_denied`, and `health_check` (only when the alert is rated high). A `login_failed` section has 7 steps, `policy_denied` 6, `health_check` 6. Four of those steps are containment steps. Each one names its approver and says it is reversible.

## Safety checks the program enforces

Before it writes anything, the program checks the playbook rules against these written constraints. If any fails, it stops with exit code 6 and writes nothing.

| Rule | Why |
|---|---|
| Every band P1 to P4 has exactly one escalation entry | A band with no entry leaves a responder with no instruction |
| Every alert type has steps, numbered 1 to n with no gaps, and an escalate step | A section with holes cannot be followed |
| Every contain step names an approver and is reversible | No unapproved or irreversible change |
| Every contain step comes after at least one verify step and one preserve step | Evidence is saved before anything is changed |
| Roles for SOC Analyst, Incident Lead and Lab Manager exist | Someone must own each decision |

After rendering, it also refuses to write a playbook or plan that contains an IP address, a web link, an email address or a code block or command (exit code 7). That is how "without live testing" is enforced in the files: there is nothing in them that could be pasted into a system.

## Result on the real triage data

16 triage rows read, 16 accepted, 0 rejected. 7 response cards (P1 and P2), and 9 P3 and P4 candidates in a table.

| Rank | Candidate | Band | Sections, in the order to follow | Owner to notify |
|---|---|---|---|---|
| 1 | LAB-02, 20:00 window (1 Jan) | P1 | login_failed, policy_denied | Application Owner, plus the LAB-01 owner |
| 2 | LAB-01, 04:00 window (2 Jan) | P1 | health_check, policy_denied | Lab Network Lead, plus the LAB-02 owner |
| 3 | LAB-01, 20:00 window (1 Jan) | P1 | login_failed | Lab Network Lead, plus the LAB-02 owner |
| 4 | LAB-01, 16:00 window (1 Jan) | P2 | health_check | Lab Network Lead |
| 5 | LAB-01, 00:00 window (2 Jan) | P2 | login_failed | Lab Network Lead, plus the LAB-03 owner |
| 6 | LAB-03, 00:00 window (2 Jan) | P2 | policy_denied, login_failed | Lab Desktop Support |
| 7 | LAB-02, 04:00 window (2 Jan) | P2 | policy_denied | Application Owner, plus the LAB-01 owner |

Each card also carries the uncertainty notes from Task 03, so a responder sees what the triage could not tell them.

## Tabletop walkthrough (the stand-in for live testing)

I walked the top candidate through the playbook on paper (`tabletop/tabletop_walkthrough.md`). It was one person reading generated cards, with some invented facts added to push past what the alert data shows. It found **five real gaps**, and I fixed all five:

1. The cards listed sections in a fixed order, so rank 2 sent a responder to the low-severity steps before the high one. Sections with the high alert now come first.
2. Following one section to the end could put a containment step before the next section's evidence was saved. The playbook now says to finish all verify and preserve steps first, then ask for approval once.
3. If the asset owner could not be reached, steps needing their approval were stuck. The Incident Lead can now approve reversible steps alone.
4. A card for a related candidate did not say to notify the other asset's owner. It does now.
5. The address block said "the asset owner", but the block is applied on the gateway, not the asset that raised the alert. It now names the owner of the asset the change is applied on.

Gaps I did **not** fix are listed in the walkthrough, including that "the lab's known ranges" is undefined and that no step says which tool to use.

## Validation summary

Full detail is in `validation/validation-results.csv`. Logs are in `tests/evidence/`.

Expected results are written into `run_tests.py` before each run, from my own reading of the Task 03 evidence and the rules files. Observed results come from the files the program produced, and pass or fail is computed by comparing the two.

| Test | Case | Result |
|---|---|---|
| T01 | Normal input | PASS: 16 accepted, 7 cards with the expected sections in the expected order, correct owner role and response time on all 16 rows, all contain steps show an approver, no address, link or command in either document |
| T02 | Missing value (blank asset_id) | PASS: row rejected and not filled in, 15 accepted |
| T03 | Constraint violation (priority `P9`) | PASS: row rejected, that P2 candidate loses its card, 6 cards |
| T04 | Empty triage file (header only) | PASS: exit code 3, no output written |
| T05 | Alert type the playbook does not cover (`file_deleted`) | PASS: row rejected with the reason, 6 cards |
| T06 | Rules: P3 has no escalation entry | PASS: exit code 6, no output written |
| T07 | Rules: a contain step with no approver | PASS: exit code 6, names login_failed step 5 |
| T08 | Rules: containment before evidence is saved | PASS: exit code 6, names the step |
| T09 | Same triage rows in reverse order | PASS: the plan CSV is identical to T01, and the plan document is identical apart from the line naming the input file |

T01 to T03 are the three cases the template asked for. T04 to T09 are extra.

**Two of my own test expectations were wrong on the first run, and the program was right both times.** I had counted 5 contain steps and there are 4. And I expected the plan document to match T01 exactly, but it names its input file on one line, which is meant to differ. I corrected the tests and reran everything. I am noting it because the checklist says not to mark a test as passed without evidence, and these two were marked as failures at first.

## Assumptions

- A candidate is one asset in one 4-hour UTC window, as in Tasks 02 and 03.
- The Task 03 triage file and the Task 01 register are the correct baseline.
- The only alert types are the three in the practice data. A new type needs new steps before the playbook applies to it.
- Response times, approval rules, role names and contacts are all invented for the exercise.

## Limitations

- **The tests prove consistency, not that the playbook works.** They check that the playbook is complete, follows its own safety rules, and matches the Task 03 output. They cannot show that these steps would contain a real incident.
- **Nothing here was tested on a system.** That is what the brief requires, and it also means every claim about what a step does is untested.
- **The walkthrough was done by the person who wrote the playbook, alone, with no clock.** A second reader would find more gaps, and it says nothing about whether the response times are realistic.
- **The times and approvers are invented.** A real lab would set them from its own size and staffing.
- **No tool-specific instructions.** The playbook says what to decide and who approves it, not how to reset a password, block an address or isolate a host.
- **"The lab's known ranges" is not defined**, because the lab is fictional and the playbook carries no addresses.
- **Section order depends on the severity label** the source gave each alert, which was not checked.
- **Some code paths are untested.** A wrong triage header (exit 4), a wrong `applies_when` value, and the address, link and command scan failing (exit 7) have no test. The scan itself passes on the real output.
- **Generic to a three-machine fictional lab.** It is not a template for a real organisation.

## Hygiene check

No passwords, keys, real people or customer data are in any file. Synthetic values are labelled (`(synthetic)`, `(fictional)`, or a `synthetic_` file name prefix). The playbook and plan contain no IP addresses, links, email addresses or commands.
