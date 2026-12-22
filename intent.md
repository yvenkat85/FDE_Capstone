Intent: Lead Analysis page, PlayClay
The purpose of this intent is to agree on the problem we are solving and the result we expect, before any build work starts. It sets direction, not detailed specifications; those will be written as testable stories in requirements.md and reviewed at G2.

1. Problem
Sales representatives need to prepare for first contact with a lead, but the information required to understand the lead's fit, engagement, intent and account context is spread across PlayClay. Lead fields, activities, emails, meetings and notes sit on different tabs, so before every first call a rep pieces the lead together by hand. When activity or lead data is incomplete, reps need to know what is missing rather than being presented with unsupported conclusions.

Reps: preparation takes time, and first contact is slower and less relevant.
Managers: they cannot easily see how well their team understands its leads.
A single, reliable lead-level view is needed to help reps understand the lead and decide on an appropriate next step. The analysis must be explainable, current, secure and quick to access.

2. Outcome
Before first contact, a rep signs in with their PlayClay account, opens a lead and selects Analyse lead. One page shows who the lead is, how well they fit, what they have done, what the risks are, and one recommended next step with the reason.

Every statement on the page is either computed from PlayClay data by versioned rules or linked to the PlayClay field or record it came from.
Reps can accept or dismiss the recommended next best action, and their decision is recorded.
The analysis reflects changes to the lead and its activities within 15 minutes.
The page loads within 3 seconds using cached analysis.
Users

Sales reps (primary): Prepare for first contact and pick the next step.
Managers: Coach reps and review lead quality.
3. Solution
We will deliver Lead Analysis as a separate web application that our team designs, builds and maintains in its own repository. PlayClay remains the system of record: our app only reads lead and activity information from it.

The rep reaches the analysis in four steps:

text
Copy
Sign in → Leads → Lead Details → Analyse lead → /leads/{id}/analysis
How the page is built

Code-based sections (Snapshot, Fit, Activity) are rendered by our own code from PlayClay data.
AI sections (AI summary, Risks and gaps, Next best action) are prepared in advance from the same data, stored in a cache.
When the rep opens the page, it reads from the cache so it appears quickly.
Pages that lead to the analysis

Page	Purpose
Sign in	Rep uses their PlayClay account. Failed sign-in shows a clear message; an expired session sends the rep back here.
Leads	List of leads the rep is allowed to see, with key columns such as name, company, status, source, owner and created date.
Lead Details	Read-only view of one lead's record and history, with the Analyse lead action.
Services the app uses

Service	What the app uses it for
Authentication Service	Checks the rep's PlayClay user name and password at sign-in and issues an authorisation token. The password is not stored.
Lead Information API	The only source of lead data for the Leads, Lead Details and Lead Analysis pages. Called with the rep's token.
Activities API	The only source of activity data (emails, calls, meetings, notes) for Lead Details and Lead Analysis. Called with the rep's token.
Technology: front end to be chosen from Vanilla JS, Angular or React.

4. Scope
In scope
Sign in

The rep signs in with their own PlayClay user name and password, checked by the Authentication Service.
A failed sign-in, or an unavailable sign-in service, shows a clear message and keeps the rep on the Sign in page.
An expired session, or opening any page without signing in, returns the rep to the Sign in page with no lead data shown.
Leads page

Lists the leads the Lead Information API returns for the signed-in rep, with name, company, status, source, owner and created date.
When there are no leads, the page says so. Missing values are left empty, never invented.
Selecting a lead opens its Lead Details page.
Lead Details page

Shows the lead's record and activity history, read-only, with the Analyse lead action.
There is no way to edit, convert, log activity or create a quote.
A lead that is not found or not permitted shows a message and no lead data.
Service integration

Lead data comes only from the Lead Information API, and activity data only from the Activities API, each called with the rep's authorisation token.
If a service fails or times out, the page says what could not be loaded, keeps showing what did load, and shows no invented data.
Lead Analysis access and page

