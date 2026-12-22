# User stories — Lead Analysis

Generated from `intent.md` (G1) and `requirements.md` (G2 draft, SPEC-lead-analysis v1.1).
Stories LA-01 to LA-11 follow the requirements backlog. Stories LA-12 to LA-18 cover in-scope intent behaviour that the G2 draft does not yet split into its own story.

Training defaults (3 seconds, 15 minutes, 120 words, 14 days, ICP fields, completeness fields) remain provisional until the PO confirms them.

---

## LA-08 — Sign in with a PlayClay account

**Epic:** E0 Sign in  
**Priority:** Must  
**Traces to:** R9, R10, R11, NFR4 · Intent sections 3, 4, 9

**User story**  
As a sales rep, I want to sign in with my own PlayClay account so that I see only the leads I'm allowed to see.

**Requirement**  
WHEN the rep submits a PlayClay user name and password THE SYSTEM SHALL verify them with the Authentication Service and, on success, open the Leads page.  
IF the Authentication Service rejects the credentials or cannot be reached THEN THE SYSTEM SHALL show a clear failure message and keep the rep on the Sign in page.  
IF the rep's session has expired or the rep is not signed in THEN THE SYSTEM SHALL send the rep to the Sign in page and show no lead data.  
THE SYSTEM SHALL NOT store the rep's PlayClay password, and SHALL NOT place any user name, password or token in code, the browser or logs.

**Acceptance criteria**
- R9.AC1: Given a valid PlayClay account, when the rep submits a correct user name and password, then the Authentication Service issues an authorisation token and the Leads page opens.
- R9.AC2: Given the user name or password is empty, when the rep submits the sign-in form, then the rep is asked to enter both and no request is sent to the Authentication Service.
- R10.AC1: Given an incorrect user name or password, when the rep submits the form, then a clear message says sign-in failed, the rep stays on Sign in, and no lead data is shown. The message does not reveal whether the user name or the password was wrong.
- R10.AC2: Given the Authentication Service does not respond or returns an error, when the rep submits the form, then a message says sign-in is unavailable and to try again later.
- R11.AC1: Given the authorisation token has expired, when the rep opens or refreshes any page, then the Sign in page opens and no lead or activity data is shown.
- R11.AC2: Given the rep is not signed in, when the rep opens `/leads/L/analysis` directly, then the Sign in page opens.
- NFR4.AC1: Given a rep has signed in and used the app, when the code, browser storage and logs are inspected, then no user name, password or token is found.

**Open questions:** Q7 (Authentication Service contract and token lifetime).

---

## LA-09 — List permitted leads and open Lead Details

**Epic:** E0 Leads and details  
**Priority:** Must  
**Traces to:** R12, R13 · Intent sections 3, 4

**User story**  
As a sales rep, I want a list of my permitted leads with key details so that I can find the lead I need quickly.

**Requirement**  
WHEN a signed-in rep opens the Leads page THE SYSTEM SHALL list the leads returned for that rep by the Lead Information API, showing name, company, status, source, owner and created date.  
WHEN the rep selects a lead on the Leads page THE SYSTEM SHALL open the Lead Details page for that lead.

**Acceptance criteria**
- R12.AC1: Given the Lead Information API returns leads for the rep, when the rep opens the Leads page, then each lead is listed with name, company, status, source, owner and created date.
- R12.AC2: Given the API returns no leads, when the Leads page opens, then the page says there are no leads to show.
- R12.AC3: Given a lead has no value for one of the listed columns, when the page is shown, then that cell is empty and no value is invented.
- R12.AC4: Given a lead is not returned for the rep's token, when the Leads page opens, then that lead is not listed.
- R13.AC1: Given lead L is listed, when the rep selects lead L, then the Lead Details page for lead L opens.

**Open questions:** Q8 (API fields).

---

## LA-10 — Read-only Lead Details

**Epic:** E0 Leads and details  
**Priority:** Must  
**Traces to:** R14, R15 · Intent sections 3, 4, 5

