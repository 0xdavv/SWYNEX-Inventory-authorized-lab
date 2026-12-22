# Task 03: Triage simulated incident

Swynex Cyber Security Internship, Curriculum V2.
All data in this project is synthetic or fictional. No real systems, people, credentials or client records are used.

## What this project does

Task 02 grouped the alerts. This task decides **what to look at first, and how sure we are**.

The alert file has alerts, not incidents, so I had to define an incident. An **incident candidate** is one asset in one 4-hour UTC window with at least one alert. These are the same 16 groups as the Task 02 analysis. Each candidate gets a score built from small written-down parts, a priority band (P1 to P4), a confidence level, the alerts that support it, a list of what we do not know, and a suggested next step.

The main deliverable is `output/triage_notes.md`.

## Files and workflow

```
input/practice-data.csv              original, untouched (24 alerts)
input/data-dictionary.csv            original, untouched
input/validation-template.csv        original, untouched
input/baseline/lab-register.csv      copy of the Task 01 synthetic asset owner table
input/baseline/task02-alert_analysis.csv  copy of the Task 02 deliverable (see FROM-PREVIOUS-TASKS.txt)
        |
        v   python3 triage_incidents.py
        |
output/triage_notes.md               THE DELIVERABLE: written triage notes
output/triage_ranking.csv            all 16 candidates with score parts, evidence, uncertainty, next step
output/rejects.csv                   rows that failed a check (empty on the real data)
output/run-summary.json              counts for the run
output/run.log                       console output of the run

make_synthetic_inputs.py -> tests/inputs/   five synthetic test files
run_tests.py             -> validation/validation-results.csv, tests/evidence/*.log, tests/runs/*
tests/independent_check.py   works out the expected ranking separately from the main program
tests/sensitivity_check.py   shows how much the ranking depends on the invented criticality
```

## How to reproduce

Needs Python 3.8 or newer. No packages to install.

```
python3 triage_incidents.py          # builds the triage from the original input
python3 make_synthetic_inputs.py     # recreates the synthetic test files
python3 run_tests.py                 # runs all 6 tests and rewrites validation/validation-results.csv
python3 tests/sensitivity_check.py   # optional: how much does the ranking depend on asset criticality
```

On Windows use `python` or `py` instead of `python3`.

## The scoring rules (my own judgement)

| Part | Points |
|---|---|
| Highest severity in the candidate | low 1, medium 2, high 4 |
| Extra alerts | +1 for each alert after the first, at most +2 |
| Asset criticality (from the invented register) | low 0, medium 1, high 2 |
| Any login_failed alert in the candidate | +1 |
| A different asset had a high alert in the same window | +1 |

**Bands:** P1 is 8 or more, P2 is 6 to 7, P3 is 4 to 5, P4 is 3 or less.

**Ties** are broken by highest severity, then more alerts, then earlier window, then asset ID, so the same input always gives the same order.

**Confidence** is how sure I am that a candidate is worth analyst time, using only the alert data. It is *medium* when the candidate has a high alert and either two sources reported it or another asset also had a high alert in the window. Otherwise it is *low*. It is never *high*, because nothing in this data confirms what happened.

None of these weights come from a standard. They are my choices, written down so a reviewer can argue with them.

## Result on the real data

24 rows read, 24 accepted, 0 rejected. 16 candidates: P1 3, P2 4, P3 4, P4 5. The groups match the Task 02 analysis exactly.

| Rank | Candidate | Priority | Score | Confidence | Main reason |
|---|---|---|---|---|---|
| 1 | LAB-02, 20:00 window (1 Jan) | P1 | 9 | medium | 3 alerts including a high login_failed (ALERT-0016); LAB-01 also had a high in this window |
| 2 | LAB-01, 04:00 window (2 Jan) | P1 | 8 | medium | high health_check (ALERT-0023) on the gateway host; LAB-02 had a high in this window |
| 3 | LAB-01, 20:00 window (1 Jan) | P1 | 8 | medium | high login_failed (ALERT-0014); LAB-02 had a high in this window |
| 4 | LAB-01, 16:00 window (1 Jan) | P2 | 7 | medium | high health_check (ALERT-0011) |
| 5 | LAB-01, 00:00 window (2 Jan) | P2 | 7 | low | medium login_failed, no high alert (see limitations) |
| 6 | LAB-03, 00:00 window (2 Jan) | P2 | 6 | medium | high policy_denied (ALERT-0018) plus a medium login_failed |
| 7 | LAB-02, 04:00 window (2 Jan) | P2 | 6 | medium | high policy_denied (ALERT-0024) |

Ranks 8 to 16 are P3 and P4 and are listed in the notes.

**What I would do first:** read ranks 1 and 3 together. Both are in the 20:00 window on 1 Jan, each has a high `login_failed` on a different machine, and the alerts are about two hours apart. The data cannot say whether that is one actor moving between machines or two unrelated events. It is the strongest reason in this file to check authentication logs on both hosts.

