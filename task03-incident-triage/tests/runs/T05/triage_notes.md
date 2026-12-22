# Triage notes

Synthetic practice data only. No real systems, people or customers.

- Input: synthetic_T05_tied_scores.csv (2 rows read, 2 accepted, 0 rejected)
- Candidates: 2. A candidate is one asset in one 4-hour UTC window with at least one alert.
- Priority bands: P1 0, P2 0, P3 0, P4 2
- Same groups as the Task 02 analysis: no, they differ (expected when rows were rejected)

## Start here

1. CAND-LAB-01-2026010108: LAB-01 (lab-gw-01), window starting 2026-01-01T08:00:00Z, score 3, P4, confidence low
2. CAND-LAB-01-2026010112: LAB-01 (lab-gw-01), window starting 2026-01-01T12:00:00Z, score 3, P4, confidence low

## How the ranking works

Each candidate gets points. The parts are shown for every candidate in triage_ranking.csv.

| Part | Points |
|---|---|
| Highest severity in the candidate | low 1, medium 2, high 4 |
| Extra alerts | +1 for each alert after the first, at most +2 |
| Asset criticality (from the invented register) | low 0, medium 1, high 2 |
| Any login_failed alert | +1 |
| A different asset had a high alert in the same window | +1 |

Bands: P1 is 8 or more, P2 is 6 to 7, P3 is 4 to 5, P4 is 3 or less.

Ties are broken by highest severity, then more alerts, then earlier window, then asset ID, so the same input always gives the same order.

Confidence means how sure I am that a candidate is worth analyst time, using only what is in the alert data. It is medium when the candidate has a high alert and either two sources reported it or another asset also had a high alert in the window. Otherwise it is low. It is never high, because there is nothing here to confirm what happened.

## P1 and P2 candidates

## P3 and P4 candidates

| Rank | Candidate | Asset | Window start | Score | Priority |
|---|---|---|---|---|---|
| 1 | CAND-LAB-01-2026010108 | LAB-01 | 2026-01-01T08:00:00Z | 3 | P4 |
| 2 | CAND-LAB-01-2026010112 | LAB-01 | 2026-01-01T12:00:00Z | 3 | P4 |

## What this data cannot tell us

These gaps apply to every candidate above.

- There are no user names, source addresses or outcomes in the alert data, so nothing here shows what actually happened.
- Severity is the label the source gave each alert. It was not checked independently.
- There are only 24 alerts over 24 hours and no record of what normal looks like, so there is no baseline to compare against.
- Owners, hostnames and criticality are invented for the exercise.
- Scores and cut-offs are my own choices. They rank what to look at first. They do not measure how likely an attack is.