**User story**  
As a sales rep, I want a read-only view of a lead's record and history so that I can review the lead before analysing it.

**Requirement**  
WHEN the rep opens the Lead Details page for a lead THE SYSTEM SHALL show the lead's record and activity history, read-only, with the "Analyse lead" action.  
IF the requested lead is not found or is not returned for the rep's token THEN THE SYSTEM SHALL show a message that the lead is not available and show no lead data.

**Acceptance criteria**
- R14.AC1: Given lead L with field data and activities, when the rep opens Lead Details, then the lead's fields, activity history and the "Analyse lead" action are shown.
- R14.AC2: Given the rep is on Lead Details, when the page is viewed, then there is no way to edit, convert, log activity or create a quote.
- R14.AC3: Given lead L has no activities, when Lead Details opens, then the history says there is no activity.
- R15.AC1: Given lead L does not exist or is not permitted, when Lead Details is opened, then a message says the lead is not available and no data for lead L is shown.

---

## LA-11 — PlayClay services, token and failure handling

**Epic:** E0 Services  
**Priority:** Must  
**Traces to:** R16, R17, R18 · Intent sections 4, 9

**User story**  
As a sales rep, I want lead and activity data to come only from PlayClay, using my own sign-in, so that what I see is accurate and permitted.

**Requirement**  
THE SYSTEM SHALL obtain lead data only from the Lead Information API, sending the rep's authorisation token with every request.  
THE SYSTEM SHALL obtain activity data (emails, calls, meetings, notes) only from the Activities API, sending the rep's authorisation token with every request.  
IF a request to either API fails or times out THEN THE SYSTEM SHALL say which information could not be loaded, keep showing the information that did load, and show no invented data.

**Acceptance criteria**
- R16.AC1: Given a signed-in rep, when the app requests lead data, then the request goes to the Lead Information API and carries the rep's authorisation token.
- R16.AC2: Given the Lead Information API rejects the token, when the app requests lead data, then R11 applies and the rep is sent to Sign in.
- R17.AC1: Given a signed-in rep viewing lead L, when the app requests activities for lead L, then the request goes to the Activities API and carries the rep's authorisation token.
- R18.AC1: Given the Activities API fails while the Lead Information API succeeds, when Lead Details opens, then the lead's fields are shown and a message says activity could not be loaded.
- R18.AC2: Given the Lead Information API fails, when the Leads page opens, then a message says leads could not be loaded and no leads are listed.

**Open questions:** Q8 (API fields and timeouts).

---

## LA-01 — Open Lead Analysis from Lead Details

**Epic:** E1 Access  
**Priority:** Must  
**Traces to:** R1 · Intent R1 · Intent section 4

**User story**  
As a sales rep, I want to open a lead's analysis from Lead Details so that I can prepare for first contact from one page.

**Requirement**  
WHEN the rep selects "Analyse lead" on a lead's Lead Details page THE SYSTEM SHALL open `/leads/{id}/analysis` for that lead, showing all six sections: Snapshot, Fit, Activity, AI summary, Risks and gaps, and Next best action.  
There is one analysis page per lead. Each section loads on its own. Access follows the signed-in rep's PlayClay permissions.

**Acceptance criteria**
- R1.AC1: Given a rep is viewing Lead Details for lead L, when the rep selects "Analyse lead", then `/leads/L/analysis` opens and shows Snapshot, Fit, Activity, AI summary, Risks and gaps, and Next best action.
- R1.AC2: Given lead L has no data for one section, when the analysis page opens, then that section states that no data is available and the other five sections still show.
- R1.AC3: Given lead L is not returned for the signed-in rep's permissions, when `/leads/L/analysis` is opened, then no analysis for lead L is shown.

---

## LA-02 — Fit and activity by versioned rules

**Epic:** E2 Code-based assessment  
**Priority:** Must  
**Traces to:** R2 · Intent R2 · Intent sections 4, 8

**User story**  
As a sales rep, I want fit and activity worked out by consistent, versioned rules so that I can trust and explain the assessment.

