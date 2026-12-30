# Response plan for the Task 03 triage run

Synthetic practice data only. This applies the response playbook to the ranked candidates. Nothing was run on any system.

- Triage file: synthetic_T02_blank_asset.csv (16 rows read, 15 accepted, 1 rejected)
- Candidates by band: P1 3, P2 4, P3 3, P4 5
- Response cards below: 7 (P1 and P2). P3 and P4 are in the table at the end.

How to use a card: follow the priority handling in the playbook (section 4), then work through every section listed on the card. Steps are copied from the playbook and keep their numbers.

## Rank 1: CAND-LAB-02-2026010120 (P1, score 9, confidence medium)

- Asset: LAB-02 (lab-app-01). Owner: Tunde Bello (synthetic), Application Owner
- Window starting: 2026-01-01T20:00:00Z
- Respond within: 15 minutes
- Notify: The Incident Lead and the asset owner, at the same time.
- Escalate further if: Containment is not agreed within 60 minutes; a successful login after repeated failures is confirmed; a second asset shows signs of the same activity; or the asset owner cannot be reached within 30 minutes. Escalate to the Lab Manager.
- Updates: Every 30 minutes until contained.
- Handling note: Handle together with CAND-LAB-01-2026010120 (LAB-01 owner: Lab Network Lead) under one Incident Lead. Notify the owner of each asset involved. Start with login_failed, which holds the high alert. More than one section applies: finish the verify and preserve steps of every section before the first contain step of any section, then ask for approval once.
- Playbook sections to follow: login_failed, policy_denied
- What the triage could not tell us: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. Only lab-endpoint reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-01 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0012 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.

**login_failed**

1. **verify.** Pull the authentication log for the asset from one hour before the first alert to one hour after the last. Record how many attempts failed, which accounts were targeted, where the attempts came from, and whether a success follows any failure. Why: The alert only says a login failed. These four facts decide everything else.
2. **preserve.** Save a copy of that log extract with the time you pulled it, before anything is changed. Why: Containment changes the evidence.
3. **verify.** Check whether the targeted accounts exist, are active, and have elevated access. Why: An attack on an elevated account matters more than one on a dormant account.
4. **decide.** Decide what the pattern looks like. Many accounts from one source looks like password guessing across accounts. Many attempts on one account looks like guessing one password after another. A success after a run of failures is treated as a possible account takeover and goes to step 5 and to step 7. Why: The pattern decides which containment step, if any, is proportionate.
5. **contain.** If a success follows failures, or an elevated account was targeted, force a password reset for the affected account and end its active sessions. Approval needed: Incident Lead. Reversible: yes. Why: It limits what a stolen password can do and is easy to undo.
6. **contain.** If the attempts come from an address outside the lab's known ranges, block that address at the gateway for a fixed period with a written expiry date. Approval needed: Incident Lead and the owner of the asset the block is applied on. Reversible: yes. Why: It stops the guessing without touching the asset itself.
7. **escalate.** A confirmed success after failures raises the incident to P1 whatever band it started in. Tell the Incident Lead and the asset owner straight away. Why: The triage could not see outcomes. This is where they get checked.

**policy_denied**

1. **verify.** Identify what was denied: which account or process, what it tried to reach, and which rule blocked it. Why: The alert says something was blocked. It does not say what.
2. **preserve.** Save the denial entries and note the version of the rule that fired. Why: The rule may be changed later, and the evidence should show what was in force.
3. **verify.** Check whether the same denial repeats, and whether a normal user doing normal work could have caused it, for example a new application or a recent change. Ask the asset owner. Why: Many denials are misconfiguration and not attacks.
4. **decide.** A single denial that matches a known change is a configuration issue: hand it to the asset owner and note why the security case closed. Repeated denials of unusual actions, or denials from an account with elevated access, are treated as possible probing and go to step 5 and step 6. Why: It separates routine noise from someone testing the edges.
5. **contain.** Reduce the account's access to the minimum it needs until the review is done. Do not loosen the policy to make the alerts stop. Approval needed: Incident Lead. Reversible: yes. Why: It keeps the control in place while limiting the account.
6. **escalate.** If the denied account has elevated access, or the denial is on the gateway host, tell the Incident Lead now. Why: Those cases can affect the whole lab.

## Rank 2: CAND-LAB-01-2026010204 (P1, score 8, confidence medium)

