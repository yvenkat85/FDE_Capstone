# Requirements — Lead Analysis

<!--
SDD · Owner: Business Analyst · Gate G2 (Product owner)
Scope: the baseline requirements R1–R8 in intent.md section 6, plus the supporting
pages (Sign in, Leads, Lead Details) and service use described in intent sections 3, 4 and 9.
No functionality beyond the approved intent is added here.
-->

| Field | Value |
|---|---|
| Spec ID | `SPEC-lead-analysis` |
| Feature | Lead Analysis page |
| Intent | `intent.md`, Lead Analysis page, PlayClay (approved at G1) |
| Business analyst (owner) | srinivas peddoju |
| Product owner | Abdul Khadar Md |
| Status | Draft |
| Version | 1.1 |
| Last updated | 2026-12-16 |

## 1. Summary

The Lead Analysis page gives a sales rep one read-only view of a PlayClay lead before first contact. It has six sections. Snapshot, Fit and Activity are computed in code using versioned rules. AI summary, Risks and gaps, and Next best action are AI-written, grounded in the lead's PlayClay data. The rep reaches it by signing in with their PlayClay account, choosing a lead from the Leads page and selecting **Analyse lead** on Lead Details. The app reads lead data from the Lead Information API and activity data from the Activities API, and never changes PlayClay data. This specification turns the intent's baseline requirements R1–R8, and the supporting pages and services, into testable statements. It serves the intent outcome: reps can see who the lead is, how well they fit and what to do next, with every statement traceable to its source.

## 2. Glossary

| Term | Definition |
|---|---|
| Lead | A PlayClay lead record that the signed-in rep is permitted to view. |
| Rep | A sales rep (or manager) who signs in with their own PlayClay account. |
| Authentication Service | The PlayClay service that checks a rep's user name and password and issues an authorisation token. |
| Authorisation token | The token issued at sign-in and sent with every request for lead or activity data. |
| Session | The period in which the rep's authorisation token is valid. |
| Lead Information API | The only source of lead data for the app. |
| Activities API | The only source of activity data (emails, calls, meetings, notes) for the app. |
| Leads page | The list of leads the rep is permitted to see. |
| Lead Details page | The read-only view of one lead's record and history. |
| Lead Analysis page | The page at `/leads/{id}/analysis` for one lead. |
| Section | One of the six parts of the page: Snapshot, Fit, Activity, AI summary, Risks and gaps, Next best action. |
| Code-based section | Snapshot, Fit or Activity. Computed by versioned rules in code, never by AI. |
| AI section | AI summary, Risks and gaps or Next best action. Written by AI from the lead's PlayClay data. |
| Versioned rules | The fixed rules used to compute the code-based sections. Each set has a version number. |
| ICP | Ideal Customer Profile: the criteria used to assess Fit. |
| Data completeness | The percentage of required completeness fields that hold a value for the lead. |
| Source link | A link from a statement on the page to the PlayClay field or record it came from. |
| Next best action | One recommended step, taken from a fixed approved list, with its reason. |
| Cached analysis | The analysis prepared in advance and stored, which the page reads when it opens. |
| Lead personal data | Name, email, phone, IP address, gender, and job title together with company. |
| Approved environment | The environment in which lead data may be processed, including by the AI model. |

## 3. Epics and user stories

| Epic | Story ID | As a… | I want… | So that… | Requirements |
|---|---|---|---|---|---|
| E0 Sign in | `LA-08` | sales rep | to sign in with my own PlayClay account | I see only the leads I'm allowed to see | R9, R10, R11 |
| E0 Leads and details | `LA-09` | sales rep | a list of my permitted leads with key details | I can find the lead I need quickly | R12, R13 |
| E0 Leads and details | `LA-10` | sales rep | a read-only view of a lead's record and history | I can review the lead before analysing it | R14, R15 |
| E0 Services | `LA-11` | sales rep | lead and activity data to come only from PlayClay, using my own sign-in | what I see is accurate and permitted | R16, R17, R18 |
| E1 Access | `LA-01` | sales rep | to open a lead's analysis from Lead Details | I can prepare for first contact from one page | R1 |
| E2 Code-based assessment | `LA-02` | sales rep | fit and activity worked out by consistent, versioned rules | I can trust and explain the assessment | R2 |
| E2 Code-based assessment | `LA-03` | sales rep | to see clearly when activity or data is missing | I don't mistake missing information for known information | R3a, R3b |
| E3 AI analysis | `LA-04` | sales rep | an AI summary that only states facts from the lead's data, with sources | I can check every statement | R5 |
| E3 AI analysis | `LA-05` | sales rep | to accept or dismiss the next best action | I stay in control, and my decision is recorded | R6 |
| E4 Trust and performance | `LA-06` | sales rep | lead personal data kept inside the approved environment | the lead's privacy is protected | R4 |
| E4 Trust and performance | `LA-07` | sales rep | the analysis to reflect recent changes and to open quickly | I work from current information without waiting | R7, R8 |