**Requirement**  
THE SYSTEM SHALL compute the Fit and Activity sections from PlayClay data using versioned rules, without using AI.  
Fit shows a field-by-field match against the Ideal Customer Profile. Activity shows a timeline and recent trend by channel. The page shows which rules version was used.

**Acceptance criteria**
- R2.AC1: Given lead L and rules version V, when the analysis is computed, then Fit and Activity are produced by rules version V and the page shows rules version V.
- R2.AC2: Given the same lead data and the same rules version, when the analysis is computed twice, then Fit and Activity give identical results both times.
- R2.AC3: Given an ICP criterion whose data PlayClay does not provide, when Fit is shown, then that criterion shows "Not available".

**Open questions:** Q1 (ICP criteria and match values). Training defaults until PO confirmation.

---

## LA-03 — Missing activity and data completeness

**Epic:** E2 Code-based assessment  
**Priority:** Must  
**Traces to:** R3a, R3b · Intent R3 · Intent section 4

**User story**  
As a sales rep, I want to see clearly when activity or data is missing so that I don't mistake missing information for known information.

**Requirement**  
IF the lead has no activity THEN THE SYSTEM SHALL show "No activity yet" in the Activity section.  
IF one or more fields required for completeness are missing THEN THE SYSTEM SHALL show data completeness below 100% and name the missing fields.  
Missing information is not represented as known information.

**Acceptance criteria**
- R3a.AC1: Given lead L has no activities, when Lead Analysis opens, then the Activity section shows "No activity yet".
- R3a.AC2: Given lead L has at least one activity, when Lead Analysis opens, then the Activity section does not show "No activity yet".
- R3b.AC1: Given lead L is missing at least one completeness field, when Snapshot is shown, then data completeness is below 100% and each missing field is named.
- R3b.AC2: Given lead L has every completeness field filled, when Snapshot is shown, then data completeness is 100%.
- R3b.AC3: Given a field of lead L is missing, when any section refers to that field, then the field is not presented as having a value.

**Open questions:** Q2 (completeness fields and percentage calculation).

---

## LA-04 — Grounded AI summary with source links

**Epic:** E3 AI analysis  
**Priority:** Must  
**Traces to:** R5 · Intent R5 · Intent sections 4, 8

**User story**  
As a sales rep, I want an AI summary that only states facts from the lead's data, with sources, so that I can check every statement.

**Requirement**  
THE SYSTEM SHALL include in the AI summary only facts present in the lead's PlayClay data, and SHALL link each statement to its source.  
A statement that cannot be linked is not shown. AI text is grounded only in PlayClay data: lead and account fields, logged activity, and enrichment data stored in PlayClay. Training default: 120 words or fewer.

**Acceptance criteria**
- R5.AC1: Given an AI summary for lead L, when the rep views it, then every statement has a source link and each link points to a PlayClay field or record of lead L.
- R5.AC2: Given a generated statement that cannot be linked to a source, when the AI summary is shown, then that statement is not shown.
- R5.AC3: Given a fact that is not present in lead L's PlayClay data, when the AI summary is generated, then the summary does not state that fact.

---

## LA-05 — Accept or dismiss the next best action

**Epic:** E3 AI analysis  
**Priority:** Must  
**Traces to:** R6 · Intent R6 · Intent sections 4, 8

**User story**  
As a sales rep, I want to accept or dismiss the next best action so that I stay in control, and my decision is recorded.

**Requirement**  
THE SYSTEM SHALL present one recommended next step from a fixed, approved list, with a reason that cites source data. The recommendation never includes email text, call scripts or wording.  
WHEN the rep accepts or dismisses the next best action THE SYSTEM SHALL record the decision. Neither decision executes the action automatically.

