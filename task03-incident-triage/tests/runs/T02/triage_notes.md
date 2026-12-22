# Triage notes

Synthetic practice data only. No real systems, people or customers.

- Input: synthetic_T02_blank_asset.csv (24 rows read, 23 accepted, 1 rejected)
- Candidates: 15. A candidate is one asset in one 4-hour UTC window with at least one alert.
- Priority bands: P1 3, P2 4, P3 4, P4 4
- Same groups as the Task 02 analysis: no, they differ (expected when rows were rejected)

## Start here

1. CAND-LAB-02-2026010120: LAB-02 (lab-app-01), window starting 2026-01-01T20:00:00Z, score 9, P1, confidence medium
2. CAND-LAB-01-2026010204: LAB-01 (lab-gw-01), window starting 2026-01-02T04:00:00Z, score 8, P1, confidence medium
3. CAND-LAB-01-2026010120: LAB-01 (lab-gw-01), window starting 2026-01-01T20:00:00Z, score 8, P1, confidence medium

2 of these sit in the window starting 2026-01-01T20:00:00Z. Read them together: they share a window and each has a high alert.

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

### Rank 1: CAND-LAB-02-2026010120 (P1, score 9, confidence medium)

- Asset: LAB-02 (lab-app-01), owner Tunde Bello (synthetic), criticality medium
- Window: 2026-01-01T20:00:00Z to 2026-01-02T00:00:00Z (end not included)
- Score: severity 4 + extra alerts 2 + criticality 1 + login_failed 1 + other asset high 1 = 9
- Evidence: ALERT-0013 low policy_denied (lab-endpoint) 2026-01-01 20:00Z; ALERT-0015 low policy_denied (lab-endpoint) 2026-01-01 22:00Z; ALERT-0016 high login_failed (lab-endpoint) 2026-01-01 23:00Z
- Related (same window, also has a high alert): CAND-LAB-01-2026010120
- What we do not know: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. Only lab-endpoint reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-01 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0012 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.
- Suggested next step: Next: check authentication logs on lab-app-01 for how many attempts there were, where they came from and whether any succeeded; review what the policy denied on lab-app-01 and whether the same denial repeats.

### Rank 2: CAND-LAB-01-2026010204 (P1, score 8, confidence medium)

- Asset: LAB-01 (lab-gw-01), owner Amara Okeke (synthetic), criticality high
- Window: 2026-01-02T04:00:00Z to 2026-01-02T08:00:00Z (end not included)
- Score: severity 4 + extra alerts 1 + criticality 2 + login_failed 0 + other asset high 1 = 8
- Evidence: ALERT-0021 low policy_denied (lab-endpoint) 2026-01-02 04:00Z; ALERT-0023 high health_check (lab-gateway) 2026-01-02 06:00Z
- Related (same window, also has a high alert): CAND-LAB-02-2026010204
- What we do not know: The high rating is the source's own label and cannot be checked from this data. A high health_check may be a service or host fault and not an attack. The data does not say. LAB-02 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0020 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.
- Suggested next step: Next: review what the policy denied on lab-gw-01 and whether the same denial repeats; check whether lab-gw-01 had a service or host fault at the time.

### Rank 3: CAND-LAB-01-2026010120 (P1, score 8, confidence medium)

- Asset: LAB-01 (lab-gw-01), owner Amara Okeke (synthetic), criticality high
- Window: 2026-01-01T20:00:00Z to 2026-01-02T00:00:00Z (end not included)
- Score: severity 4 + extra alerts 0 + criticality 2 + login_failed 1 + other asset high 1 = 8
- Evidence: ALERT-0014 high login_failed (lab-gateway) 2026-01-01 21:00Z
- Related (same window, also has a high alert): CAND-LAB-02-2026010120
- What we do not know: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. Only lab-gateway reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-02 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time.
- Suggested next step: Next: check authentication logs on lab-gw-01 for how many attempts there were, where they came from and whether any succeeded.

### Rank 4: CAND-LAB-01-2026010116 (P2, score 7, confidence medium)

- Asset: LAB-01 (lab-gw-01), owner Amara Okeke (synthetic), criticality high
- Window: 2026-01-01T16:00:00Z to 2026-01-01T20:00:00Z (end not included)
- Score: severity 4 + extra alerts 1 + criticality 2 + login_failed 0 + other asset high 0 = 7
- Evidence: ALERT-0009 low health_check (lab-endpoint) 2026-01-01 16:00Z; ALERT-0011 high health_check (lab-service) 2026-01-01 18:00Z
- What we do not know: The high rating is the source's own label and cannot be checked from this data. A high health_check may be a service or host fault and not an attack. The data does not say.
- Suggested next step: Next: check whether lab-gw-01 had a service or host fault at the time.