## 4. Functional requirements

### 4.1 Sign in

### R9 — Sign in with a PlayClay account

| Field | Value |
|---|---|
| Story | `LA-08` |
| Priority | Must |
| Traces to | Intent section 3 (Pages that lead to the analysis) · Intent section 9 |

**Requirement (EARS)**
```
WHEN the rep submits a PlayClay user name and password
THE SYSTEM SHALL verify them with the Authentication Service
and, on success, open the Leads page.
```

**Acceptance criteria**
```gherkin
R9.AC1
Given a rep with a valid PlayClay account
When the rep submits a correct user name and password
Then the Authentication Service issues an authorisation token
And the Leads page opens

R9.AC2  (edge case: empty input)
Given the user name or password is empty
When the rep submits the sign-in form
Then the rep is asked to enter both
And no request is sent to the Authentication Service
```

---

### R10 — Failed sign-in message

| Field | Value |
|---|---|
| Story | `LA-08` |
| Priority | Must |
| Traces to | Intent section 3 (Pages that lead to the analysis) |

**Requirement (EARS)**
```
IF the Authentication Service rejects the credentials or cannot be reached
THEN THE SYSTEM SHALL show a clear failure message and keep the rep on the Sign in page.
```

**Acceptance criteria**
```gherkin
R10.AC1
Given an incorrect user name or password
When the rep submits the sign-in form
Then a clear message says sign-in failed
And the rep stays on the Sign in page
And no lead data is shown

R10.AC2  (edge case: service unavailable)
Given the Authentication Service does not respond or returns an error
When the rep submits the sign-in form
Then a message says sign-in is unavailable and to try again later
```

**Notes / examples:** The message does not reveal whether the user name or the password was wrong.

---

### R11 — Expired session returns to Sign in

| Field | Value |
|---|---|
| Story | `LA-08` |
| Priority | Must |
| Traces to | Intent section 3 (Pages that lead to the analysis) |

**Requirement (EARS)**
```
IF the rep's session has expired or the rep is not signed in
THEN THE SYSTEM SHALL send the rep to the Sign in page and show no lead data.
```

**Acceptance criteria**
```gherkin
R11.AC1
Given the rep's authorisation token has expired
When the rep opens or refreshes any page
Then the Sign in page opens
And no lead or activity data is shown

R11.AC2  (edge case: direct link without sign-in)
Given the rep is not signed in
When the rep opens /leads/L/analysis directly
Then the Sign in page opens
```

---

### 4.2 Leads page

### R12 — List of permitted leads

| Field | Value |
|---|---|
| Story | `LA-09` |
| Priority | Must |
| Traces to | Intent section 3 (Pages that lead to the analysis) · Intent section 4 (access) |

**Requirement (EARS)**
```
WHEN a signed-in rep opens the Leads page
THE SYSTEM SHALL list the leads returned for that rep by the Lead Information API,
showing name, company, status, source, owner and created date.
```

**Acceptance criteria**
```gherkin
R12.AC1
Given the Lead Information API returns leads for the rep
When the rep opens the Leads page
Then each lead is listed with name, company, status, source, owner and created date

R12.AC2  (edge case: no leads)
Given the Lead Information API returns no leads for the rep
When the rep opens the Leads page
Then the page says there are no leads to show

R12.AC3  (edge case: missing value)
Given a lead has no value for one of the listed columns
When the Leads page is shown
Then that cell is shown as empty and no value is invented

R12.AC4  (edge case: permissions)
Given a lead is not returned for the rep's token
When the rep opens the Leads page
Then that lead is not listed
```