- Asset: LAB-01 (lab-gw-01). Owner: Amara Okeke (synthetic), Lab Network Lead
- Window starting: 2026-01-02T04:00:00Z
- Respond within: 15 minutes
- Notify: The Incident Lead and the asset owner, at the same time.
- Escalate further if: Containment is not agreed within 60 minutes; a successful login after repeated failures is confirmed; a second asset shows signs of the same activity; or the asset owner cannot be reached within 30 minutes. Escalate to the Lab Manager.
- Updates: Every 30 minutes until contained.
- Handling note: Handle together with CAND-LAB-02-2026010204 (LAB-02 owner: Application Owner) under one Incident Lead. Notify the owner of each asset involved. Start with health_check, which holds the high alert. More than one section applies: finish the verify and preserve steps of every section before the first contain step of any section, then ask for approval once.
- Playbook sections to follow: health_check, policy_denied
- What the triage could not tell us: The high rating is the source's own label and cannot be checked from this data. A high health_check may be a service or host fault and not an attack. The data does not say. LAB-02 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0020 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.

**health_check**

1. **verify.** Ask the asset owner whether a change, patch or restart was planned for that time. Check the asset's own status and recent history. Why: Most health problems are faults or planned work.
2. **verify.** Look at the other alerts on the same asset in the same period. Failed logins or policy denials next to a health problem point away from a plain fault. Why: A lone fault and a fault inside a burst of other alerts are different situations.
3. **preserve.** Copy the logs for the asset. Do not restart it until this is done. Why: A restart can wipe the evidence.
4. **decide.** A planned change or an ordinary fault is an operations issue: hand it to the asset owner and record why the security case closed. An unexplained problem, or one that sits next to other alerts, is treated as possible tampering and goes to step 5. Why: It keeps security time for the unexplained cases.
5. **contain.** Move the asset to an isolated network segment so it keeps running but cannot reach the rest of the lab. Do not power it off. Approval needed: Incident Lead and the asset owner, plus the Lab Manager if the asset is rated high criticality. Reversible: yes. Why: Powering off loses what is in memory and the running state.
6. **escalate.** Tell the Lab Manager if the asset is rated high criticality, because isolating it changes what the lab can do. Why: The business cost of isolation is not the analyst's call.

**policy_denied**

1. **verify.** Identify what was denied: which account or process, what it tried to reach, and which rule blocked it. Why: The alert says something was blocked. It does not say what.
2. **preserve.** Save the denial entries and note the version of the rule that fired. Why: The rule may be changed later, and the evidence should show what was in force.
3. **verify.** Check whether the same denial repeats, and whether a normal user doing normal work could have caused it, for example a new application or a recent change. Ask the asset owner. Why: Many denials are misconfiguration and not attacks.
4. **decide.** A single denial that matches a known change is a configuration issue: hand it to the asset owner and note why the security case closed. Repeated denials of unusual actions, or denials from an account with elevated access, are treated as possible probing and go to step 5 and step 6. Why: It separates routine noise from someone testing the edges.
5. **contain.** Reduce the account's access to the minimum it needs until the review is done. Do not loosen the policy to make the alerts stop. Approval needed: Incident Lead. Reversible: yes. Why: It keeps the control in place while limiting the account.
6. **escalate.** If the denied account has elevated access, or the denial is on the gateway host, tell the Incident Lead now. Why: Those cases can affect the whole lab.

## Rank 3: CAND-LAB-01-2026010120 (P1, score 8, confidence medium)

- Asset: LAB-01 (lab-gw-01). Owner: Amara Okeke (synthetic), Lab Network Lead
- Window starting: 2026-01-01T20:00:00Z
- Respond within: 15 minutes
- Notify: The Incident Lead and the asset owner, at the same time.
- Escalate further if: Containment is not agreed within 60 minutes; a successful login after repeated failures is confirmed; a second asset shows signs of the same activity; or the asset owner cannot be reached within 30 minutes. Escalate to the Lab Manager.
- Updates: Every 30 minutes until contained.
- Handling note: Handle together with CAND-LAB-02-2026010120 (LAB-02 owner: Application Owner) under one Incident Lead. Notify the owner of each asset involved.
- Playbook sections to follow: login_failed
- What the triage could not tell us: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. Only lab-gateway reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-02 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time.

**login_failed**