**Acceptance criteria**
- Given sufficient profile evidence, when a recommendation is generated, then exactly one action from the approved list and a source-linked reason are displayed, with no email text, call script or suggested wording.
- R6.AC1: Given a recommended step for lead L, when the rep selects Accept, then "Accepted" is logged with the rep, lead L, the action and a timestamp.
- R6.AC2: Given a recommended step for lead L, when the rep selects Dismiss, then "Dismissed" is logged with the rep, lead L, the action and a timestamp.
- R6.AC3: Given logging of the decision fails, when the rep selects Accept or Dismiss, then the rep is told the decision was not saved.

**Open questions:** Q3 (fixed list of next steps).

---

## LA-06 — Keep lead personal data in the approved environment

**Epic:** E4 Trust and performance  
**Priority:** Must  
**Traces to:** R4, NFR3 · Intent R4 · Intent sections 4, 9

**User story**  
As a sales rep, I want lead personal data kept inside the approved environment so that the lead's privacy is protected.

**Requirement**  
THE SYSTEM SHALL NOT send lead personal data to any service outside the approved environment.  
Only the fields needed for the AI sections are sent to the model. Name, email, phone, IP address, gender, and job title together with company are lead personal data. Gender, email and phone are never sent to the model.  
Proposed model environment: Claude on Amazon Bedrock, to be confirmed with the sponsor.

**Acceptance criteria**
- NFR3.AC1: Given the analysis for lead L is generated, when requests leave the approved environment, then none contains name, email, phone, IP address, gender, or job title with company.

**Open questions:** Q4 (approved environment).

---

## LA-07 — Refresh within 15 minutes and load within 3 seconds

**Epic:** E4 Trust and performance  
**Priority:** Must  
**Traces to:** R7, R8, NFR1, NFR2 · Intent R7, R8

**User story**  
As a sales rep, I want the analysis to reflect recent changes and to open quickly so that I work from current information without waiting.

**Requirement**  
WHEN the lead or its activities change THE SYSTEM SHALL refresh the analysis within 15 minutes of the change (training default).  
WHEN the rep opens the Lead Analysis page THE SYSTEM SHALL load it using the cached analysis, within 3 seconds (training default).

**Acceptance criteria**
- NFR1.AC1: Given a cached analysis exists for lead L, when the rep opens `/leads/L/analysis`, then the page loads within 3 seconds.
- NFR2.AC1: Given lead L or one of its activities changes at time T, when 15 minutes have passed since T, then the Lead Analysis page for lead L reflects the change.

**Open questions:** Q5 (3-second load: maximum or percentile), Q6 (whether training defaults stand as acceptance thresholds).

---

## LA-12 — Snapshot of the lead

**Epic:** E2 Code-based assessment  
**Priority:** Must  
**Traces to:** Intent section 4 (Snapshot) · Intent R3

**User story**  
As a sales rep, I want a snapshot of the lead so that I can see status, source, owner, lead age and how complete the record is.

**Requirement**  
THE SYSTEM SHALL render Snapshot in code from PlayClay data, showing status, source, owner, lead age, and data completeness percentage with the missing fields named. Snapshot is not produced by AI.

**Acceptance criteria**
- Given a lead with known status, source, owner and created date, when Snapshot is shown, then those values match the PlayClay data and lead age is computed from the created date.
- Given a missing Snapshot field, when Snapshot is shown, then that field is left empty and no value is invented.
- Completeness behaviour is covered by LA-03 / R3b.

---

## LA-13 — Risks and gaps

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent sections 4, 8 · Intent R1 (section is displayed)

**User story**  
As a sales rep, I want to see risks and gaps before first contact so that I know what is missing or stalled.

**Requirement**  
THE SYSTEM SHALL show grounded risks and gaps: missing data, no owner, stalled engagement (training default: no activity for 14 days) and possible duplicates. Each statement links to its source. A statement that cannot be linked is not shown. Unsupported risks are not asserted.

**Acceptance criteria**
- Given evidence of a gap or risk under the agreed definitions, when Risks and gaps is shown, then the items reflect that evidence and each statement has a source link.
- Given no supporting evidence, when Risks and gaps is shown, then no unsupported risk or duplicate is asserted.
- Given a generated statement that cannot be linked, when the section is shown, then that statement is not shown.