---

### R13 — Open Lead Details from the list

| Field | Value |
|---|---|
| Story | `LA-09` |
| Priority | Must |
| Traces to | Intent section 3 (Solution flow) |

**Requirement (EARS)**
```
WHEN the rep selects a lead on the Leads page
THE SYSTEM SHALL open the Lead Details page for that lead.
```

**Acceptance criteria**
```gherkin
R13.AC1
Given lead L is listed on the Leads page
When the rep selects lead L
Then the Lead Details page for lead L opens
```

---

### 4.3 Lead Details page

### R14 — Read-only lead record and history

| Field | Value |
|---|---|
| Story | `LA-10` |
| Priority | Must |
| Traces to | Intent section 3 (Pages that lead to the analysis) · Intent section 5 (read-only) |

**Requirement (EARS)**
```
WHEN the rep opens the Lead Details page for a lead
THE SYSTEM SHALL show the lead's record and activity history, read-only,
with the "Analyse lead" action.
```

**Acceptance criteria**
```gherkin
R14.AC1
Given lead L with field data and activities
When the rep opens Lead Details for lead L
Then the lead's fields are shown
And its activity history is shown
And the "Analyse lead" action is shown

R14.AC2  (read-only)
Given the rep is on Lead Details for lead L
When the rep views the page
Then there is no way to edit, convert, log activity or create a quote

R14.AC3  (edge case: no activity)
Given lead L has no activities
When the rep opens Lead Details for lead L
Then the history says there is no activity
```

---

### R15 — Lead not found or not permitted

| Field | Value |
|---|---|
| Story | `LA-10` |
| Priority | Must |
| Traces to | Intent section 4 (access) |

**Requirement (EARS)**
```
IF the requested lead is not found or is not returned for the rep's token
THEN THE SYSTEM SHALL show a message that the lead is not available and show no lead data.
```

**Acceptance criteria**
```gherkin
R15.AC1
Given lead L does not exist or is not permitted for the rep
When the rep opens Lead Details for lead L
Then a message says the lead is not available
And no data for lead L is shown
```

---

### 4.4 Lead Analysis page

### R1 — Open Lead Analysis from Lead Details

| Field | Value |
|---|---|
| Story | `LA-01` |
| Priority | Must |
| Traces to | Intent section 4 (Lead Analysis access and page) · Intent R1 |

**Requirement (EARS)**
```
WHEN the rep selects "Analyse lead" on a lead's Lead Details page
THE SYSTEM SHALL open /leads/{id}/analysis for that lead, showing all six sections.
```

**Acceptance criteria**
```gherkin
R1.AC1
Given a rep is viewing Lead Details for lead L
When the rep selects "Analyse lead"
Then the page /leads/L/analysis opens
And it shows the sections Snapshot, Fit, Activity, AI summary, Risks and gaps, and Next best action

R1.AC2  (edge case: one section has no data)
Given lead L has no data for one section
When the rep opens /leads/L/analysis
Then that section states that no data is available
And the other five sections still show

R1.AC3  (edge case: lead not permitted)
Given lead L is not returned for the signed-in rep's permissions
When the rep opens /leads/L/analysis
Then no analysis for lead L is shown
```

**Notes / examples:** There is one analysis page per lead. Each section loads on its own (intent section 4).

---

### R2 — Fit and activity computed by versioned rules

| Field | Value |
|---|---|
| Story | `LA-02` |
| Priority | Must |
| Traces to | Intent section 4 (Code-based lead assessments) · Intent section 8 · Intent R2 |

**Requirement (EARS)**
```
THE SYSTEM SHALL compute the Fit and Activity sections from PlayClay data
using versioned rules, without using AI.
```

**Acceptance criteria**
```gherkin
R2.AC1
Given lead L and rules version V
When the analysis for lead L is computed
Then Fit and Activity are produced by rules version V
And the page shows rules version V

R2.AC2  (repeatability)
Given the same lead data and the same rules version
When the analysis is computed twice
Then Fit and Activity give identical results both times

R2.AC3  (edge case: criterion data not provided by PlayClay)
Given an ICP criterion whose data PlayClay does not provide
When the Fit section is shown
Then that criterion shows "Not available"
```