1. **verify.** Pull the authentication log for the asset from one hour before the first alert to one hour after the last. Record how many attempts failed, which accounts were targeted, where the attempts came from, and whether a success follows any failure. Why: The alert only says a login failed. These four facts decide everything else.
2. **preserve.** Save a copy of that log extract with the time you pulled it, before anything is changed. Why: Containment changes the evidence.
3. **verify.** Check whether the targeted accounts exist, are active, and have elevated access. Why: An attack on an elevated account matters more than one on a dormant account.
4. **decide.** Decide what the pattern looks like. Many accounts from one source looks like password guessing across accounts. Many attempts on one account looks like guessing one password after another. A success after a run of failures is treated as a possible account takeover and goes to step 5 and to step 7. Why: The pattern decides which containment step, if any, is proportionate.
5. **contain.** If a success follows failures, or an elevated account was targeted, force a password reset for the affected account and end its active sessions. Approval needed: Incident Lead. Reversible: yes. Why: It limits what a stolen password can do and is easy to undo.
6. **contain.** If the attempts come from an address outside the lab's known ranges, block that address at the gateway for a fixed period with a written expiry date. Approval needed: Incident Lead and the owner of the asset the block is applied on. Reversible: yes. Why: It stops the guessing without touching the asset itself.
7. **escalate.** A confirmed success after failures raises the incident to P1 whatever band it started in. Tell the Incident Lead and the asset owner straight away. Why: The triage could not see outcomes. This is where they get checked.

## Rank 4: CAND-LAB-01-2026010116 (P2, score 7, confidence medium)

- Asset: LAB-01 (lab-gw-01). Owner: Amara Okeke (synthetic), Lab Network Lead
- Window starting: 2026-01-01T16:00:00Z
- Respond within: 1 hour
- Notify: The asset owner. The Incident Lead is informed.
- Escalate further if: The checks point to a successful login or tampering; a related candidate is P1; or no review has started within 4 hours. Escalate to the Incident Lead, then the Lab Manager if it becomes P1.
- Updates: Every 2 hours until reviewed.
- Playbook sections to follow: health_check
- What the triage could not tell us: The high rating is the source's own label and cannot be checked from this data. A high health_check may be a service or host fault and not an attack. The data does not say.

**health_check**

1. **verify.** Ask the asset owner whether a change, patch or restart was planned for that time. Check the asset's own status and recent history. Why: Most health problems are faults or planned work.
2. **verify.** Look at the other alerts on the same asset in the same period. Failed logins or policy denials next to a health problem point away from a plain fault. Why: A lone fault and a fault inside a burst of other alerts are different situations.
3. **preserve.** Copy the logs for the asset. Do not restart it until this is done. Why: A restart can wipe the evidence.
4. **decide.** A planned change or an ordinary fault is an operations issue: hand it to the asset owner and record why the security case closed. An unexplained problem, or one that sits next to other alerts, is treated as possible tampering and goes to step 5. Why: It keeps security time for the unexplained cases.
5. **contain.** Move the asset to an isolated network segment so it keeps running but cannot reach the rest of the lab. Do not power it off. Approval needed: Incident Lead and the asset owner, plus the Lab Manager if the asset is rated high criticality. Reversible: yes. Why: Powering off loses what is in memory and the running state.
6. **escalate.** Tell the Lab Manager if the asset is rated high criticality, because isolating it changes what the lab can do. Why: The business cost of isolation is not the analyst's call.

## Rank 5: CAND-LAB-01-2026010200 (P2, score 7, confidence low)

- Asset: LAB-01 (lab-gw-01). Owner: Amara Okeke (synthetic), Lab Network Lead
- Window starting: 2026-01-02T00:00:00Z
- Respond within: 1 hour
- Notify: The asset owner. The Incident Lead is informed.
- Escalate further if: The checks point to a successful login or tampering; a related candidate is P1; or no review has started within 4 hours. Escalate to the Incident Lead, then the Lab Manager if it becomes P1.
- Updates: Every 2 hours until reviewed.
- Handling note: Handle together with CAND-LAB-03-2026010200 (LAB-03 owner: Lab Desktop Support) under one Incident Lead. Notify the owner of each asset involved. Low confidence in the triage: finish the verify steps before any containment step.
- Playbook sections to follow: login_failed
- What the triage could not tell us: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. LAB-03 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time. ALERT-0021 on the same asset is within an hour across the window edge, so related activity may be split between two candidates.