**Open questions:** duplicate definition; stalled threshold confirmation (Q6).

---

## LA-14 — Limited data and no speculative AI

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent section 8 (Sparse or no data)

**User story**  
As a sales rep, I want honest analysis when data is incomplete, and a list of what to find out on first contact.

**Requirement**  
WHEN fewer than N key fields are filled, or there is no approved activity, THE SYSTEM SHALL label the page "limited data", list the empty key fields as "find out on first contact", and generate no speculative AI text.  
Proposed key fields: role, company size, need, timeline, budget, decision maker. N is TBD.

**Acceptance criteria**
- Given a lead with fewer than N key fields filled, when analysis opens, then the page is labelled "limited data", the empty key fields are listed, and no speculative AI text is shown.
- Given a lead with no approved activity, when analysis opens, then the page is labelled "limited data".
- Given sparse or no data, when AI sections would otherwise run, then there is no AI involvement.

---

## LA-15 — Unapproved activity sources

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent section 8 (Unverified sources)

**User story**  
As a sales rep, I want to see activity from unapproved sources and be warned, without that activity being used by the AI.

**Requirement**  
THE SYSTEM SHALL show activities from unapproved sources, count them as a sign of contact, warn the rep that the lead may already have been contacted, and never use those activities in the AI sections.

**Acceptance criteria**
- Given an activity from an unapproved source, when analysis opens, then the activity is shown, the rep is warned the lead may have been contacted, and the activity is not used by the AI sections.

---

## LA-16 — Cached analysis, last generated time and Refresh

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent sections 3, 8 · Intent R7, R8

**User story**  
As a sales rep, I want to know how current the analysis is and to regenerate it when needed.

**Requirement**  
THE SYSTEM SHALL precompute analysis when a lead is created and when its data changes, cache it, and read the cache when the page opens.  
THE SYSTEM SHALL show when the analysis was last generated and which rules version was used.  
WHEN the rep selects Refresh THE SYSTEM SHALL regenerate the analysis on demand. Maximum on-demand refresh time is TBD.

**Acceptance criteria**
- Given a cached analysis, when the page opens, then the last-generated time and rules version are displayed.
- Given the rep selects Refresh, when regeneration completes, then the page shows the new analysis and an updated last-generated time.
- Freshness within 15 minutes and cached load within 3 seconds are covered by LA-07.

---

## LA-17 — Flag a wrong AI statement

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent section 8 (Quality bar)

**User story**  
As a sales rep, I want to flag an AI statement I believe is wrong so that it can be reviewed.

**Requirement**  
THE SYSTEM SHALL let the rep flag a wrong AI statement in one click. Flags go to a TBD owner for triage and are stored with the analysis log.

**Acceptance criteria**
- Given an AI statement, when the rep flags it, then the flag is recorded against that statement and its analysis in one click.

---

## LA-18 — AI audit logging, retention and erasure

**Epic:** E5 Intent AI behaviour  
**Priority:** Must  
**Traces to:** Intent sections 4, 8

**User story**  
As a manager or auditor, I want each generated analysis logged inside our boundary so that AI output can be reviewed later, and removed when the lead is deleted.

**Requirement**  
THE SYSTEM SHALL log each generated analysis with its input records, rules version, model version, timestamp and any rep flags, stored inside our boundary.  
Logs are retained up to 12 months. WHEN a lead is deleted or an erasure request is received THE SYSTEM SHALL delete its logs with it.  
AI outputs and their source data are logged for audit.

**Acceptance criteria**
- Given an analysis is generated, when the audit log is inspected, then it contains the input records, rules version, model version and timestamp, stored inside the approved boundary.
- Given a rep flag, when the log is inspected, then the flag is stored with that analysis.
- Given a lead is deleted or an erasure request is received, when logs are inspected, then that lead's analysis logs are deleted.
- Given a log older than 12 months, when retention is applied, then that log is no longer retained.