**Notes / examples:** ICP fields and values are training defaults and must be confirmed with the PO (intent section 9).

---

### R3a — No activity yet

| Field | Value |
|---|---|
| Story | `LA-03` |
| Priority | Must |
| Traces to | Intent section 4 (Activity and data completeness) · Intent R3 |

**Requirement (EARS)**
```
IF the lead has no activity
THEN THE SYSTEM SHALL show "No activity yet" in the Activity section.
```

**Acceptance criteria**
```gherkin
R3a.AC1
Given lead L has no activities
When the rep opens the Lead Analysis page for lead L
Then the Activity section shows "No activity yet"

R3a.AC2
Given lead L has at least one activity
When the rep opens the Lead Analysis page for lead L
Then the Activity section does not show "No activity yet"
```

---

### R3b — Data completeness below 100% when fields are missing

| Field | Value |
|---|---|
| Story | `LA-03` |
| Priority | Must |
| Traces to | Intent section 4 (Activity and data completeness) · Intent R3 |

**Requirement (EARS)**
```
IF one or more fields required for completeness are missing
THEN THE SYSTEM SHALL show data completeness below 100% and name the missing fields.
```

**Acceptance criteria**
```gherkin
R3b.AC1
Given lead L is missing at least one completeness field
When the Snapshot section is shown
Then data completeness is shown below 100%
And each missing field is named

R3b.AC2
Given lead L has every completeness field filled
When the Snapshot section is shown
Then data completeness is shown as 100%

R3b.AC3  (edge case: missing is not shown as known)
Given a field of lead L is missing
When any section refers to that field
Then the field is not presented as having a value
```

**Notes / examples:** The list of completeness fields is a training default and must be confirmed with the PO (intent section 9).

---

### R5 — AI summary states only sourced facts

| Field | Value |
|---|---|
| Story | `LA-04` |
| Priority | Must |
| Traces to | Intent section 4 (AI summary and traceability) · Intent section 8 · Intent R5 |

**Requirement (EARS)**
```
THE SYSTEM SHALL include in the AI summary only facts present in the lead's PlayClay data,
and SHALL link each statement to its source.
```

**Acceptance criteria**
```gherkin
R5.AC1
Given an AI summary for lead L
When the rep views the AI summary
Then every statement has a source link
And each link points to a PlayClay field or record of lead L

R5.AC2  (edge case: statement cannot be linked)
Given a generated statement that cannot be linked to a source
When the AI summary is shown
Then that statement is not shown

R5.AC3  (edge case: fact not in data)
Given a fact that is not present in lead L's PlayClay data
When the AI summary is generated
Then the summary does not state that fact
```

**Notes / examples:** The summary length is a training default (120 words or fewer, intent section 9).

---

### R6 — Accept or dismiss the next best action

| Field | Value |
|---|---|
| Story | `LA-05` |
| Priority | Must |
| Traces to | Intent section 4 (Next best action) · Intent section 8 · Intent R6 |

**Requirement (EARS)**
```
WHEN the rep accepts or dismisses the next best action
THE SYSTEM SHALL record the decision.
```

**Acceptance criteria**
```gherkin
R6.AC1
Given the Next best action section shows a recommended step for lead L
When the rep selects Accept
Then the decision "Accepted" is logged with the rep, lead L, the action and a timestamp

R6.AC2
Given the Next best action section shows a recommended step for lead L
When the rep selects Dismiss
Then the decision "Dismissed" is logged with the rep, lead L, the action and a timestamp

R6.AC3  (edge case: decision cannot be logged)
Given logging of the decision fails
When the rep selects Accept or Dismiss
Then the rep is told the decision was not saved
```

**Notes / examples:** The step comes from a fixed list still to be agreed with the sponsor (intent section 8).

---

### 4.5 Service integration

### R16 — Lead data from the Lead Information API

| Field | Value |
|---|---|
| Story | `LA-11` |
| Priority | Must |
| Traces to | Intent section 9 (Constraints) · Intent section 4 (access) |