## How uncertainty is documented

Every candidate carries its own list of specific doubts in `triage_ranking.csv` and in the notes, built from rules. For example:
- `login_failed` gives no attempt count, no source address and no outcome.
- A single-source candidate has no second source backing it up.
- A "high" rating is the source's own label.
- A high `health_check` may be a service fault and not an attack.
- A high alert on another asset in the same window may be linked or may be coincidence.
- An alert on the same asset within an hour across a window edge means related activity may be split between two candidates. This applies to the top-ranked candidate: ALERT-0012 sits about an hour before it.

The notes also list five gaps that apply to every candidate.

## Sensitivity to the invented criticality

The asset criticality (LAB-01 high, LAB-02 medium, LAB-03 low) was invented in Task 01, and it adds up to 2 points to every candidate on an asset. I re-ranked the same data under three other settings (`tests/sensitivity_check.py`, log in `tests/evidence/sensitivity.log`):

| Setting | P1 candidates | Top 3 same as real run? |
|---|---|---|
| Real run | 3 | n/a |
| All assets equal | 1 | no |
| Criticality ignored | 1 | no |
| LAB-03 most critical | 2 | no |

**The #1 candidate (LAB-02, 20:00 window) stays #1 in every setting. Ranks 2 and 3 do not.** With equal or ignored criticality, only one candidate stays in P1. So the claim I can defend is "start with LAB-02 at 20:00 and look at LAB-01 in the same window". The exact order of ranks 2 to 7 depends on criticality values that I made up.

## Validation summary

Full detail is in `validation/validation-results.csv`. Logs are in `tests/evidence/`.

The expected rankings in `run_tests.py` were copied from `tests/independent_check.py` before the main program was run. That script does not import the main program. Observed results are read from the files the program produced, and pass or fail is computed by comparing the two. Both scripts were written by me, so they share my reading of the rules. They check that the program does what the rules say, not that the rules are right.

| Test | Case | Result |
|---|---|---|
| T01 | Normal input | PASS: 24 accepted, 16 candidates in the expected order with expected scores and bands, reconciles with Task 02, edge-of-window notes present |
| T02 | Missing value (ALERT-0005 asset blank) | PASS: row rejected and not filled in, 15 candidates, reconciliation reports the difference |
| T03 | Constraint violation (ALERT-0011 severity `critical`) | PASS: row rejected. The ranking of other candidates also moves (LAB-02 16:00 falls to 2 and LAB-03 16:00 to 3) because the 16:00 window lost its only high alert |
| T04 | Empty input (header only) | PASS: exit code 3, no output written |
| T05 | Two candidates with tied scores | PASS: earlier window ranks first even though it is listed second in the file with the higher alert ID |
| T06 | Same alerts in reverse order | PASS: `triage_ranking.csv` identical to T01 |

T01 to T03 are the three cases the template asked for. T04 to T06 are extra. Every run also checks that each candidate has evidence, an uncertainty note and a next step, that confidence is only low or medium, and that every P1 and P2 candidate appears in the notes.

## Assumptions

- A 4-hour UTC window defines a candidate (same as Task 02).
- The three registered assets are the whole lab, and all timestamps are UTC.
- Allowed values for event, severity and source are the ones seen in the practice file.
- The `asset` value on each row is trusted as the machine the alert is about.
- The Task 01 register and the Task 02 analysis are the correct baseline.

## Limitations

- **The scores are my judgement.** No standard supports these weights or the P1 to P4 cut-offs. The scores rank what to look at first. They do not measure the chance of an attack.
- **The order below rank 1 depends on invented criticality.** See the sensitivity section.
- **One P2 candidate has no high alert.** Rank 5 (LAB-01, 00:00 window) reached P2 on a medium `login_failed`, a high-criticality asset, two alerts, and a high alert on another asset. I left it as the rules produced it, and its confidence is low. An analyst could reasonably rank it below rank 6.
- **No ground truth.** Nothing in the data says which candidates were real incidents, so I cannot measure whether the ranking is right.
- **The data is thin.** No user names, source addresses or outcomes. 24 alerts over 24 hours, regular and hourly. Nothing here shows a real pattern.
- **Fixed windows split activity at the edges.** The notes flag the cases I found, but I did not build sliding windows.
- **Untested code paths.** Duplicate alert IDs, bad timestamp formats, wrong column counts and an invalid register value exist in the code but have no test. The boundary notes are tested for three candidates only.
- **The tests share my reading of the rules** (see Validation summary).
- **Owners, hostnames and criticality are invented** and labelled synthetic.

## Hygiene check

No passwords, keys, real people or customer data are in any file. Synthetic values are labelled (`(synthetic)`, `(fictional)`, or a `synthetic_` file name prefix).