Selecting Analyse lead on Lead Details opens /leads/{id}/analysis.
The page displays all six Lead Analysis sections.
There is one analysis page per lead.
Access follows the signed-in rep's PlayClay permissions: the app shows only the leads and activities that the APIs return for that rep's token.
Page sections (proposed, to confirm at G1)

#	Section	Made by	What it shows
1	Snapshot	Code	Status, source, owner, lead age, data completeness % with the missing fields named.
2	Fit	Code, versioned rules	Match against the Ideal Customer Profile (ICP), field by field. Criteria whose data PlayClay does not provide show "Not available".
3	Activity	Code, versioned rules	Timeline and recent trend by channel. "No activity yet" when there is none.
4	AI summary	AI, grounded	Short summary (training default: 120 words or fewer); every statement linked to its source.
5	Risks and gaps	AI, grounded	Missing data, no owner, stalled engagement (training default: no activity for 14 days), possible duplicates.
6	Next best action	AI, grounded; rep decides	One step from a fixed list, with a reason. The rep accepts or dismisses it.
Each section loads on its own. A section without data says so, and the others still show.
Code-based lead assessments

Fit and activity are computed from PlayClay data using versioned rules, not AI.
Activity and data completeness

A lead with no activity displays No activity yet.
Data completeness is displayed, with the missing fields named.
If fields required for completeness are missing, the completeness value is below 100%.
Missing information is not represented as known information.
AI summary and traceability

AI summary statements are limited to facts present in the lead's PlayClay data.
Each statement links to its supporting source. A statement that cannot be linked is not shown.
AI text is grounded only in PlayClay data: lead and account fields, logged activity, and enrichment data stored in PlayClay.
AI text is generated ahead of time and refreshed when relevant lead or activity changes occur.
AI outputs and their source data are logged for audit.
Only the fields needed for the AI sections are sent to the model. No lead personal data (name, email, phone, IP, gender, title with company) leaves the approved environment.
Next best action

Present one recommended next step from a fixed, approved list, with its reason.
Allow the rep to accept or dismiss the recommendation.
Log the rep's decision.
Refresh and performance

Refresh analysis within 15 minutes of a relevant change to the lead or its activities.
Load the page within 3 seconds using cached analysis.
5. Non-goals (v1)
The following items are explicitly out of scope for v1:

Any change to the PlayClay application itself. Our app is separate.
Changing lead data. The app is read-only: no logging activity, converting, editing or creating quotes.
Separate pages for contacts, opportunities or cases.
Lead ranking across multiple leads.
Automatic lead assignment.
Drafting emails to leads. The page may recommend an action and explain why, but the rep writes the email.
Enrichment using external sources, including web data or third-party data.
Production deployment. Staging/training environment only.
Separate dashboards for managers or marketing ops.
Stretch goal

Showing similar converted leads is a stretch goal only and is not part of the committed v1 scope.
6. Baseline requirements
These are the capstone brief's baseline requirements. requirements.md refines them into testable stories at G2.

ID	Requirement
R1	Selecting Analyse lead on a lead record opens /leads/{id}/analysis with all six sections.
R2	Fit and activity are computed from PlayClay data using versioned rules, not AI.
R3	A lead with no activity shows No activity yet; data completeness is shown below 100% when fields are missing.
R4	No lead personal data is sent to services outside the approved environment.
R5	The AI summary states only facts present in the lead's PlayClay data and links each statement to its source.
R6	The rep can accept or dismiss the next best action, and the decision is logged.
R7	The analysis refreshes within 15 minutes of a change to the lead or its activities.
R8	The page loads within 3 seconds, using the cached analysis.
Supporting requirements
These cover the pages and services that lead to Lead Analysis. requirements.md refines them alongside R1–R8.