**Requirement (EARS)**
```
THE SYSTEM SHALL obtain lead data only from the Lead Information API,
sending the rep's authorisation token with every request.
```

**Acceptance criteria**
```gherkin
R16.AC1
Given a signed-in rep
When the app requests lead data
Then the request goes to the Lead Information API
And it carries the rep's authorisation token

R16.AC2  (edge case: token rejected)
Given the Lead Information API rejects the token
When the app requests lead data
Then R11 applies and the rep is sent to the Sign in page
```

---

### R17 — Activity data from the Activities API

| Field | Value |
|---|---|
| Story | `LA-11` |
| Priority | Must |
| Traces to | Intent section 9 (Constraints) |

**Requirement (EARS)**
```
THE SYSTEM SHALL obtain activity data (emails, calls, meetings, notes) only from the Activities API,
sending the rep's authorisation token with every request.
```

**Acceptance criteria**
```gherkin
R17.AC1
Given a signed-in rep viewing lead L
When the app requests activities for lead L
Then the request goes to the Activities API
And it carries the rep's authorisation token
```

---

### R18 — Service error or timeout

| Field | Value |
|---|---|
| Story | `LA-11` |
| Priority | Must |
| Traces to | Intent section 4 (sections load on their own; missing data not shown as known) |

**Requirement (EARS)**
```
IF a request to the Lead Information API or the Activities API fails or times out
THEN THE SYSTEM SHALL say which information could not be loaded,
keep showing the information that did load, and show no invented data.
```

**Acceptance criteria**
```gherkin
R18.AC1
Given the Activities API fails while the Lead Information API succeeds
When the rep opens Lead Details for lead L
Then the lead's fields are shown
And a message says activity could not be loaded

R18.AC2
Given the Lead Information API fails
When the rep opens the Leads page
Then a message says leads could not be loaded
And no leads are listed
```

**Notes / examples:** The timeout value is to be agreed (Q8).

---

## 5. Non-functional requirements

| ID | Category | Requirement (EARS) | Measure / threshold | Verified by |
|---|---|---|---|---|
| NFR1 (R8) | Performance | WHEN the rep opens the Lead Analysis page THE SYSTEM SHALL load it using the cached analysis. | Within 3 seconds (training default) | Load test in staging |
| NFR2 (R7) | Performance / freshness | WHEN the lead or its activities change THE SYSTEM SHALL refresh the analysis. | Within 15 minutes of the change (training default) | Timed test in staging |
| NFR4 | Security | THE SYSTEM SHALL NOT store the rep's PlayClay password, and SHALL NOT place any user name, password or token in code, the browser or logs. | Zero occurrences | Code review; SAST; log inspection |
| NFR3 (R4) | Privacy | THE SYSTEM SHALL NOT send lead personal data to any service outside the approved environment. | Zero personal-data fields in outbound requests | Automated check in CI; review |

**Acceptance criteria**
```gherkin
NFR1.AC1
Given a cached analysis exists for lead L
When the rep opens /leads/L/analysis
Then the page loads within 3 seconds

NFR2.AC1
Given lead L or one of its activities changes at time T
When 15 minutes have passed since T
Then the Lead Analysis page for lead L reflects the change

NFR3.AC1
Given the analysis for lead L is generated
When requests leave the approved environment
Then none contains name, email, phone, IP address, gender, or job title with company

NFR4.AC1
Given a rep has signed in and used the app
When the code, browser storage and logs are inspected
Then no user name, password or token is found
```

## 6. AI behaviour requirements

The AI requirements are defined in full in section 4. This table maps them to the template's checks.

| ID | Requirement (EARS) | Acceptance check |
|---|---|---|
| R-AI1 = R5 | THE SYSTEM SHALL only state facts present in the lead's PlayClay data and SHALL link each statement to its source. | Every statement has a valid source link (R5.AC1–AC3) |
| R-AI2 = R6 | WHEN the AI suggests a next best action THE SYSTEM SHALL let the rep accept or dismiss it and SHALL log the decision. | Decision stored with rep, lead, action and timestamp (R6.AC1–AC3) |

## 7. EARS cheat sheet

