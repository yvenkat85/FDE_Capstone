# Tasks — Lead Analysis

<!--
SDD · Owner: Developer · Gate G4 (peer review on each task's PR)
Purpose: break the approved design into small, ordered tasks an agent can implement one at a time.
Rules:
  - Only start after design.md is approved (G3).
  - One task = one agent session = one branch = one PR. Aim for <= 1 day of work.
  - Every task names its requirement IDs and the tests that prove it.
  - Tests are written from acceptance criteria in requirements.md, not from the implementation.
  - If a task reveals a spec gap: stop, update the spec, get it re-approved, then continue.
-->

| Field | Value |
|---|---|
| Spec ID | `SPEC-lead-analysis` |
| Design | `design.md` (v1.1, Draft — G3 not yet approved) |
| Requirements | `requirements.md` (v1.1, Draft — G2 not yet approved) |
| Stories | Zoho Projects **FDE Capstone**: LA-01–LA-18 |
| Principles | `.cursor/rules/project-principles.mdc` |
| Owner | |
| Status | Draft |
| Version | 1.0 |
| Last updated | 2026-12-22 |

Do not start implementation until G2 and G3 are approved. If a task hits an open question in `design.md` §14, stop and ask.

## 1. Task overview

| ID | Task | Requirements | Story | Depends on | Owner | Status | Branch / PR |
|---|---|---|---|---|---|---|---|
| T1 | Scaffold Angular, Python, session store and CI | Principles stack, CI | — | — | | In review | |
| T2 | Auth service, session APIs, in-memory token store | R9, R10, R11, NFR4 | LA-08 | T1 | | In review | |
| T3 | Sign-in page and auth guard | R9, R10, R11, NFR4 | LA-08 | T2 | | In review | |
| T4 | Real-Time provider and lead/activity adapters | R16, R17, R18 | LA-11 | T2 | | In review | |
| T5 | Leads list API and page | R12, R13, R18 | LA-09 | T3, T4 | | In review | |
| T6 | Lead Details API and read-only page | R14, R15, R18 | LA-10 | T5 | | In review | |
| T7 | Lead Analysis page shell | R1, R15 | LA-01 | T6 | | In review | |
| T8 | Versioned rules: Snapshot, Fit, Activity | R2, R3a, R3b | LA-02, LA-03, LA-12 | T4, T7 | | In review | |
| T9 | Limited-data gate and unapproved activity sources | LA-14, LA-15 | LA-14, LA-15 | T8 | | Not started | |
| T10 | AI gateway: redaction, grounding, model stub | R4, R5, NFR3 | LA-06, LA-04 | T9 | | Not started | |
| T11 | AI sections, next best action, Accept/Dismiss | R5, R6 | LA-04, LA-13, LA-05 | T10 | | Not started | |
| T12 | Analysis cache, Refresh, 15-minute freshness, 3-second load | R7, R8, NFR1, NFR2 | LA-07, LA-16 | T11 | | Not started | |
| T13 | Flag wrong AI statement and session audit | LA-17, LA-18 | LA-17, LA-18 | T11 | | Not started | |
| T14 | NFR checks, coverage gate, localhost demo | NFR1, NFR2, NFR3, NFR4 | LA-06, LA-07, LA-08 | T12, T13 | | Not started | |

Status values: `Not started` · `In progress` · `In review` · `Done` · `Blocked`

## 2. Task details

### T1 — Scaffold Angular, Python, session store and CI

| Field | Value |
|---|---|
| Requirements | Principles §2, §3.1, §5, §6 |
| Story | Foundation for LA-01–LA-18 |
| Depends on | — |
| Design reference | `design.md` §3, §4, §5, §13 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T1-scaffold` |

**Objective:** A localhost Angular 20 app and Python 3.13 backend start, CI runs lint/test/build, and an in-memory session store exists with no persistent database.

**Files likely touched:**
- `frontend/` Angular app, routing shell
- `backend/app/` package, `backend/app/store/`
- `.github/workflows/ci.yml`
- `frontend/package.json`, `backend/requirements.txt`

**Implementation notes:**
- Follow `design.md` ADR-1 and ADR-3: localhost only, no MongoDB, no files for Real-Time data.
- Keep frontend components, services, models and routing separate.
- Keep backend handlers, services, integrations and store separate.
- CI must match principles §6: Node and Python setup, lint, unit tests, frontend build, backend compile/tests. No deploy step.

**Tests to add (from acceptance criteria):**
- [ ] Backend starts and `GET /api/session` without a cookie returns 401
- [ ] Session store can put and clear an in-memory record; process data is not written to disk
- [ ] CI workflow runs frontend lint/test/build and backend lint/tests

**Definition of done:**
- [ ] Code follows `.cursor/rules/project-principles.mdc` and `design.md`
- [ ] Tests for every listed acceptance criterion; all tests pass locally and in CI
- [ ] Lint, security and coverage gates pass
- [ ] No secrets, no real personal data in code, tests or fixtures
- [ ] PR references task and requirement IDs, labelled `ai-assisted` if applicable
- [ ] PR records AI tool, model and what the human changed
- [ ] Peer review approved (G4)
- [ ] Spec and traceability matrix updated if anything changed

**Agent prompt:**
```
Implement task T1 only, following .cursor/rules/project-principles.mdc and design.md.
Scaffold Angular 20 and Python 3.13 for localhost, add the in-memory session store, and add GitHub Actions CI with no deploy.
First write the tests listed in tasks.md T1, then the code.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T2 — Auth service, session APIs, in-memory token store

| Field | Value |
|---|---|
| Requirements | R9 (R9.AC1, R9.AC2), R10 (R10.AC1, R10.AC2), R11 (R11.AC1), NFR4 (NFR4.AC1) |
| Story | LA-08 · Zoho FC1-T1 |
| Depends on | T1 |
| Design reference | `design.md` §4 Auth service, Session store; §6 Session APIs; §8; ADR-2, ADR-8 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T2-auth-session` |

**Objective:** The backend can create, read and clear a session. The PlayClay token stays in server memory. The password is never stored. Empty credentials never call the Authentication Service.

**Files likely touched:**
- `backend/app/api/session.py`
- `backend/app/services/auth.py`
- `backend/app/store/session_store.py`
- `backend/tests/test_session.py`

**Implementation notes:**
- `POST /api/session`, `GET /api/session`, `DELETE /api/session` as in `design.md` §6.
- Set an HttpOnly cookie with an opaque session id. Never return the token.
- If Q7 is still open, put the Authentication Service behind an adapter interface and use a test double. Do not invent the PlayClay contract.
- `DELETE /api/session` clears token, cache, decisions, flags and audit for that session.

**Tests to add (from acceptance criteria):**
- [x] R9.AC1 — valid credentials create a session and do not return the token
- [x] R9.AC2 — empty user name or password returns 400 and does not call the Authentication Service
- [x] R10.AC1 — rejected credentials return 401
- [x] R10.AC2 — Authentication Service failure returns 503
- [x] R11.AC1 — expired or missing session returns 401
- [x] NFR4.AC1 — password and token are absent from responses, code constants and logs

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T2 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R9.AC1, R9.AC2, R10.AC1, R10.AC2, R11.AC1 and NFR4.AC1 from requirements.md, then the code.
Do not invent the PlayClay Authentication Service contract. If Q7 is open, use an adapter and a test double.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T3 — Sign-in page and auth guard

| Field | Value |
|---|---|
| Requirements | R9 (R9.AC1, R9.AC2), R10 (R10.AC1, R10.AC2), R11 (R11.AC1, R11.AC2), NFR4 (NFR4.AC1) |
| Story | LA-08 · Zoho FC1-T1 |
| Depends on | T2 |
| Design reference | `design.md` §4 Sign-in page, Auth guard; §6 UI `/sign-in`; §8 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T3-sign-in-ui` |

**Objective:** A rep can sign in from `/sign-in`. Failures stay on that page. Unsigned or expired access to any other route returns to Sign in with no lead data shown.

**Files likely touched:**
- `frontend/src/app/pages/sign-in/`
- `frontend/src/app/guards/auth.guard.ts`
- `frontend/src/app/services/session.service.ts`
- `frontend/src/app/app.routes.ts`

**Implementation notes:**
- Empty fields: ask for both; do not call the API.
- Failed sign-in message must not reveal whether the user name or password was wrong.
- Unavailable service: say sign-in is unavailable and to try again later.
- Do not store user name, password or token in browser storage.
- Direct open of `/leads/{id}/analysis` while signed out goes to Sign in.

**Tests to add (from acceptance criteria):**
- [x] R9.AC1 — successful sign-in navigates to Leads
- [x] R9.AC2 — empty fields show a prompt and send no request
- [x] R10.AC1 — failed sign-in stays on Sign in and shows no lead data
- [x] R10.AC2 — unavailable service shows the retry-later message
- [x] R11.AC1 — expired session on any page opens Sign in with no lead data
- [x] R11.AC2 — unsigned `/leads/L/analysis` opens Sign in
- [x] NFR4.AC1 — browser storage contains no user name, password or token

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T3 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R9.AC1, R9.AC2, R10.AC1, R10.AC2, R11.AC1, R11.AC2 and NFR4.AC1 from requirements.md, then the code.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T4 — Real-Time provider and lead/activity adapters

| Field | Value |
|---|---|
| Requirements | R16 (R16.AC1, R16.AC2), R17 (R17.AC1), R18 (R18.AC1, R18.AC2) |
| Story | LA-11 · Zoho FC1-T4 |
| Depends on | T2 |
| Design reference | `design.md` §4 Lead adapter, Activity adapter, Real-Time provider; §7 data modes; ADR-4, ADR-9 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T4-data-adapters` |

**Objective:** Lead and activity data can be loaded for a signed-in session from the Real-Time provider, with PlayClay adapters stubbed behind interfaces until official contracts exist. Failures are reported; values are never invented.

**Files likely touched:**
- `backend/app/integrations/leads.py`
- `backend/app/integrations/activities.py`
- `backend/app/integrations/realtime.py`
- `backend/tests/fixtures/realtime/`
- `backend/tests/test_adapters.py`

**Implementation notes:**
- Lead data only through the lead adapter. Activity data only through the activity adapter.
- Send the session token on PlayClay calls. Do not log the token or Real-Time lead records.
- If Q8 is open, do not invent PlayClay URLs or fields. Real-Time fixtures are the demo source and must be labelled `dataMode=realtime`.
- Fixtures are synthetic. No real customer data.

**Tests to add (from acceptance criteria):**
- [x] R16.AC1 — lead requests go through the lead adapter with the session token
- [x] R16.AC2 — rejected token is treated as an expired session
- [x] R17.AC1 — activity requests go through the activity adapter with the session token
- [x] R18.AC1 — activity failure still allows lead data to be returned, with an activity error
- [x] R18.AC2 — lead failure returns no leads and a leads error
- [ ] Real-Time data is not written to files, and fixtures contain no real personal data

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T4 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R16.AC1, R16.AC2, R17.AC1, R18.AC1 and R18.AC2 from requirements.md, then the code.
Do not invent PlayClay API contracts. Use the Real-Time provider and synthetic fixtures while Q8 is open.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T5 — Leads list API and page

| Field | Value |
|---|---|
| Requirements | R12 (R12.AC1–R12.AC4), R13 (R13.AC1), R18 (R18.AC2) |
| Story | LA-09 · Zoho FC1-T2 |
| Depends on | T3, T4 |
| Design reference | `design.md` §4 Leads page; §6 `GET /api/leads`; §6 UI `/leads` |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T5-leads-list` |

**Objective:** A signed-in rep sees permitted leads with name, company, status, source, owner and created date, and can open Lead Details from a row.

**Files likely touched:**
- `backend/app/api/leads.py`
- `frontend/src/app/pages/leads/`
- `frontend/src/app/services/leads.service.ts`
- `frontend/src/app/models/lead.ts`

**Implementation notes:**
- Show only leads returned for the session.
- Missing column values stay empty.
- Empty list: "There are no leads to show".
- Lead API failure: "Leads could not be loaded"; no rows.
- Selecting a lead routes to `/leads/{id}`.

**Tests to add (from acceptance criteria):**
- [x] R12.AC1 — returned leads show the six columns
- [x] R12.AC2 — empty result shows the no-leads message
- [x] R12.AC3 — missing column value is empty, not invented
- [x] R12.AC4 — a lead not returned for the token is not listed
- [x] R13.AC1 — selecting lead L opens Lead Details for L
- [x] R18.AC2 — lead source failure shows the error and lists no leads

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T5 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R12.AC1, R12.AC2, R12.AC3, R12.AC4, R13.AC1 and R18.AC2 from requirements.md, then the code.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T6 — Lead Details API and read-only page

| Field | Value |
|---|---|
| Requirements | R14 (R14.AC1–R14.AC3), R15 (R15.AC1), R18 (R18.AC1) |
| Story | LA-10 · Zoho FC1-T3 |
| Depends on | T5 |
| Design reference | `design.md` §4 Lead Details page; §6 lead and activities APIs; §6 UI `/leads/{id}` |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T6-lead-details` |

**Objective:** Lead Details shows the lead record and activity history read-only, with **Analyse lead**, and shows no data when the lead is missing or not permitted.

**Files likely touched:**
- `backend/app/api/leads.py`
- `frontend/src/app/pages/lead-details/`
- `frontend/src/app/services/activities.service.ts`

**Implementation notes:**
- No edit, convert, log-activity or quote controls.
- No activities: history says there is no activity.
- Activities failure with lead success: show fields and say activity could not be loaded.
- Missing or forbidden lead: "lead is not available"; no lead fields.

**Tests to add (from acceptance criteria):**
- [x] R14.AC1 — fields, history and Analyse lead are shown
- [x] R14.AC2 — no edit, convert, log-activity or quote control exists
- [x] R14.AC3 — no activities shows the no-activity history message
- [x] R15.AC1 — missing or forbidden lead shows not available and no lead data
- [x] R18.AC1 — activity failure still shows lead fields and an activity error

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T6 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R14.AC1, R14.AC2, R14.AC3, R15.AC1 and R18.AC1 from requirements.md, then the code.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T7 — Lead Analysis page shell

| Field | Value |
|---|---|
| Requirements | R1 (R1.AC1, R1.AC2, R1.AC3), R15 |
| Story | LA-01 · Zoho FC1-T5 |
| Depends on | T6 |
| Design reference | `design.md` §4 Lead Analysis page; §6 `GET /api/leads/{id}/analysis`; §6 UI `/leads/{id}/analysis` |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T7-analysis-shell` |

**Objective:** **Analyse lead** opens `/leads/{id}/analysis` with six independently loading sections. A missing section says no data. A forbidden lead shows no analysis.

**Files likely touched:**
- `backend/app/api/analysis.py`
- `frontend/src/app/pages/lead-analysis/`
- `frontend/src/app/sections/` placeholders for the six sections

**Implementation notes:**
- Sections: Snapshot, Fit, Activity, AI summary, Risks and gaps, Next best action.
- Each section loads on its own.
- One analysis page per lead.
- Forbidden or missing lead: no analysis payload.

**Tests to add (from acceptance criteria):**
- [x] R1.AC1 — Analyse lead opens `/leads/L/analysis` with all six sections
- [x] R1.AC2 — one empty section says no data; the other five still show
- [x] R1.AC3 — forbidden lead shows no analysis
- [x] Unsigned access still follows R11 and opens Sign in

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T7 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R1.AC1, R1.AC2 and R1.AC3 from requirements.md, then the code.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T8 — Versioned rules: Snapshot, Fit, Activity

| Field | Value |
|---|---|
| Requirements | R2 (R2.AC1–R2.AC3), R3a (R3a.AC1, R3a.AC2), R3b (R3b.AC1–R3b.AC3), LA-12 Snapshot ACs |
| Story | LA-02, LA-03, LA-12 · Zoho FC1-T6, FC1-T7, FC1-T8 |
| Depends on | T4, T7 |
| Design reference | `design.md` §4 Rules engine, Snapshot, Fit, Activity; §10; ADR-5 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T8-rules-engine` |

**Objective:** Snapshot, Fit and Activity are computed in backend code from a versioned rules set. The page shows the rules version. Missing activity and incomplete data are shown honestly.

**Files likely touched:**
- `backend/app/rules/`
- `backend/app/services/analysis.py`
- `frontend/src/app/sections/snapshot/`
- `frontend/src/app/sections/fit/`
- `frontend/src/app/sections/activity/`

**Implementation notes:**
- AI is not used for these three sections.
- Same data + same version ⇒ identical Fit and Activity.
- ICP criterion with no PlayClay data: **Not available**.
- No activities: **No activity yet**.
- Completeness &lt; 100% when a required field is missing; name each missing field.
- Snapshot shows status, source, owner, lead age, completeness. Missing Snapshot fields stay empty.
- If Q1 or Q2 is open, keep ICP and completeness lists in configuration and stop rather than inventing business values.

**Tests to add (from acceptance criteria):**
- [x] R2.AC1 — Fit and Activity are produced by rules version V and the page shows V
- [x] R2.AC2 — two runs with the same data and version match
- [x] R2.AC3 — missing ICP criterion data shows Not available
- [x] R3a.AC1 — no activities shows No activity yet
- [x] R3a.AC2 — at least one activity does not show No activity yet
- [x] R3b.AC1 — missing completeness field ⇒ below 100% and field named
- [x] R3b.AC2 — all completeness fields filled ⇒ 100%
- [x] R3b.AC3 — a missing field is not shown as having a value
- [x] LA-12 — Snapshot values match source data; missing Snapshot field stays empty

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T8 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R2.AC1–R2.AC3, R3a.AC1–R3a.AC2, R3b.AC1–R3b.AC3 and the LA-12 Snapshot criteria, then the code.
Do not invent ICP or completeness field lists. If Q1 or Q2 is open, stop and ask.
Run the tests and lint before finishing.
```

---

### T9 — Limited-data gate and unapproved activity sources

| Field | Value |
|---|---|
| Requirements | LA-14 ACs, LA-15 ACs |
| Story | LA-14, LA-15 · Zoho FC1-T14, FC1-T15 |
| Depends on | T8 |
| Design reference | `design.md` §4 Limited-data gate; §7; ADR-7 |
| Estimated size | S (≤ 1 day) |
| Branch | `feature/T9-limited-data-sources` |

**Objective:** Sparse leads are labelled **limited data** with a find-out list and no AI call. Unapproved-source activities are shown, warned, and excluded from AI input.

**Files likely touched:**
- `backend/app/services/limited_data.py`
- `backend/app/services/analysis.py`
- `frontend/src/app/pages/lead-analysis/`
- `frontend/src/app/sections/activity/`

**Implementation notes:**
- Limited data when fewer than N key fields are filled, or there is no approved activity.
- Proposed key fields: role, company size, need, timeline, budget, decision maker. N and approved-source list are TBD (D2, D3). If still open, stop and ask rather than inventing N.
- Unapproved activities still count as contact and trigger the warning.

**Tests to add (from acceptance criteria):**
- [ ] LA-14 — fewer than N key fields ⇒ limited data, empty key fields listed, no speculative AI text
- [ ] LA-14 — no approved activity ⇒ limited data
- [ ] LA-14 — sparse data ⇒ no AI involvement
- [ ] LA-15 — unapproved activity is shown, warning is shown, activity is excluded from AI input

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T9 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for the LA-14 and LA-15 acceptance criteria in stories.md, then the code.
If N or the approved activity-source list is still TBD, stop and ask.
Run the tests and lint before finishing.
```

---

### T10 — AI gateway: redaction, grounding, model stub

| Field | Value |
|---|---|
| Requirements | R4 / NFR3 (NFR3.AC1), R5 (R5.AC2, R5.AC3) |
| Story | LA-06, LA-04 · Zoho FC1-T11, FC1-T9 |
| Depends on | T9 |
| Design reference | `design.md` §4 AI gateway; §7; §9; ADR-6 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T10-ai-gateway` |

**Objective:** The AI gateway sends only allowed non-personal fields, drops unlinkable or unsupported statements, and never calls the model when limited data applies.

**Files likely touched:**
- `backend/app/ai/gateway.py`
- `backend/app/ai/redact.py`
- `backend/app/ai/grounding.py`
- `backend/app/ai/prompts/v1/`
- `backend/tests/test_ai_gateway.py`

**Implementation notes:**
- Strip name, email, phone, IP, gender, and title with company.
- Gender, email and phone are never sent.
- Runtime model is TBD (D1, Q4). Use a stub that returns fixture statements until the runtime is confirmed. Do not invent a provider integration.
- Unlinkable statements are omitted. Facts not in the source payload are omitted.

**Tests to add (from acceptance criteria):**
- [ ] NFR3.AC1 — outbound model request contains no name, email, phone, IP, gender, or title with company
- [ ] R5.AC2 — unlinkable statement is not returned
- [ ] R5.AC3 — fact not in source data is not returned
- [ ] Limited-data input does not call the model
- [ ] Unapproved-source activity is absent from the model input

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T10 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for NFR3.AC1, R5.AC2 and R5.AC3 from requirements.md, then the code.
Do not invent the AI runtime. If D1 or Q4 is open, use a stub and synthetic fixtures.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T11 — AI sections, next best action, Accept/Dismiss

| Field | Value |
|---|---|
| Requirements | R5 (R5.AC1–R5.AC3), R6 (R6.AC1–R6.AC3), LA-13 ACs |
| Story | LA-04, LA-13, LA-05 · Zoho FC1-T9, FC1-T13, FC1-T10 |
| Depends on | T10 |
| Design reference | `design.md` §4 AI sections; §6 next-action API; §7 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T11-ai-sections` |

**Objective:** The analysis page shows grounded AI summary, risks and gaps, and one next best action. The rep can accept or dismiss it, and the decision is stored in session memory.

**Files likely touched:**
- `frontend/src/app/sections/ai-summary/`
- `frontend/src/app/sections/risks-gaps/`
- `frontend/src/app/sections/next-best-action/`
- `backend/app/api/analysis.py`
- `backend/app/services/decisions.py`

**Implementation notes:**
- Every shown AI statement has a source link.
- Risks with no evidence are not asserted.
- Next action is exactly one item from the approved list, with a source-linked reason and no email text, call script or wording.
- If Q3 is open, stop rather than inventing the next-step list.
- Accept/Dismiss does not write to PlayClay.
- If logging fails, tell the rep the decision was not saved.

**Tests to add (from acceptance criteria):**
- [ ] R5.AC1 — every summary statement has a source link to the lead's field or record
- [ ] R5.AC2 — unlinkable statement is not shown
- [ ] R5.AC3 — fact not in data is not shown
- [ ] LA-13 — evidenced risk is shown with a source link; unsupported risk is not asserted
- [ ] R6.AC1 — Accept logs Accepted with rep, lead, action and timestamp
- [ ] R6.AC2 — Dismiss logs Dismissed with rep, lead, action and timestamp
- [ ] R6.AC3 — failed log tells the rep the decision was not saved
- [ ] Next action contains no email text, call script or suggested wording

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T11 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for R5.AC1–R5.AC3, R6.AC1–R6.AC3 and the LA-13 acceptance criteria, then the code.
If the next-step list (Q3) is open, stop and ask.
Run the tests and lint before finishing.
```

---

### T12 — Analysis cache, Refresh, 15-minute freshness, 3-second load

| Field | Value |
|---|---|
| Requirements | R7 / NFR2 (NFR2.AC1), R8 / NFR1 (NFR1.AC1), LA-16 ACs |
| Story | LA-07, LA-16 · Zoho FC1-T12, FC1-T16 |
| Depends on | T11 |
| Design reference | `design.md` §4 Analysis orchestrator; §6 Refresh API; §10 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T12-analysis-cache` |

**Objective:** Opening analysis uses the session cache, the page shows generated-at and rules version, Refresh regenerates, and a relevant change is reflected within 15 minutes.

**Files likely touched:**
- `backend/app/services/analysis.py`
- `backend/app/store/session_store.py`
- `frontend/src/app/pages/lead-analysis/`

**Implementation notes:**
- Cache is in-memory only (ADR-3).
- Page open reads cache when present and fresh.
- Refresh replaces the cache and updates generated-at.
- Detect change by comparing current lead/activity payload with the cached source payload, on open and on a timer no coarser than 15 minutes.
- Training defaults 3 seconds and 15 minutes remain provisional (Q5, Q6).

**Tests to add (from acceptance criteria):**
- [ ] NFR1.AC1 — cached analysis page load completes within 3 seconds
- [ ] NFR2.AC1 — after a lead or activity change, analysis reflects it within 15 minutes
- [ ] LA-16 — cached open shows last-generated time and rules version
- [ ] LA-16 — Refresh shows new analysis and an updated generated-at

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T12 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for NFR1.AC1, NFR2.AC1 and the LA-16 acceptance criteria, then the code.
Keep the cache in session memory only. Do not persist Real-Time data.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T13 — Flag wrong AI statement and session audit

| Field | Value |
|---|---|
| Requirements | LA-17 ACs, LA-18 ACs as constrained by ADR-3 |
| Story | LA-17, LA-18 · Zoho FC1-T17, FC1-T18 |
| Depends on | T11 |
| Design reference | `design.md` §4 Decision and flag service; §5 Audit; §6 Flag API; ADR-3; D7 |
| Estimated size | S (≤ 1 day) |
| Branch | `feature/T13-flags-audit` |

**Objective:** A rep can flag an AI statement in one click. Each generated analysis writes a session audit record with source references, rules version, model version, timestamp and flags. Session end clears those records.

**Files likely touched:**
- `backend/app/api/analysis.py`
- `backend/app/services/audit.py`
- `frontend/src/app/sections/ai-summary/`
- `frontend/src/app/sections/risks-gaps/`
- `frontend/src/app/sections/next-best-action/`

**Implementation notes:**
- Flag stores statement id, analysis id and timestamp in session memory.
- Audit stores source refs, not raw Real-Time lead dumps, and nothing in application logs.
- Do not implement 12-month persistent retention. ADR-3 and D7 defer that. Session clear covers demo erasure.
- Triage owner remains TBD (D5).

**Tests to add (from acceptance criteria):**
- [ ] LA-17 — one click records the flag against the statement and analysis
- [ ] LA-18 — generated analysis audit contains source refs, rules version, model version and timestamp
- [ ] LA-18 — a flag is stored with that analysis audit
- [ ] LA-18 / ADR-3 — session end removes that session's audit records
- [ ] Audit and logs contain no Real-Time lead payload and no token

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T13 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for the LA-17 and LA-18 acceptance criteria, constrained by ADR-3, then the code.
Do not add a persistent audit database. Keep audit in session memory and clear it at session end.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

### T14 — NFR checks, coverage gate, localhost demo

| Field | Value |
|---|---|
| Requirements | NFR1 (NFR1.AC1), NFR2 (NFR2.AC1), NFR3 (NFR3.AC1), NFR4 (NFR4.AC1) |
| Story | LA-06, LA-07, LA-08 |
| Depends on | T12, T13 |
| Design reference | `design.md` §9, §10, §11, §13 |
| Estimated size | M (≤ 1 day) |
| Branch | `feature/T14-nfr-demo` |

**Objective:** CI enforces coverage and privacy checks, the localhost demo path works end to end, and NFR evidence is recorded.

**Files likely touched:**
- `.github/workflows/ci.yml`
- `backend/tests/test_nfr.py`
- `frontend` e2e or integration specs
- `README.md` local run notes

**Implementation notes:**
- Coverage target 90%.
- Inspect code, browser storage and logs for user name, password and token.
- Confirm model requests contain no lead personal data.
- Confirm Real-Time data is not written to files, browser storage or Git.
- No production deploy.

**Tests to add (from acceptance criteria):**
- [ ] NFR1.AC1 — cached analysis load within 3 seconds
- [ ] NFR2.AC1 — change reflected within 15 minutes
- [ ] NFR3.AC1 — model/outbound requests contain no personal-data fields
- [ ] NFR4.AC1 — no user name, password or token in code, browser storage or logs
- [ ] End-to-end: Sign in → Leads → Lead Details → Analyse lead
- [ ] Coverage gate ≥ 90%

**Definition of done:** as T1.

**Agent prompt:**
```
Implement task T14 only, following .cursor/rules/project-principles.mdc and design.md.
First write tests for NFR1.AC1, NFR2.AC1, NFR3.AC1 and NFR4.AC1 from requirements.md, then the remaining checks.
Do not add deployment. Keep the app on localhost.
Run the tests and lint before finishing. If the spec is unclear, stop and ask.
```

---

## 3. PR description template

```
## <Task ID>: <title>
Story: <STORY-ID> · Requirements: <R-IDs>
What: <summary of the change>
Tests: <number added / updated, all passing>
AI assistance: <tool, model> drafted <what> from tasks.md#<Task ID>
Human changes: <what the developer changed or fixed>
Reviewer: <name>
```

## 4. Progress log

| Date | Task | Note (blockers, spec changes, decisions) |
|---|---|---|
| 2026-12-22 | — | Task breakdown drafted from `design.md` v1.1. G2 and G3 are still unapproved. Open questions Q1–Q8 and D1–D7 can block T2, T4, T8, T9, T10 and T11. |
| 2026-12-22 | T1 | Scaffold implemented after an explicit request to proceed without recorded G2/G3 signatures. Approval tables were left unsigned. |
| 2026-12-22 | T2, T3 | Login page, session APIs and PlayClay adapter implemented from the screenshot and `QA_PlayClay_Login_Service.docx`. Q7 is answered for the login contract; token lifetime is still unspecified, so the local session TTL is 60 minutes. |
| 2026-12-22 | T4, T5 | Leads list page and PlayClay leads adapter implemented from the screenshot and `PlayClay_Leads_List_API_Service.docx`. Activity adapter remains for a later task. |
| 2026-12-22 | T4, T6 | Lead Details page, lead details adapter and activity adapter implemented from `PlayClay_Lead_Details_Service.docx` and `PlayClay_Activity_Service.docx`. Activity record fields remain as observed live fields because the activity document leaves them to be confirmed. |
| 2026-12-22 | T7 | Analyse lead opens `/leads/{id}/analysis` with the six sections. Lead details are handed over in memory and by route id. Fit, AI summary, Risks and gaps, and Next best action stay empty until later tasks. |
| 2026-12-22 | T8 | Fit uses ICP rules v1.0 from `ICP rules- Lead Analysis Fit.docx`. Completeness uses only email, enquiry source, rating, company name and status. |

## 5. Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-12-22 | Task draft | Initial breakdown of `design.md` v1.1 into T1–T14 |
