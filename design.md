# Design — Lead Analysis

<!--
SDD · Owner: Developer / Tech lead · Gate G3 (Tech lead)
Purpose: HOW the requirements will be met. Detailed enough for an agent to implement task by task;
not so detailed that it becomes the code.
Rules:
  - Only start after requirements.md is approved (G2).
  - Every component and interface maps to requirement IDs.
  - Follow principles.md; record any deviation as a decision (section 12).
  - Humans approve the design before any implementation task starts.
Sources used for this draft:
  - Zoho Projects FDE Capstone (SR-2): LA-01 to LA-18 / FC1-T1 to FC1-T18
  - .cursor/rules/project-principles.mdc v1.1
  - requirements.md v1.1 (Draft) for requirement IDs already traced on those stories
-->

| Field | Value |
|---|---|
| Spec ID | `SPEC-lead-analysis` |
| Requirements | `requirements.md` (v1.1, Draft — G2 not yet approved) |
| Stories | Zoho Projects **FDE Capstone**: LA-01–LA-18 |
| Principles | `.cursor/rules/project-principles.mdc` v1.1 |
| Author | |
| Tech lead (approver) | |
| Status | Draft |
| Version | 1.1 |
| Last updated | 2026-12-22 |

## 1. Overview

Lead Analysis is a separate localhost web application. A sales rep signs in with a PlayClay account, opens a permitted lead, and selects **Analyse lead**. One page shows six sections: Snapshot, Fit, Activity, AI summary, Risks and gaps, and Next best action.

The main design choice is a thin Angular 20 UI over a Python 3.13 backend. The backend is the only component that talks to PlayClay, holds the authorisation token, runs versioned rules, and calls the AI runtime. Snapshot, Fit and Activity are computed in code. The three AI sections are generated ahead of time, grounded, source-linked, and served from an in-memory session cache so the page can open quickly.

Real-Time lead and activity data is used for the demo when live PlayClay APIs are unavailable. That data stays in process memory for the active session and is cleared when the session ends. PlayClay remains the system of record. The app is read-only.

## 2. Requirements covered

| Requirement | Story | Covered by (component / section) |
|---|---|---|
| R1 | LA-01 | Lead Analysis page, analysis API (§4, §6) |
| R2 | LA-02 | Rules engine: Fit and Activity (§4, §7 not used) |
| R3a | LA-03 | Activity section: "No activity yet" (§4, §8) |
| R3b | LA-03, LA-12 | Snapshot completeness (§4, §5) |
| R4 / NFR3 | LA-06 | AI gateway redaction (§7, §9) |
| R5 | LA-04 | AI summary + grounding filter (§7) |
| R6 | LA-05 | Next best action + decision log (§6, §7) |
| R7 / NFR2 | LA-07, LA-16 | Analysis cache refresh within 15 minutes (§10) |
| R8 / NFR1 | LA-07, LA-16 | Cached analysis load within 3 seconds (§10) |
| R9 | LA-08 | Sign-in page and auth service (§6, §8) |
| R10 | LA-08 | Sign-in failure and unavailable states (§8) |
| R11 / NFR4 | LA-08 | Session guard; token never in browser (§6, §9) |
| R12 | LA-09 | Leads page (§6) |
| R13 | LA-09 | Lead row opens Lead Details (§6) |
| R14 | LA-10 | Read-only Lead Details (§6) |
| R15 | LA-10, LA-01 | Not found / not permitted (§8) |
| R16 | LA-11 | Lead Information adapter (§4, §6) |
| R17 | LA-11 | Activities adapter (§4, §6) |
| R18 | LA-11 | Partial failure handling (§8) |
| Intent: Snapshot fields | LA-12 | Snapshot section (§4) |
| Intent: Risks and gaps | LA-13 | Risks and gaps section (§7) |
| Intent: limited data | LA-14 | Limited-data gate (§7, §8) |
| Intent: unapproved sources | LA-15 | Activity display vs AI input filter (§7) |
| Intent: cache metadata / Refresh | LA-16 | Analysis header and refresh API (§6, §10) |
| Intent: flag wrong statement | LA-17 | Flag API and audit (§6, §7) |
| Intent: AI audit | LA-18 | Session audit store (§5, §9, ADR-3) |