| Pattern | Template | Use for |
|---|---|---|
| Ubiquitous | `THE SYSTEM SHALL <response>.` | Always-true behaviour |
| Event-driven | `WHEN <trigger> THE SYSTEM SHALL <response>.` | Reactions to events or user actions |
| State-driven | `WHILE <state> THE SYSTEM SHALL <response>.` | Behaviour during a state |
| Unwanted behaviour | `IF <condition> THEN THE SYSTEM SHALL <response>.` | Errors, missing data, invalid input |
| Optional feature | `WHERE <feature is enabled> THE SYSTEM SHALL <response>.` | Configurable or flagged behaviour |
| Complex | `WHILE <state>, WHEN <trigger> THE SYSTEM SHALL <response>.` | Combinations |

## 8. Out of scope

From intent section 5:

- Any change to the PlayClay application itself.
- Changing lead data: no logging activity, converting, editing or creating quotes.
- Separate pages for contacts, opportunities or cases.
- Lead ranking across multiple leads.
- Automatic lead assignment.
- Drafting emails to leads.
- Enrichment using external sources, including web or third-party data.
- Production deployment (staging/training only).
- Separate dashboards for managers or marketing ops.
- Showing similar converted leads (stretch goal, not committed for v1).

## 9. Traceability matrix

| Requirement | Story | Intent measure | Tasks | Tests | Status |
|---|---|---|---|---|---|
| R9 | `LA-08` | — | | | Not started |
| R10 | `LA-08` | — | | | Not started |
| R11 | `LA-08` | — | | | Not started |
| R12 | `LA-09` | — | | | Not started |
| R13 | `LA-09` | — | | | Not started |
| R14 | `LA-10` | — | | | Not started |
| R15 | `LA-10` | — | | | Not started |
| R16 | `LA-11` | — | | | Not started |
| R17 | `LA-11` | — | | | Not started |
| R18 | `LA-11` | — | | | Not started |
| R1 | `LA-01` | Reps who open Lead Analysis and spend 30+ seconds on it | | | Not started |
| R2 | `LA-02` | — | | | Not started |
| R3a | `LA-03` | — | | | Not started |
| R3b | `LA-03` | Records with missing fields shown below 100% completeness | | | Not started |
| R5 | `LA-04` | AI statements with a source link | | | Not started |
| R6 | `LA-05` | Next best action accept rate; decisions successfully logged | | | Not started |
| NFR1 (R8) | `LA-07` | Page loads within 3 seconds | | | Not started |
| NFR2 (R7) | `LA-07` | Changes reflected within 15 minutes | | | Not started |
| NFR3 (R4) | `LA-06` | — | | | Not started |
| NFR4 | `LA-08` | — | | | Not started |

## 10. Open questions

These are needed to make the baseline requirements testable. They add no new functionality.

| # | Question | Owner | Due | Status / answer |
|---|---|---|---|---|
| Q1 | What are the ICP criteria and match values for Fit (R2)? | PO | | Open |
| Q2 | Which fields count towards data completeness, and how is the percentage calculated (R3b)? | PO | | Open |
| Q3 | Which fixed list of next steps can the AI choose from (R6)? | PO | | Open |
| Q4 | What exactly is the approved environment (R4)? | PO | | Open |
| Q5 | Is the 3-second load a maximum or a percentile, for example p95 (R8)? | PO | | Open |
| Q6 | Do the training defaults (3 seconds, 15 minutes, 120 words, 14 days) stand as acceptance thresholds? | PO | | Open |
| Q7 | How does the Authentication Service accept credentials, and how long does a token last before the rep must sign in again (R9, R11)? | Sponsor | | Open |
| Q8 | Which lead and activity fields do the Lead Information API and Activities API return, and what timeout applies to each (R12, R14, R16–R18)? | Sponsor | | Open |

## 11. Approval — Gate G2

| Role | Name | Decision | Date |
|---|---|---|---|
| Product owner | Abdul Khadar Md | | |
| Business analyst | Srinivas Peddoju | | |
| QA lead (testability review) | | | |

## 12. Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-12-16 | Srinivas Peddoju | Initial draft from intent baseline requirements R1–R8 |
| 1.1 | 2026-12-16 | Srinivas Peddoju | Added Sign in, Leads, Lead Details and service integration requirements (R9–R18) and security NFR4 |
