# Response playbook: Northwind Practice Lab (fictional)

Written for the Swynex Cyber Security Internship, Task 04. Everything here is synthetic. The lab, the people, the response times and the approval rules are invented for the exercise. This playbook has not been run on any system, and the exercise rules say it must not be.

## 1. Purpose and scope

This playbook says what to do after the triage step has ranked an incident candidate. It covers three lab assets (LAB-01, LAB-02, LAB-03) and three kinds of alert (login_failed, policy_denied, health_check). It stops at containment and escalation. Recovery, rebuilding a machine and root-cause reports are out of scope.

A candidate is one asset in one 4-hour UTC window with at least one alert, as ranked in the Task 03 triage.

## 2. Ground rules

1. Verify first, then save evidence, then change anything. Every containment step comes after at least one verify step and one preserve step.
2. Every containment step has a named approver and can be undone. If a step cannot be undone, it is not in this playbook.
3. When the data is thin, choose the reversible step and escalate for a decision. Do not guess.
4. Do not hit back at a source address or probe it. Do not touch anything outside the lab's three assets.
5. Do not delete logs, and do not restart an affected asset before its logs are copied.
6. Do not loosen a policy or silence an alert to make it go away.
7. Keep passwords, keys and personal data out of tickets, chat and notes. Refer to an account by role or a short reference.

## 3. Roles

| Role | Filled by | Does what |
|---|---|---|
| SOC Analyst | On-duty analyst (synthetic) | Runs the verify steps, saves evidence, tells the people listed for the priority band, and keeps the timeline. |
| Incident Lead | Kemi Adebayo (synthetic) | Owns the incident. Approves containment steps, decides when to escalate, and signs off the close. |
| Lab Manager | Segun Alabi (synthetic) | Receives escalations. Weighs the cost to the lab of isolating a critical asset, and is told when it happens. |

### Asset owners

| Asset | Hostname | Machine role | Owner role | Owner | Criticality |
|---|---|---|---|---|---|
| LAB-01 | lab-gw-01 | Lab gateway and VPN host | Lab Network Lead | Amara Okeke (synthetic) | high |
| LAB-02 | lab-app-01 | Practice application server | Application Owner | Tunde Bello (synthetic) | medium |
| LAB-03 | lab-ws-01 | Analyst practice workstation | Lab Desktop Support | Ngozi Eze (synthetic) | low |

If the asset owner cannot be reached within the time given in section 4, the Incident Lead can approve reversible steps alone and tells the owner as soon as they can be reached. This does not replace the Lab Manager's approval where a step names the Lab Manager. The Lab Manager is told either way.

## 4. Priority bands and response targets

The bands come from the Task 03 triage. The times are invented targets for the exercise.

### P1: Act now. High-severity alerts with supporting context.

- Respond within: 15 minutes
- Notify: The Incident Lead and the asset owner, at the same time.
- Escalate further if: Containment is not agreed within 60 minutes; a successful login after repeated failures is confirmed; a second asset shows signs of the same activity; or the asset owner cannot be reached within 30 minutes. Escalate to the Lab Manager.
- Updates: Every 30 minutes until contained.
- Close when: The cause is explained or contained, evidence is saved, and the Incident Lead has signed off.

### P2: Same-day attention.

- Respond within: 1 hour
- Notify: The asset owner. The Incident Lead is informed.
- Escalate further if: The checks point to a successful login or tampering; a related candidate is P1; or no review has started within 4 hours. Escalate to the Incident Lead, then the Lab Manager if it becomes P1.
- Updates: Every 2 hours until reviewed.
- Close when: An analyst has reviewed it, written down the reason, and told the asset owner.

### P3: Review at the next routine pass.

- Respond within: 1 working day
- Notify: The analyst on duty. The asset owner only if the review finds something.
- Escalate further if: Another alert arrives on the same asset the same day, or the review finds a change nobody can explain. Re-rank it and follow the rules for the new band.
- Updates: No updates. One review.
- Close when: It has been reviewed and noted in the log.

### P4: Log and watch.

- Respond within: Weekly review
- Notify: No one. It stays in the log.
- Escalate further if: Three or more alerts land on the same asset in one window, or any high alert arrives on that asset. Re-rank it and follow the rules for the new band.
- Updates: No updates.
- Close when: It was included in the weekly review.

## 5. Handling uncertainty

The alert data has no user names, source addresses or outcomes. The triage ranks what to look at first. It does not say what happened.

- Unknown stays unknown. Write "not known" in the notes and do not fill the gap with a guess.
- A candidate with low confidence gets its verify steps finished before any containment step.
- A high rating is the label the source gave the alert. Treat it as a reason to look, not as proof.
- A verified successful login after repeated failures raises the candidate to P1. A verified explanation, such as a planned change or a known fault, lowers it. Write down which check changed the band.
- If two checks disagree, escalate to the Incident Lead and record both.

## 6. Containment by event type

Each event type has its own steps. A candidate can have more than one event type, so follow every section that applies. Steps keep their own numbers.

Where more than one section applies, start with the section that holds the high alert. Finish the verify and preserve steps of every section before the first containment step of any section. Then ask the Incident Lead to approve all the containment steps you propose in one request, so no change is made to an asset before all of its evidence is saved.

### login_failed

What it means: A login attempt failed. The data does not say how many attempts there were, where they came from, or whether a login later worked.