## 3. Architecture

```mermaid
flowchart LR
  Rep[Rep browser Angular 20] --> UI[Pages and six sections]
  UI --> API[Python 3.13 backend]
  API --> Auth[Auth service]
  API --> Leads[Lead service]
  API --> Acts[Activity service]
  API --> Rules[Versioned rules engine]
  API --> Orch[Analysis orchestrator]
  Orch --> AI[AI gateway]
  Auth --> PCAuth[PlayClay Authentication Service]
  Leads --> PCLead[PlayClay Lead Information API]
  Acts --> PCAct[PlayClay Activities API]
  Leads --> RT[Real-Time session provider]
  Acts --> RT
  API --> Mem[(In-memory session store)]
  Orch --> Mem
  AI --> Model[Approved AI runtime TBD]
```

**Key flows:**

1. **Sign in (LA-08).** The rep submits a user name and password. Empty fields never leave the browser. The backend calls the Authentication Service, stores the token in session memory, and sets an HttpOnly cookie with an opaque session id. Success opens Leads. Failure or an unavailable service keeps the rep on Sign in.
2. **Find and inspect a lead (LA-09, LA-10, LA-11).** Leads lists only records returned for that token. Selecting a row opens read-only Lead Details. Lead fields come from the lead adapter; activities come from the activity adapter. A failed source is named; successful data still shows.
3. **Open analysis (LA-01, LA-07, LA-16).** **Analyse lead** opens `/leads/{id}/analysis`. The page reads the session cache when it is fresh. Each section loads independently. The header shows generated-at, rules version, limited-data state, and Refresh.
4. **Build analysis (LA-02, LA-03, LA-12, LA-14, LA-15).** Rules compute Snapshot, Fit and Activity. If data is limited, AI is skipped. Otherwise the AI gateway receives redacted fields, approved-source activities only, and returns source-linked statements. Unlinkable statements are dropped.
5. **Rep decision and flag (LA-05, LA-17, LA-18).** Accept or Dismiss is stored with rep, lead, action and timestamp. A one-click flag is stored against the statement. Neither action writes to PlayClay.
6. **Session end.** Token, Real-Time data, cache, decisions, flags and audit records are cleared from memory.

## 4. Components

| Component | Responsibility | Inputs → Outputs | Requirements | New / changed / existing |
|---|---|---|---|---|
| Sign-in page | Collect credentials; show failure states | Form → session create | R9, R10 | New |
| Auth guard | Block unsigned or expired access | Route → Sign in | R11 | New |
| Leads page | List permitted leads; empty/error states | Lead list → row select | R12, R13, R18 | New |
| Lead Details page | Read-only record, history, Analyse lead | Lead + activities → analysis route | R14, R15, R18 | New |
| Lead Analysis page | Six independent sections, header, Refresh | Analysis payload → UI | R1, R7, R8 | New |
| Snapshot section | Status, source, owner, age, completeness | Lead → Snapshot view | R3b, LA-12 | New |
| Fit section | Field-by-field ICP match | Lead + ICP rules → Fit view | R2 | New |
| Activity section | Timeline, channel trend, no-activity, source warning | Activities → Activity view | R2, R3a, LA-15 | New |
| AI summary section | Grounded statements with source links and Flag | AI statements → UI | R5, LA-17 | New |
| Risks and gaps section | Grounded risks; omit unsupported claims | AI statements → UI | LA-13, R5 | New |
| Next best action section | One action, reason, Accept/Dismiss | Recommendation + decision | R6 | New |
| Auth service | Verify credentials; never store password | Credentials → session | R9, R10, NFR4 | New |
| Lead adapter | Lead data only from Lead Information API or Real-Time stand-in | Token → leads | R16 | New |
| Activity adapter | Activity data only from Activities API or Real-Time stand-in | Token + lead id → activities | R17 | New |
| Real-Time provider | Session fixtures when live APIs are unavailable | Session → lead/activity data | Principles 3.5, 3.6 | New |
| Rules engine | Versioned Snapshot, Fit, Activity, completeness | Lead + activities → code sections | R2, R3a, R3b | New |
| Limited-data gate | Skip AI; list empty key fields | Lead + activities → limited flag | LA-14 | New |
| Analysis orchestrator | Cache, refresh, independent section assembly | Sources → Analysis | R1, R7, R8, LA-16 | New |
| AI gateway | Redact, call model, validate grounding | Allowed fields → statements | R4, R5, LA-06 | New |
| Decision and flag service | Record Accept/Dismiss and flags | Rep action → session log | R6, LA-17, LA-18 | New |
| Session store | In-memory token, cache, decisions, audit | Session id → runtime state | NFR4, principles 3.6 | New |