ID	Requirement
R9	A rep can sign in with their own PlayClay account through the Authentication Service.
R10	A failed or unavailable sign-in shows a clear message and keeps the rep on the Sign in page.
R11	An expired session, or a page opened without signing in, returns the rep to the Sign in page with no lead data shown.
R12	The Leads page lists the leads returned for the rep, with name, company, status, source, owner and created date.
R13	Selecting a lead on the Leads page opens its Lead Details page.
R14	Lead Details shows the lead's record and activity history, read-only, with the Analyse lead action.
R15	A lead that is not found or not permitted shows a message and no lead data.
R16	Lead data comes only from the Lead Information API, called with the rep's authorisation token.
R17	Activity data comes only from the Activities API, called with the rep's authorisation token.
R18	If a service fails or times out, the page says what could not be loaded and shows no invented data.
7. Success measures
Baseline to target: from the sponsor, none estimated; measured over 90 days.

Rep prep time per first call (rep survey + sample timing).
Time to first contact for new leads (new = created in last 7 days, no logged call, email or meeting yet). Needs real activity data.
Percentage of reps with new leads that week who open Lead Analysis and spend 30+ seconds on it.
Next best action accept rate.
Additional measures aligned to the requirements (targets and measurement methods to be agreed):

Percentage of relevant lead or activity changes reflected in Lead Analysis within 15 minutes.
Percentage of Lead Analysis page loads completed within 3 seconds using cached analysis.
Percentage of AI summary statements with a link to their supporting PlayClay source (training expectation: every statement).
Percentage of next best action accept/dismiss decisions successfully logged.
Percentage of records with missing required fields where data completeness is correctly displayed below 100%.
8. AI behaviour
What AI does and doesn't do: Snapshot, Fit and Activity are worked out by fixed, versioned rules in code, never by AI. Only three sections are written by AI: AI summary, Risks and gaps, and Next best action.
Generation (hybrid): analysis is precomputed when a lead is created and when its data changes, and cached; the page reads the cache. A rep can regenerate on demand with "Refresh". The page shows when the analysis was last generated and which rules version was used. Max time for an on-demand refresh: TBD.
Next step: the AI picks one action from a fixed list and gives a reason that cites source data. It never includes email text, call scripts or wording (keeps it clear of the "drafting emails" non-goal). The list is still to be agreed with the sponsor.
Sparse or no data: no AI involvement. A fixed checklist of key fields (proposed: role, company size, need, timeline, budget, decision maker) drives it. The page is labelled "limited data" when fewer than N key fields are filled or there is no approved activity (N: TBD). The "find out on first contact" list is the empty key fields. No speculative AI text.
Unverified sources: activities from unapproved sources are shown but never used by the AI. They still count as a sign of contact, and the page warns the rep that the lead may have been contacted already.
Quality bar: every AI statement, and the next-action reason, links to its source record/field; anything that cannot be linked is not shown. A rep can flag a wrong statement in one click; flags go to a TBD owner for triage. Accuracy target: TBD.
Logging: each generated analysis is logged with its input records, rules version, model version, timestamp and any rep flags, stored inside our boundary. Retained up to 12 months for audit. When a lead is deleted or an erasure request is received, its logs are deleted with it.
9. Constraints
Lead data comes only from the Lead Information API; activity data only from the Activities API.
AI runs only in the approved environment (proposed: Claude on Amazon Bedrock, to be confirmed with the sponsor).
Only the fields needed for the AI sections are sent to the model. Gender, email and phone are never sent.
The rep's PlayClay password is never stored. No user name, password or token in code, the browser or logs.
Own CI/CD pipeline; builds and deploys automatically from the repo.
Staging/training environment only; no production rollout to PlayClay users.
Training defaults, not approved business commitments: ICP fields and values, data completeness fields, stalled threshold (14 days), AI summary length (120 words or fewer), 15-minute refresh and 3-second page load. The BA validates these with the PO and confirms or revises them in the business case. Until then they are provisional assumptions, not final acceptance thresholds.
10. Approval (G1)
Role	Name	Decision	Date
Sponsor (PlayClay PO)	Abdul Khadar Md		
Team Lead	Venkat Y		
BA		Srinivas Peddoju