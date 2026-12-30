# Tabletop walkthrough (paper exercise)

Synthetic practice data only. This is a paper exercise. Nothing was run, blocked, reset or isolated on any system, which is what the task requires.

**How it was done:** one person (me) read the generated response card and walked the top candidate through it, step by step, writing down what the playbook told me to do and where it left me stuck. There was no team, no clock and no real logs. A real tabletop would use several people and timing, so this is a weaker version of one.

**Facts marked INVENTED** were made up to push the walkthrough past what the alert data shows. The alert data has no account names, addresses or outcomes. No real addresses or names are used.

## The case

Rank 1 from the Task 03 triage: CAND-LAB-02-2026010120 (P1, score 9, confidence medium). Asset LAB-02 (lab-app-01), window starting 2026-01-01T20:00:00Z. Alerts: ALERT-0013 and ALERT-0015 (low policy_denied) and ALERT-0016 (high login_failed). The triage also ties it to CAND-LAB-01-2026010120 (a high login_failed on the gateway host, ALERT-0014).

## Walk

| Step | What the playbook says | What I did on paper | Result |
|---|---|---|---|
| Alert lands | P1: respond within 15 minutes, notify the Incident Lead and the asset owner together. The card also says to handle it with the LAB-01 candidate and notify that owner. | List who to call: Incident Lead, Application Owner (LAB-02), Lab Network Lead (LAB-01). | Clear. Three people, one incident. |
| Where to start | The card says start with login_failed because it holds the high alert. | Open the login_failed steps first. | Clear. |
| login_failed 1 and 2 | Pull the auth log from one hour before the first alert to one hour after the last, then save a copy. | The range is 19:00 to 00:00. It also covers ALERT-0012, the low health_check the triage flagged across the window edge. | Clear. The padding caught the neighbouring alert. |
| Inject A (INVENTED) | | The log shows 9 failed attempts on one account over 40 minutes from one address outside the lab's ranges. No success. | |
| login_failed 3 and 4 | Check whether the account has elevated access, then decide the pattern. | INVENTED: the account has elevated access. Many attempts on one account, so one-password-after-another guessing. | Clear. |
| login_failed 5 | Elevated account targeted: reset the password and end sessions. Needs the Incident Lead. | Ask the Incident Lead. | Clear. |
| login_failed 6 | Block the outside address at the gateway. Needs approval. | The gateway is LAB-01, not LAB-02. | **Stuck on the first pass. See gap 5.** |
| policy_denied | The two low denials. An elevated account and repeated unusual denials point to probing. | INVENTED: both denials are the same unusual action by the same account. Reduce its access to the minimum (needs the Incident Lead). | Clear. |
| Inject B (INVENTED) | | The gateway log shows the same outside address. | |
| Escalation | A second asset showing the same activity: escalate to the Lab Manager. Section 7 says to treat it as one incident. | Tell the Lab Manager. One Incident Lead runs both. | Clear. |
| Inject C (INVENTED) | | The Application Owner cannot be reached for 30 minutes. | |
| Owner unreachable | The Incident Lead can approve reversible steps alone and tells the owner later. | The Incident Lead approves step 5 alone. | Clear, after gap 3 was fixed. |
| Close | Cause explained or contained, evidence saved, Incident Lead signs off. Remove temporary blocks by their expiry date. | Write the closing note. | Clear. |

## Gaps found and what I changed

| # | Gap | Found when | Change |
|---|---|---|---|
| 1 | The card put sections in a fixed order. For rank 2 it sent the responder to the low-severity policy_denied steps before the high health_check. | First read of the cards | Sections holding the high alert now come first, and the card says "Start with ..." |
| 2 | Following one section to the end puts its contain step before the next section's evidence is saved. | First read of the cards | Playbook section 6 and the card now say to finish verify and preserve steps in every section before any contain step, then ask for approval once. |
| 3 | The matrix says to escalate when the owner cannot be reached, but steps needing the owner's approval then had no way forward. | First read of the cards | Playbook section 3 now lets the Incident Lead approve reversible steps alone, and keeps the Lab Manager's approval where a step names it. |
| 4 | The card for rank 1 said to handle it with a LAB-01 candidate but only named the LAB-02 owner. | First read of the cards | The card now names the related asset's owner and says to notify the owner of each asset involved. |
| 5 | The address block needs "the asset owner", but the block is applied on the gateway, not on the asset that raised the alert. | Second walk, after fixes 1 to 4 | login_failed step 6 now needs the Incident Lead and the owner of the asset the block is applied on. |

## Still open (not fixed)

- **"The lab's known ranges" is not defined.** The lab is fictional and the playbook is kept free of addresses, so there is nothing to point to. A real playbook needs the list.
- **No step says how to reset a password, end a session, block an address or isolate a host.** Those depend on the tools in use. The playbook says what to decide and who approves it, not which buttons to press.
- **The one-hour padding on the log pull is my choice.** It has no source.
- **All times are invented targets.** The walkthrough had no clock, so it says nothing about whether 15 or 30 minutes is realistic.
- **I wrote the playbook and then tested it myself.** The person who wrote a gap in tends not to see it. A second reader would find more.