Frontend components, services, models and routing stay separate. Backend handlers, business logic, integrations and data access stay separate. Business rules live in the backend rules engine, not in Angular.

## 5. Data model

No persistent database. All entities below live in process memory for the session. Personal-data fields are marked and must not be logged or sent to the model.

| Entity | Field | Type | Required | Personal data? | Notes |
|---|---|---|---|---|---|
| Session | sessionId | string | Yes | No | Opaque id in HttpOnly cookie |
| Session | playClayToken | string | Yes | Yes (secret) | Server memory only; never returned to UI |
| Session | expiresAt | datetime | Yes | No | Lifetime TBD (Q7) |
| Session | repRef | string | Yes | Yes | Used for permission and decision logs; not written to app logs |
| Lead | id | string | Yes | No | PlayClay or Real-Time id |
| Lead | name | string | No | Yes | Empty if missing; never invented |
| Lead | company | string | No | Yes | Empty if missing |
| Lead | status | string | No | No | |
| Lead | source | string | No | No | |
| Lead | owner | string | No | No | |
| Lead | createdDate | date | No | No | Used for lead age |
| Lead | title | string | No | Yes if shown with company | Title+company is personal data |
| Lead | email | string | No | Yes | Never sent to the model |
| Lead | phone | string | No | Yes | Never sent to the model |
| Lead | gender | string | No | Yes | Never sent to the model |
| Lead | ipAddress | string | No | Yes | Never sent to the model |
| Lead | icpFields | map | No | Depends | Exact fields TBD (Q1, Q8) |
| Lead | completenessFields | map | No | Depends | Exact fields TBD (Q2) |
| Activity | id | string | Yes | No | |
| Activity | leadId | string | Yes | No | |
| Activity | type | enum | Yes | No | email, call, meeting, note |
| Activity | occurredAt | datetime | No | No | |
| Activity | sourceApproved | boolean | Yes | No | Unapproved sources excluded from AI |
| Analysis | leadId | string | Yes | No | One analysis per lead per session |
| Analysis | generatedAt | datetime | Yes | No | Shown on the page |
| Analysis | rulesVersion | string | Yes | No | Shown on the page |
| Analysis | modelVersion | string | No | No | Empty when AI skipped |
| Analysis | dataMode | enum | Yes | No | `playclay` or `realtime` |
| Analysis | limitedData | boolean | Yes | No | |
| Analysis | snapshot / fit / activity | object | Yes | Snapshot may include name/company | Code sections |
| Analysis | aiSummary[] | statement | No | No | `{ text, sourceLink }` |
| Analysis | risksAndGaps[] | statement | No | No | `{ text, sourceLink }` |
| Analysis | nextBestAction | object | No | No | action, reason, sourceLinks |
| Decision | decision | enum | Yes | No | Accepted or Dismissed |
| Decision | repRef, leadId, action, timestamp | mixed | Yes | repRef yes | LA-05 |
| Flag | statementId, analysisId, timestamp | mixed | Yes | No | LA-17 |
| Audit | analysisId, sourceRefs, rulesVersion, modelVersion, timestamp, flags | mixed | Yes | Source refs only | No raw Real-Time lead dump in logs |

**Migrations:** none. There are no tables. Session memory is created at sign-in and discarded at session end or process stop. Rollback is process restart.

Real-Time fixtures used in tests are synthetic, contain no real customer data, and are not committed as captured production payloads.