**login_failed**

1. **verify.** Pull the authentication log for the asset from one hour before the first alert to one hour after the last. Record how many attempts failed, which accounts were targeted, where the attempts came from, and whether a success follows any failure. Why: The alert only says a login failed. These four facts decide everything else.
2. **preserve.** Save a copy of that log extract with the time you pulled it, before anything is changed. Why: Containment changes the evidence.
3. **verify.** Check whether the targeted accounts exist, are active, and have elevated access. Why: An attack on an elevated account matters more than one on a dormant account.
4. **decide.** Decide what the pattern looks like. Many accounts from one source looks like password guessing across accounts. Many attempts on one account looks like guessing one password after another. A success after a run of failures is treated as a possible account takeover and goes to step 5 and to step 7. Why: The pattern decides which containment step, if any, is proportionate.
5. **contain.** If a success follows failures, or an elevated account was targeted, force a password reset for the affected account and end its active sessions. Approval needed: Incident Lead. Reversible: yes. Why: It limits what a stolen password can do and is easy to undo.
6. **contain.** If the attempts come from an address outside the lab's known ranges, block that address at the gateway for a fixed period with a written expiry date. Approval needed: Incident Lead and the owner of the asset the block is applied on. Reversible: yes. Why: It stops the guessing without touching the asset itself.
7. **escalate.** A confirmed success after failures raises the incident to P1 whatever band it started in. Tell the Incident Lead and the asset owner straight away. Why: The triage could not see outcomes. This is where they get checked.

## Rank 6: CAND-LAB-03-2026010200 (P2, score 6, confidence medium)

- Asset: LAB-03 (lab-ws-01). Owner: Ngozi Eze (synthetic), Lab Desktop Support
- Window starting: 2026-01-02T00:00:00Z
- Respond within: 1 hour
- Notify: The asset owner. The Incident Lead is informed.
- Escalate further if: The checks point to a successful login or tampering; a related candidate is P1; or no review has started within 4 hours. Escalate to the Incident Lead, then the Lab Manager if it becomes P1.
- Updates: Every 2 hours until reviewed.
- Handling note: Start with policy_denied, which holds the high alert. More than one section applies: finish the verify and preserve steps of every section before the first contain step of any section, then ask for approval once.
- Playbook sections to follow: policy_denied, login_failed
- What the triage could not tell us: login_failed alerts do not show how many attempts there were, where they came from, or whether a login later succeeded. The high rating is the source's own label and cannot be checked from this data.

**policy_denied**

1. **verify.** Identify what was denied: which account or process, what it tried to reach, and which rule blocked it. Why: The alert says something was blocked. It does not say what.
2. **preserve.** Save the denial entries and note the version of the rule that fired. Why: The rule may be changed later, and the evidence should show what was in force.
3. **verify.** Check whether the same denial repeats, and whether a normal user doing normal work could have caused it, for example a new application or a recent change. Ask the asset owner. Why: Many denials are misconfiguration and not attacks.
4. **decide.** A single denial that matches a known change is a configuration issue: hand it to the asset owner and note why the security case closed. Repeated denials of unusual actions, or denials from an account with elevated access, are treated as possible probing and go to step 5 and step 6. Why: It separates routine noise from someone testing the edges.
5. **contain.** Reduce the account's access to the minimum it needs until the review is done. Do not loosen the policy to make the alerts stop. Approval needed: Incident Lead. Reversible: yes. Why: It keeps the control in place while limiting the account.
6. **escalate.** If the denied account has elevated access, or the denial is on the gateway host, tell the Incident Lead now. Why: Those cases can affect the whole lab.

**login_failed**