### Rank 5: CAND-LAB-01-2026010200 (P2, score 7, confidence low)

- Asset: LAB-01 (lab-gw-01), owner Amara Okeke (synthetic), criticality high
- Window: 2026-01-02T00:00:00Z to 2026-01-02T04:00:00Z (end not included)
- Score: severity 2 + extra alerts 1 + criticality 2 + login_failed 1 + other asset high 1 = 7
- Evidence: ALERT-0017 medium login_failed (lab-gateway) 2026-01-02 00:00Z; ALERT-0020 low health_check (lab-service) 2026-01-02 03:00Z
- Related (same window, also has a high alert): CAND-LAB-03-2026010200
- What we do not know: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. LAB-03 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0021 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.
- Suggested next step: Next: check authentication logs on lab-gw-01 for how many attempts there were, where they came from and whether any succeeded.

### Rank 6: CAND-LAB-03-2026010200 (P2, score 6, confidence medium)

- Asset: LAB-03 (lab-ws-01), owner Ngozi Eze (synthetic), criticality low
- Window: 2026-01-02T00:00:00Z to 2026-01-02T04:00:00Z (end not included)
- Score: severity 4 + extra alerts 1 + criticality 0 + login_failed 1 + other asset high 0 = 6
- Evidence: ALERT-0018 high policy_denied (lab-endpoint) 2026-01-02 01:00Z; ALERT-0019 medium login_failed (lab-service) 2026-01-02 02:00Z
- What we do not know: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. The high rating is the source's own label and cannot be checked from this data.
- Suggested next step: Next: check authentication logs on lab-ws-01 for how many attempts there were, where they came from and whether any succeeded; review what the policy denied on lab-ws-01 and whether the same denial repeats.

### Rank 7: CAND-LAB-02-2026010204 (P2, score 6, confidence medium)

- Asset: LAB-02 (lab-app-01), owner Tunde Bello (synthetic), criticality medium
- Window: 2026-01-02T04:00:00Z to 2026-01-02T08:00:00Z (end not included)
- Score: severity 4 + extra alerts 0 + criticality 1 + login_failed 0 + other asset high 1 = 6
- Evidence: ALERT-0024 high policy_denied (lab-gateway) 2026-01-02 07:00Z
- Related (same window, also has a high alert): CAND-LAB-01-2026010204
- What we do not know: Only lab-gateway reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-01 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time.
- Suggested next step: Next: review what the policy denied on lab-app-01 and whether the same denial repeats.

## P3 and P4 candidates

| Rank | Candidate | Asset | Window start | Score | Priority |
|---|---|---|---|---|---|
| 8 | CAND-LAB-03-2026010112 | LAB-03 | 2026-01-01T12:00:00Z | 4 | P3 |
| 9 | CAND-LAB-01-2026010108 | LAB-01 | 2026-01-01T08:00:00Z | 4 | P3 |
| 10 | CAND-LAB-02-2026010108 | LAB-02 | 2026-01-01T08:00:00Z | 4 | P3 |
| 11 | CAND-LAB-03-2026010116 | LAB-03 | 2026-01-01T16:00:00Z | 4 | P3 |
| 12 | CAND-LAB-03-2026010108 | LAB-03 | 2026-01-01T08:00:00Z | 3 | P4 |
| 13 | CAND-LAB-03-2026010204 | LAB-03 | 2026-01-02T04:00:00Z | 3 | P4 |
| 14 | CAND-LAB-01-2026010112 | LAB-01 | 2026-01-01T12:00:00Z | 3 | P4 |
| 15 | CAND-LAB-02-2026010116 | LAB-02 | 2026-01-01T16:00:00Z | 3 | P4 |

## What this data cannot tell us

These gaps apply to every candidate above.

- There are no user names, source addresses or outcomes in the alert data, so nothing here shows what actually happened.
- Severity is the label the source gave each alert. It was not checked independently.
- There are only 24 alerts over 24 hours and no record of what normal looks like, so there is no baseline to compare against.
- Owners, hostnames and criticality are invented for the exercise.
- Scores and cut-offs are my own choices. They rank what to look at first. They do not measure how likely an attack is.

## Rows left out

These rows failed a check and are not in the ranking. See rejects.csv.

- Line 6 ALERT-0005: blank asset