## 6. Interfaces (APIs, events, UI)

Application localhost APIs. These are not PlayClay contracts. PlayClay URLs, request fields and timeouts stay TBD until taken from official documentation (Q7, Q8).

| Interface | Method / event | Request | Response | Errors | Requirements |
|---|---|---|---|---|---|
| Session | `POST /api/session` | user name, password | session state, no token | 400 empty; 401 failed; 503 unavailable | R9, R10 |
| Session | `GET /api/session` | cookie | signed-in flag | 401 | R11 |
| Session | `DELETE /api/session` | cookie | cleared | 401 | R11, principles 3.6 |
| Leads | `GET /api/leads` | cookie | lead rows | 401; 502 leads could not be loaded | R12, R16, R18 |
| Lead | `GET /api/leads/{id}` | cookie | lead record | 401; 404 not available | R14, R15, R16 |
| Activities | `GET /api/leads/{id}/activities` | cookie | activity list | 401; 404; 502 activity could not be loaded | R14, R17, R18 |
| Analysis | `GET /api/leads/{id}/analysis` | cookie | cached or new Analysis | 401; 404; partial section errors | R1, R8, LA-16 |
| Refresh | `POST /api/leads/{id}/analysis/refresh` | cookie | new Analysis | 401; 404; 502 | LA-16 |
| Next action | `POST /api/leads/{id}/analysis/next-action` | Accept or Dismiss | saved decision | 401; 404; 500 not saved | R6 |
| Flag | `POST /api/leads/{id}/analysis/flags` | statement id | saved flag | 401; 404; 500 | LA-17 |

**UI:**

| Route | Entry | Loading | Empty | Error |
|---|---|---|---|---|
| `/sign-in` | App start, guard, expiry | Submitting | — | Failed or unavailable; stay on page |
| `/leads` | Successful sign-in | Loading list | No leads to show | Leads could not be loaded |
| `/leads/{id}` | Lead row | Loading record/history | No activity | Lead not available; activity could not be loaded |
| `/leads/{id}/analysis` | Analyse lead | Per-section loading | Section has no data; limited data | Lead not available; Refresh failure |

Lead Details has no edit, convert, log-activity or quote controls.

## 7. AI components

Three model-backed outputs: AI summary, Risks and gaps, Next best action. Snapshot, Fit and Activity never call the model.

| Item | Detail |
|---|---|
| Purpose | Produce grounded AI summary, risks and gaps, and one next best action for the signed-in rep |
| Model / environment | TBD. Principles list AI runtime as TBD. Stories propose Claude on Amazon Bedrock, unconfirmed (Q4, D1) |
| Prompt location & version | `backend/app/ai/prompts/v1/` once implementation starts; version recorded on Analysis |
| Input (grounding data) | Allowed lead and account fields, approved-source activities, enrichment stored in PlayClay. Strip name, email, phone, IP, gender, and title with company |
| Output contract | Statements `{ text, sourceLink }`; next action `{ action, reason, sourceLinks }` from the approved list only |
| Grounding rules | Only facts present in the input. Every statement and the reason cite a source id. Unlinkable statements are omitted. Summary training default: 120 words or fewer |
| Guardrails | No speculative text when limited data applies. No email text, call scripts or wording. Unapproved-source activities never enter the prompt. Missing facts are not invented |
| Human in the loop | Rep accepts or dismisses the next action. Rep can flag a wrong statement in one click. Flags go to a TBD triage owner |
| Failure handling | Invalid or ungrounded output → drop bad statements. If the model fails, AI sections say analysis could not be generated; code sections still show |
| Caching / refresh | Precompute on lead create/change; serve cache on open; Refresh regenerates; reflect changes within 15 minutes (training default) |
| Cost & latency budget | TBD. Page load target 3 seconds from cache (training default, Q5) |
| Evaluation | Golden Real-Time fixtures: grounded statements, empty data, unlinkable statement dropped, limited data skips AI, unapproved activity excluded |