1. **verify.** Pull the authentication log for the asset from one hour before the first alert to one hour after the last. Record how many attempts failed, which accounts were targeted, where the attempts came from, and whether a success follows any failure. Why: The alert only says a login failed. These four facts decide everything else.
2. **preserve.** Save a copy of that log extract with the time you pulled it, before anything is changed. Why: Containment changes the evidence.
3. **verify.** Check whether the targeted accounts exist, are active, and have elevated access. Why: An attack on an elevated account matters more than one on a dormant account.
4. **decide.** Decide what the pattern looks like. Many accounts from one source looks like password guessing across accounts. Many attempts on one account looks like guessing one password after another. A success after a run of failures is treated as a possible account takeover and goes to step 5 and to step 7. Why: The pattern decides which containment step, if any, is proportionate.
5. **contain.** If a success follows failures, or an elevated account was targeted, force a password reset for the affected account and end its active sessions. Approval needed: Incident Lead. Reversible: yes. Why: It limits what a stolen password can do and is easy to undo.
6. **contain.** If the attempts come from an address outside the lab's known ranges, block that address at the gateway for a fixed period with a written expiry date. Approval needed: Incident Lead and the owner of the asset the block is applied on. Reversible: yes. Why: It stops the guessing without touching the asset itself.
7. **escalate.** A confirmed success after failures raises the incident to P1 whatever band it started in. Tell the Incident Lead and the asset owner straight away. Why: The triage could not see outcomes. This is where they get checked.

## Rank 7: CAND-LAB-02-2026010204 (P2, score 6, confidence medium)

- Asset: LAB-02 (lab-app-01). Owner: Tunde Bello (synthetic), Application Owner
- Window starting: 2026-01-02T04:00:00Z
- Respond within: 1 hour
- Notify: The asset owner. The Incident Lead is informed.
- Escalate further if: The checks point to a successful login or tampering; a related candidate is P1; or no review has started within 4 hours. Escalate to the Incident Lead, then the Lab Manager if it becomes P1.
- Updates: Every 2 hours until reviewed.
- Handling note: Handle together with CAND-LAB-01-2026010204 (LAB-01 owner: Lab Network Lead) under one Incident Lead. Notify the owner of each asset involved.
- Playbook sections to follow: policy_denied
- What the triage could not tell us: Only lab-gateway reported this, so no other source backs it up. The high rating is the source's own label and cannot be checked from this data. LAB-01 also had a high alert in the same window. The data cannot show whether the two are linked or just close in time.

**policy_denied**

1. **verify.** Identify what was denied: which account or process, what it tried to reach, and which rule blocked it. Why: The alert says something was blocked. It does not say what.
2. **preserve.** Save the denial entries and note the version of the rule that fired. Why: The rule may be changed later, and the evidence should show what was in force.
3. **verify.** Check whether the same denial repeats, and whether a normal user doing normal work could have caused it, for example a new application or a recent change. Ask the asset owner. Why: Many denials are misconfiguration and not attacks.
4. **decide.** A single denial that matches a known change is a configuration issue: hand it to the asset owner and note why the security case closed. Repeated denials of unusual actions, or denials from an account with elevated access, are treated as possible probing and go to step 5 and step 6. Why: It separates routine noise from someone testing the edges.
5. **contain.** Reduce the account's access to the minimum it needs until the review is done. Do not loosen the policy to make the alerts stop. Approval needed: Incident Lead. Reversible: yes. Why: It keeps the control in place while limiting the account.
6. **escalate.** If the denied account has elevated access, or the denial is on the gateway host, tell the Incident Lead now. Why: Those cases can affect the whole lab.

## P3 and P4 candidates

| Rank | Candidate | Asset | Band | Respond within | Notify |
|---|---|---|---|---|---|
| 9 | CAND-LAB-01-2026010108 | LAB-01 | P3 | 1 working day | The analyst on duty. The asset owner only if the review finds something. |
| 10 | CAND-LAB-02-2026010108 | LAB-02 | P3 | 1 working day | The analyst on duty. The asset owner only if the review finds something. |
| 11 | CAND-LAB-03-2026010116 | LAB-03 | P3 | 1 working day | The analyst on duty. The asset owner only if the review finds something. |
| 12 | CAND-LAB-03-2026010108 | LAB-03 | P4 | Weekly review | No one. It stays in the log. |
| 13 | CAND-LAB-03-2026010204 | LAB-03 | P4 | Weekly review | No one. It stays in the log. |
| 14 | CAND-LAB-01-2026010112 | LAB-01 | P4 | Weekly review | No one. It stays in the log. |
| 15 | CAND-LAB-02-2026010116 | LAB-02 | P4 | Weekly review | No one. It stays in the log. |
| 16 | CAND-LAB-02-2026010112 | LAB-02 | P4 | Weekly review | No one. It stays in the log. |

## Rows left out

These triage rows failed a check and have no response card. See rejects.csv.

- Line 9 CAND-LAB-03-2026010112: blank asset_id