When to use: Use for any candidate with a login_failed alert, at any severity.

1. **verify.** Pull the authentication log for the asset from one hour before the first alert to one hour after the last. Record how many attempts failed, which accounts were targeted, where the attempts came from, and whether a success follows any failure. Why: The alert only says a login failed. These four facts decide everything else.
2. **preserve.** Save a copy of that log extract with the time you pulled it, before anything is changed. Why: Containment changes the evidence.
3. **verify.** Check whether the targeted accounts exist, are active, and have elevated access. Why: An attack on an elevated account matters more than one on a dormant account.
4. **decide.** Decide what the pattern looks like. Many accounts from one source looks like password guessing across accounts. Many attempts on one account looks like guessing one password after another. A success after a run of failures is treated as a possible account takeover and goes to step 5 and to step 7. Why: The pattern decides which containment step, if any, is proportionate.
5. **contain.** If a success follows failures, or an elevated account was targeted, force a password reset for the affected account and end its active sessions. Approval needed: Incident Lead. Reversible: yes. Why: It limits what a stolen password can do and is easy to undo.
6. **contain.** If the attempts come from an address outside the lab's known ranges, block that address at the gateway for a fixed period with a written expiry date. Approval needed: Incident Lead and the owner of the asset the block is applied on. Reversible: yes. Why: It stops the guessing without touching the asset itself.
7. **escalate.** A confirmed success after failures raises the incident to P1 whatever band it started in. Tell the Incident Lead and the asset owner straight away. Why: The triage could not see outcomes. This is where they get checked.

### policy_denied

What it means: A security policy blocked something. The data does not say what was blocked or who tried.

When to use: Use for any candidate with a policy_denied alert, at any severity.

1. **verify.** Identify what was denied: which account or process, what it tried to reach, and which rule blocked it. Why: The alert says something was blocked. It does not say what.
2. **preserve.** Save the denial entries and note the version of the rule that fired. Why: The rule may be changed later, and the evidence should show what was in force.
3. **verify.** Check whether the same denial repeats, and whether a normal user doing normal work could have caused it, for example a new application or a recent change. Ask the asset owner. Why: Many denials are misconfiguration and not attacks.
4. **decide.** A single denial that matches a known change is a configuration issue: hand it to the asset owner and note why the security case closed. Repeated denials of unusual actions, or denials from an account with elevated access, are treated as possible probing and go to step 5 and step 6. Why: It separates routine noise from someone testing the edges.
5. **contain.** Reduce the account's access to the minimum it needs until the review is done. Do not loosen the policy to make the alerts stop. Approval needed: Incident Lead. Reversible: yes. Why: It keeps the control in place while limiting the account.
6. **escalate.** If the denied account has elevated access, or the denial is on the gateway host, tell the Incident Lead now. Why: Those cases can affect the whole lab.

### health_check

What it means: A status check reported a problem. It can be a plain fault or a sign of tampering, and the data does not say which.

When to use: Use only when a health_check alert is rated high. Low and medium health_check alerts follow the priority handling and nothing more.

1. **verify.** Ask the asset owner whether a change, patch or restart was planned for that time. Check the asset's own status and recent history. Why: Most health problems are faults or planned work.
2. **verify.** Look at the other alerts on the same asset in the same period. Failed logins or policy denials next to a health problem point away from a plain fault. Why: A lone fault and a fault inside a burst of other alerts are different situations.
3. **preserve.** Copy the logs for the asset. Do not restart it until this is done. Why: A restart can wipe the evidence.
4. **decide.** A planned change or an ordinary fault is an operations issue: hand it to the asset owner and record why the security case closed. An unexplained problem, or one that sits next to other alerts, is treated as possible tampering and goes to step 5. Why: It keeps security time for the unexplained cases.
5. **contain.** Move the asset to an isolated network segment so it keeps running but cannot reach the rest of the lab. Do not power it off. Approval needed: Incident Lead and the asset owner, plus the Lab Manager if the asset is rated high criticality. Reversible: yes. Why: Powering off loses what is in memory and the running state.
6. **escalate.** Tell the Lab Manager if the asset is rated high criticality, because isolating it changes what the lab can do. Why: The business cost of isolation is not the analyst's call.

## 7. Alerts on more than one asset

When two candidates in the same window each have a high alert, treat them as one incident until the checks show otherwise. One Incident Lead runs both. Look for something they share: the same source address, the same account, or the gateway host.

## 8. Evidence and communication

- Save log extracts, rule versions and any copies of an asset in the lab evidence folder. Name each item with the asset, the time you saved it (UTC) and who saved it.
- Send updates at the interval for the band in section 4. Each update says what is known, what is not known, what has been done, and what happens next.
- Keep one timeline for the incident, in UTC, with each action and who approved it.

## 9. Closing an incident

Close it only when the "close when" condition for its band is met. The closing note gives the cause, or says "not determined", lists what was done and what was undone, and lists anything still open. Remove every temporary block or access reduction by its expiry date, or write down why it stays.

## 10. What this playbook does not cover

- Recovery, rebuilding assets, and root-cause reports.
- Alert types other than the three above. A new alert type needs new steps before this playbook can be used for it.
- Real contact details, real tools and real network ranges. The lab is fictional, so none are given.
- Any claim that these steps work. They have not been tested on a system.