Limited-data rule (LA-14): if fewer than N key fields are filled, or there is no approved activity, label the page **limited data**, list empty key fields as **find out on first contact**, and do not call the model. Proposed key fields: role, company size, need, timeline, budget, decision maker. N is TBD.

## 8. Error handling and edge cases

| Scenario | Expected behaviour | Requirement |
|---|---|---|
| Missing / empty data | Empty cells; no invented values; completeness &lt; 100% with missing fields named; "No activity yet"; limited-data label | R3a, R3b, R12, LA-12, LA-14 |
| Invalid input | Empty sign-in fields: ask for both; no Authentication Service call | R9 |
| Dependency unavailable / timeout | Sign-in unavailable message; leads/activity failure named; successful source still shown; timeout value TBD | R10, R18 |
| Permission denied | Lead not available; no lead data; analysis not shown | R15, R1 |
| Duplicate / concurrent updates | Refresh replaces the session cache for that lead; last successful generation wins | LA-16 |
| Expired or missing session | Sign in; no lead data on screen | R11 |
| Lead list empty | "There are no leads to show" | R12 |
| One analysis section empty | That section says no data; the other five still show | R1 |
| Decision log fails | Tell the rep the decision was not saved | R6 |
| Unapproved activity source | Show activity, warn the lead may have been contacted, exclude from AI | LA-15 |
| AI statement cannot be linked | Do not show the statement | R5, LA-13 |

## 9. Security and privacy

- **Authentication / authorisation:** PlayClay Authentication Service checks credentials. The backend keeps the token. Angular sends only the HttpOnly session cookie. Every data call is authorised with that session. Access follows PlayClay permissions for the token.
- **Personal data handled and where it flows:** Lead personal data may appear in the signed-in UI because the rep is allowed to see the lead. It must not be logged, stored in browser storage, written to files, or sent to the model. Only non-personal fields needed for the AI sections leave the backend toward the approved AI environment.
- **Secrets management:** Environment variables or an approved secrets mechanism. No credentials, tokens or passwords in code, frontend logs, or browser storage. Password is discarded after the Authentication Service call.
- **Threats considered and mitigations:** Token theft from the browser (token never sent to JS); session fixation/expiry (server session + guard); data leak via logs (structured logs without lead payloads); prompt leak of personal data (redaction filter); invented data after API failure (fail closed, show the error).

## 10. Performance, scalability and observability

| Concern | Design decision | Target (from NFRs) |
|---|---|---|
| Latency | Serve cached analysis on page open | Within 3 seconds (R8 / NFR1, training default) |
| Volume | Single-rep localhost demo; one analysis page per lead | Demo only; no production scale target |
| Caching | In-memory session cache; refresh on change, timer and Refresh | Reflect change within 15 minutes (R7 / NFR2, training default) |
| Logging / metrics / alerts | Structured local logs with correlation id; log API failures and timings; never log secrets, tokens or Real-Time lead records | Principles 3.9 |

## 11. Test strategy

| Level | What is tested | Requirements | Tooling |
|---|---|---|---|
| Unit | Rules engine, completeness, lead age, limited-data gate, redaction, grounding filter | R2, R3a, R3b, R4, R5, LA-12, LA-14 | `pytest`, Angular unit tests |
| Integration | Sign-in, guards, leads, details, analysis sections, Refresh, Accept/Dismiss, Flag | R1, R6, R9–R15, LA-16, LA-17 | Angular integration tests, `pytest` |
| Contract / API | Backend endpoints; PlayClay adapters against documented contracts once known; Real-Time provider | R16, R17, R18 | `pytest` |
| AI output | Schema, source links, empty data, unlinkable drop, no email wording, unapproved activity excluded | R5, R6, LA-13, LA-14, LA-15 | `pytest` with golden fixtures |
| UI / end-to-end | Sign in → Leads → Details → Analyse lead; empty, error, expired session | R1, R9–R15 | Angular tests |
| Non-functional | Cached load, 15-minute freshness, no token in browser/logs, no personal data in model requests | NFR1–NFR4 | Load check, log inspection, CI privacy check |

**Test data:** synthetic Real-Time data only. Generator location: `backend/tests/fixtures/realtime/`. Seed recorded in the test run. No real customer or personal data.

Every requirement ID has at least one test. Coverage target: 90%. Tests are not skipped to make CI pass.

## 12. Decisions and alternatives

| ID | Decision | Alternatives considered | Reason |
|---|---|---|---|
| ADR-1 | Angular 20 + Python 3.13 on localhost | Vanilla JS or React; production hosting | Principles stack and demo-only hosting |
| ADR-2 | Backend-for-frontend; PlayClay token stays on the server | Browser calls PlayClay with the token | NFR4 and principles forbid tokens in the browser |
| ADR-3 | Session-scoped in-memory cache, decisions, flags and audit | MongoDB or file persistence; 12-month audit store | Principles 3.6 forbid permanent storage of Real-Time data. LA-18 retention is deferred (D7) |
| ADR-4 | Real-Time provider when live PlayClay APIs are unavailable | Block the demo until APIs are approved | Principles 3.5 allow Real-Time responses for local demonstration; UI must label the data mode |
| ADR-5 | Code rules for Snapshot, Fit and Activity; AI only for three sections | AI for all six sections | R2 and stories LA-02, LA-12 |
| ADR-6 | Drop unlinkable AI statements | Show them with a warning | R5 and LA-04 / LA-13 |
| ADR-7 | Skip AI entirely when data is limited | Ask the model to speculate | LA-14 and principles: missing information must not be fabricated |
| ADR-8 | HttpOnly cookie with opaque session id | Store token in `sessionStorage` | Token must not be readable by frontend code |
| ADR-9 | Do not invent PlayClay contracts, ICP values, next-step list or AI runtime | Assume common CRM fields | Principles 3.5 and open questions Q1–Q8, D1 |

**Deviation from LA-18:** the story asks for audit retention up to 12 months and deletion on lead erasure. This design keeps audit in session memory for the demo and records that as ADR-3 until the PO confirms a persistent store that still respects the Real-Time data policy.

## 13. Rollout and rollback

- **Feature flag:** none for v1. Real-Time vs PlayClay mode is configuration, labelled in the UI.
- **Environments and promotion:** localhost only. GitHub Actions runs CI. No AWS or external hosting. No production promotion.
- **Rollback plan:** stop the local process; session memory is discarded. Revert the GitHub branch if a change fails review.
- **Monitoring after release:** local console logs, CI status, and manual demo checks against story acceptance criteria. No production monitoring.

## 14. Risks and open questions

| # | Item | Owner | Status |
|---|---|---|---|
| G2 | `requirements.md` is still Draft; G3 approval should wait for G2 | Product owner | Open |
| Q1 | ICP criteria and match values for Fit (R2) | PO | Open |
| Q2 | Completeness fields and percentage calculation (R3b) | PO | Open |
| Q3 | Fixed list of next steps (R6) | PO | Open |
| Q4 | Approved environment (R4) | PO | Open |
| Q5 | 3-second load: maximum or percentile (R8) | PO | Open |
| Q6 | Whether training defaults are acceptance thresholds | PO | Open |
| Q7 | Authentication Service contract and token lifetime (R9, R11) | Sponsor | Open |
| Q8 | PlayClay field lists and timeouts (R12, R14, R16–R18) | Sponsor | Open |
| D1 | AI runtime model | Sponsor / Tech lead | Open |
| D2 | N and final limited-data key fields | PO | Open |
| D3 | Approved activity sources | PO | Open |
| D4 | Duplicate definition for Risks and gaps | PO | Open |
| D5 | Flag triage owner | PO | Open |
| D6 | On-demand Refresh time limit | PO | Open |
| D7 | Whether any persistent audit store is allowed after the demo | PO / Tech lead | Open |

## 15. Approval — Gate G3

| Role | Name | Decision | Date |
|---|---|---|---|
| Tech lead | | | |
| Security reviewer (if personal data or AI) | | | |

## 16. Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-12-22 | Design draft | Initial design from FDE Capstone Zoho stories and project principles |
| 1.1 | 2026-12-22 | Design draft | Rewrote to the G3 design template; mapped every requirement and Zoho story; recorded principle deviations as ADRs |
