# Specification Review: Clarifications Needed

**Reviewed documents:** `spec/constitution.md` and `spec/specification.md`

**Review perspective:** Senior engineering review
**Status:** Findings only; no product decisions are assumed here.

The documents provide a strong functional outline, but several decisions are
needed before the API, UI, database schema, and implementation plan can be
treated as build-ready. Resolve the high-priority items first and update the
specification and constitution with the answers.

## Contradictions and conflicts

### C-1. Ratified constitution vs. unresolved target architecture — High

**Where:** Constitution status and architecture notes; specification sections
13–14.

The constitution calls itself **Ratified**, while the target stack migration,
execution/scheduling architecture, UI access model, and several data-handling
decisions remain open. It is unclear whether the target React/Node/PostgreSQL
architecture is an approved commitment or a proposal.

**Clarify:** Is the target stack approved for the next implementation, or is
the current Python report generator the intended product? If migration is
approved, define whether it replaces the Python generator and how the
macOS schedule will invoke it.

### C-2. Scheduled time differs in existing project documentation — High

**Where:** Specification sections 5–6 and 13; current `README.md` schedule.

The project specification requires Monday **09:00 IST**. The current README
describes a LaunchAgent scheduled for **09:00 UTC**, which is 14:30 in
`Asia/Kolkata`, not 09:00 IST. This can cause the report to run at the wrong
time.

**Clarify:** Is the required wall-clock schedule 09:00 `Asia/Kolkata`, or
09:00 UTC? Choose one canonical timezone and update the schedule
implementation and documentation to match it.

### C-3. Required Confluence source vs. optional context — High

**Where:** Specification sections 5, 6, 9, and 10; functional requirements
FR-019 and FR-020.

The acceptance criteria treat failure of either Jira or Confluence as a
failed run, so Confluence appears required. Elsewhere, unavailable optional
context/fields may be reported as limitations. It is not clear whether an
empty space, no recently updated pages, a page-read permission failure, or a
Confluence outage should block the entire report.

**Clarify:** Is Confluence availability mandatory for every report? Define
separately the behavior for an API outage, permission failure, no matching
pages, and an individual page whose content cannot be read.

### C-4. “Email-body-only `.eml`” vs. correctly addressed draft — Medium

**Where:** User Story 6, FR-016–FR-017, API artifact endpoint, and `reports`
data model.

The output is described as an email-body-only `.eml`, but it must also have a
subject and configured recipients. A usable `.eml` normally contains message
headers as well as a body, while the schema stores `email_content` as body
text and stores recipients separately.

**Clarify:** Does “email-body-only” mean no attachments, with normal `To`,
`Subject`, and MIME headers, or should the artifact contain only the body
text? Define the exact `.eml` headers and whether its recipients/subject must
match the UI and report metadata.

### C-5. CLI non-zero failure vs. asynchronous API run — Medium

**Where:** FR-019 and SC-008 vs. `POST /api/v1/report-runs` and run-status API.

The functional requirements say source failures return a non-zero result,
which implies a command-line process exit code. The proposed web API accepts a
run asynchronously with `202`; a later source failure cannot change that
response.

**Clarify:** Specify separate behavior for the current CLI/scheduler and the
target asynchronous API. For the API, define the failed run response/status,
error code, and whether retries are user-triggered.

### C-6. Constitution says project_spec is canonical, but specification adds
new scope — Medium

**Where:** Constitution Project identity and Governance; specification
sections 10–12.

The constitution makes `project_spec.md` canonical for behavior and scope,
but the new feature specification defines additional application API
endpoints, screens, authentication assumptions, and a persistent database
model. Precedence is unclear if these documents differ.

**Clarify:** State that `spec/specification.md` is the authoritative,
approved target-application specification and define how it relates to
`project_spec.md` (for example, product brief/source of decisions vs.
implementation-ready feature spec).

## Missing or incomplete requirements

### G-1. Exact target runtime and dependency versions — High

**Where:** Constitution section 1; specification sections 10 and 13.

React's major version and PostgreSQL's major version are fixed, but Vite,
Node.js, Express, Docker/Compose, and the exact React/PostgreSQL image
revisions are not. The constitution says to select them later, so the stack is
not yet reproducible.

**Clarify:** Before scaffolding, record the selected Node.js LTS patch,
Express and Vite versions, package manager, Docker Compose version/format,
PostgreSQL 15 image tag or digest, and supported browser baseline in manifests
and lockfiles.

### G-2. Historical snapshot reconstruction — High

**Where:** FR-002, FR-005–FR-009, and data-model section 12.

The report needs backlog, overdue status, and issue state **as of** the
reporting cutoff. A normal Jira issue search returns current state; current
fields alone do not reconstruct historical status, due date, priority, or
assignee. The spec requests history for status changes but does not say which
fields must be reconstructed or how far back history is retained/queried.

**Clarify:** Define the source and algorithm for each cutoff snapshot field,
including history pagination, fields to reconstruct, timezone interpretation,
and behavior when Jira history is unavailable or incomplete.

### G-3. Metric definitions and edge cases — High

**Where:** FR-002–FR-003, FR-007–FR-010, and success criteria SC-002–SC-005.

Several measures are named but not operationally defined: ticket volume
(created vs. resolved/reopened), open status categories, overdue boundary,
aging start timestamp, treatment of reopened/resolved issues, and SLA
denominator/clock rules. “Age buckets” and SLA configuration are left for
implementation, although the report depends on them.

**Clarify:** Define formulas, inclusion/exclusion rules, denominators, cutoff
semantics, and examples for each metric. Approve aging buckets and decide
whether unresolved metric definitions block implementation or permit an
explicit “unavailable/not configured” report.

### G-4. Risk and RAG rules are not deterministic — High

**Where:** FR-011–FR-012; User Story 4.

“Threatens a commitment,” “near-term milestone at risk,” and “unresolved
blocker” lack measurable criteria. Priority mapping and SLA thresholds are
unconfirmed. The Green rule (“no Red or Amber condition”) could label a
report Green when key fields are missing; the “not fully assessed” rule does
not define whether partial Red/Amber findings remain visible.

**Clarify:** Define approved signal mappings, thresholds, precedence, handling
of multiple signals, and exact status behavior for missing inputs. Specify
which findings may still be shown when the overall status is not assessed.

### G-5. Reporting and upcoming-work boundary dates — Medium

**Where:** FR-001–FR-003; API `weekStart` request.

The prior week uses an explicit inclusive/exclusive interval, but “the seven
days following the reporting-window cutoff” does not say whether an issue due
exactly at the future interval's end is included. The API accepts only a
Monday date but does not define whether “completed week” is determined by
server time, a supplied as-of time, or a scheduler run date.

**Clarify:** Define upcoming-work interval endpoints and the exact as-of date
used to select the previous complete week, including behavior for manual
reruns and requests for future/current weeks.

### G-6. “Recent” Confluence pages and excerpt behavior — Medium

**Where:** User Story 5, FR-013–FR-014.

“Recently modified” has no time window, ordering, handling of archived/
restricted pages, or tie-break rule. The five-page and 300-character limits
are proposed defaults, but it is unclear whether excerpts are plain text
after markup removal, whether truncation preserves word boundaries, or how
empty/unreadable content is handled.

**Clarify:** Define the lookback window or ordering-only rule, page eligibility,
stable ordering, text extraction/truncation rules, and whether no pages is a
successful empty context or a source failure.

### G-7. Authentication, network binding, and browser security — High

**Where:** Specification sections 4, 10, and 11; open question 11.

The UI is “single local” and “not exposed to the network by default,” but the
API has no authentication or authorization requirements. “Local” is not
defined as loopback-only, and browser security controls (CORS, CSRF, secure
cookies, origin checks) are unspecified. Reports contain potentially
sensitive issue and owner details.

**Clarify:** Decide whether v1 is strictly localhost-only (including server
bind address and scheduler access) or supports remote/multi-user access. If
remote, define authentication, authorization, session handling, and audit
requirements before implementation.

### G-8. UI configuration is read-only despite configurable settings — Medium

**Where:** Configuration requirements and UI screen 11.4.

Many settings must be configurable, but the UI only displays redacted
readiness. Token setup is explicitly outside the browser, and there is no
defined supported mechanism to edit non-secret settings, test connectivity,
or validate issue types and fields.

**Clarify:** Define the configuration workflow (local environment file,
protected config file, or UI-managed settings), which values are editable,
how changes are validated, and how the app reloads them without exposing
secrets.

### G-9. API contract details are incomplete — Medium

**Where:** Specification section 10.

Request/response schemas are mostly prose. Pagination uses only `limit` with
no cursor/offset, ordering, or maximum report retention; run status `stage`
and duplicate-active-run behavior are undefined. There are no explicit
timeouts, retry policy, rate limiting, API authentication requirements, or
idempotency behavior for repeated run submissions.

**Clarify:** Define JSON schemas and examples for success/failure, list
pagination and ordering, stable error codes, request IDs, idempotency,
timeouts/retries/backoff, rate limits, and duplicate-run semantics.

### G-10. Artifact storage and consistency — High

**Where:** FR-017, API data flow, and `reports` model.

The report's Markdown/email bodies are stored in PostgreSQL and artifacts are
also written to an ignored local output directory, but the authoritative
copy, filenames, collision behavior, backup/recovery, and behavior when the
database transaction succeeds but file output fails are unspecified. A
database transaction cannot atomically commit filesystem writes.

**Clarify:** Choose one source of truth (database or files), define artifact
paths/naming and overwrite/idempotency behavior, and specify a recoverable
workflow for database/file failures so report metadata cannot point to
missing or stale artifacts.

### G-11. Retention and deletion are unresolved — High

**Where:** Data lifecycle section 12; open question 10.

Reports, owner names, Jira summaries, and Confluence excerpts are persisted,
but no retention duration, deletion process, backup policy, or cleanup
behavior is set. This is both a privacy and storage requirement.

**Clarify:** Approve retention periods by entity/artifact, deletion triggers,
backup treatment, and whether a user can delete a run/report. Minimize or
remove owner display names when no longer needed.

### G-12. Schedule and missed-run operation — Medium

**Where:** FR-004, API data flow, success criterion SC-010, open question 7.

The Mac scheduler is part of scope, but installation, uninstall/update,
duplicate scheduler prevention, missed-run recovery, logging, service startup,
Docker availability, and credential access in a LaunchAgent context are not
specified. This is especially unclear during migration from the current
Python scheduler to a React/Express/PostgreSQL service.

**Clarify:** Define the scheduler owner/process, install and removal behavior,
missed-run policy, DST/timezone expectations, service startup dependencies,
and operational notification/log location.

### G-13. Data model constraints and lifecycle details — Medium

**Where:** Specification section 12.

The schema lists fields but omits important invariants: `period_end >
period_start`, status/category checks for some columns, indexes, uniqueness
for context ordering, cascade behavior from runs to reports, JSON structure
validation, and whether `report_sources` records success before or after a
report transaction. `rag_status` allows `not_assessed`, while UI language
also says “not fully assessed”; partial assessment is not modeled separately.

**Clarify:** Define database constraints/indexes and transaction boundaries.
Decide whether assessment state is a separate field (`assessed`,
`partially_assessed`, `not_assessed`) from the RAG color, and align API,
database, and UI values.

### G-14. Success criteria lack operational thresholds — Medium

**Where:** Success criteria SC-001–SC-013.

Most criteria are qualitative. They do not set acceptable runtime, maximum
source record/page count, report-size limit, supported Jira/Confluence
availability, or a test threshold for pagination/timeouts. “Concise” and
“stakeholder-ready” are not measurable.

**Clarify:** Add measurable operational targets, representative data volumes,
maximum report length, maximum page/excerpt limits, and explicit acceptance
examples for report content and performance.

### G-15. Current and target project file structures differ — Medium

**Where:** Constitution section 2 vs. current repository and specification
section 13.

The constitution presents a target monorepo structure but does not state when
it becomes mandatory, how the existing root-level Python files and reports
map into it, or whether the current generator remains supported during
migration.

**Clarify:** Add a migration/transition decision: current layout, target
layout, migration phases, compatibility period, and the point at which the
legacy Python path may be removed.

### G-16. Constitution status and version governance — Low

**Where:** Constitution header and Governance section.

The constitution is marked version 1.1 and ratified, but it gives no
ratification date, approver, amendment procedure, or rule for bumping its
version. The status wording may imply all contents—including the still
provisional stack—are approved.

**Clarify:** Record approver/date and define status/version changes. Mark
unapproved architecture or policy decisions as proposed rather than ratified.

## Dispositions

**Scope update:** The earlier selection to keep the Python CLI/LaunchAgent as
the prototype has been superseded. The user has now selected the web
application direction and requested a plan for that application, treating
Python as legacy. Therefore, dispositions that marked the web/API/UI/database
scope out of scope are historical and no longer apply. The plan must resolve
the remaining web implementation decisions before scaffolding or exposure.

### Contradictions and conflicts

- **C-1 — Superseded:** The selected implementation direction is now the
  React/Vite, Node/Express, PostgreSQL/Docker web application. Python is the
  legacy implementation; migration and cutover remain unfinished.
- **C-2 — Answered:** Monday 09:00 `Asia/Kolkata` is canonical, matching
  `project_spec.md`. The existing 09:00 UTC scheduler is non-compliant and
  must be corrected before claiming the schedule acceptance criterion passes.
- **C-3 — Answered:** Jira and Confluence source-level access are required;
  source outage, authentication failure, or permission failure fails the
  report run. An empty successful page listing is valid. An individual
  inaccessible page may be skipped only with a visible limitation.
- **C-4 — Answered:** `.eml` includes ordinary `To`, `Subject`, and MIME
  headers, with no attachments. “Email-body-only” means the report is the
  only message content; the subject and recipient follow the report metadata.
- **C-5 — Answered:** Python continues using process exit codes. The web
  application uses an asynchronous run record: `POST` returns `202`, then
  `GET /report-runs/{runId}` reports eventual success/failure. Retry behavior
  remains a design decision for Phase 0.
- **C-6 — Answered:** `project_spec.md` records product decisions;
  `spec/specification.md` is the detailed target-application contract; the
  constitution governs cross-cutting and stack principles. Reconcile any
  conflict before implementing it.

### Missing or incomplete requirements

- **G-1 — Partly answered:** Use npm with a committed `package-lock.json`.
  Before scaffolding, still pin the Node.js LTS patch, React 18, Vite,
  Express, PostgreSQL 15 image, Docker Compose, module format, and browser
  support. Python 3.9+ remains the legacy baseline.
- **G-2 — Answered with source limitation:** Historical cutoff snapshots are
  required where source history permits. The app must determine whether Jira
  can reconstruct status, due date, priority, assignee, and backlog as of the
  cutoff. If it cannot, label current state with its retrieval time and mark
  the historical measure unavailable; never present current values as a
  historical snapshot.
- **G-3 — Answered for initial target rules:** Completion and creation counts
  use `[Monday 00:00 IST, next Monday 00:00 IST)`. Current open means status
  category is not `done`; cutoff-snapshot overdue means due date strictly
  before the cutoff date in IST; due soon means cutoff date through six
  calendar days later, inclusive. Age is measured to the metric's as-of date
  (cutoff for snapshot metrics) with initial buckets 0–7, 8–30, 31–90, and
  91+ days. Confirm issue types before calculating operational measures;
  unverified SLA remains unavailable.
- **G-4 — Partly answered; business RAG out of scope:** Report only verifiable
  deterministic signals (such as blocker label/status and overdue work) with
  the triggering signal named. Automated Green/Amber/Red classification,
  commitment-threat inference, milestone-risk inference, and SLA-based
  thresholds are out of scope until stakeholders approve measurable policy.
- **G-5 — Answered:** Weekly boundaries are start-inclusive/end-exclusive in
  IST. The API defaults to the most recently completed week and may accept a
  supplied completed Monday for a historical rerun; current/incomplete and
  future windows are rejected. Upcoming due dates use the reporting cutoff
  date through six calendar days later, inclusive.
- **G-6 — Answered:** Include up to five pages ordered by last-updated time
  descending, without a time-based lookback. Strip markup, normalize
  whitespace, and cap excerpts at 300 characters with an ellipsis on
  truncation. No pages is successful empty context; inaccessible individual
  pages are skipped with a limitation; inability to access the Confluence
  source fails the run.
- **G-7 — Answered for v1:** The UI/API is localhost-only for one local user.
  Bind to `127.0.0.1`; do not expose it to LAN/public interfaces. V1 has no
  login or cookie-based sessions, rejects non-loopback Host/Origin requests,
  allows only the same-origin frontend, and does not enable CORS. Any remote
  access requires a separately reviewed authentication, authorization, and
  session/origin design.
- **G-8 — Answered for v1:** The readiness/configuration UI is read-only.
  Atlassian credentials are supplied through ignored local environment
  configuration, never accepted from or returned to the browser, and are not
  editable in the UI. Non-secret configuration is also changed through local
  environment configuration for v1.
- **G-9 — Partly answered:** Implement and test the API contract, schemas,
  pagination, errors, timeouts, and request correlation as Phase 1/4 work.
  There are no automatic retries: transient source failures fail the run and
  require a manual rerun. Only one active run is allowed per reporting period;
  another submission receives 409. Run processing uses one worker in the
  Express process; startup marks queued/running runs left by a prior process
  failed and does not resume them. Missed-schedule handling remains a Phase 0
  design gate.
- **G-10 — Answered for v1:** PostgreSQL is authoritative for persisted report
  content, metrics, highlights, context, and email body. Markdown and `.eml`
  downloads are derived from that stored content; filesystem copies are not
  authoritative and may be regenerated. A derived-file write failure must be
  reported and must not replace or corrupt the persisted report. Database/
  artifact consistency must be tested in Phase 3/4.
- **G-11 — Answered for v1:** Retain report/run/source records, report/email
  bodies, metrics, highlights (including owner display names), and context
  excerpts for 12 months from run completion, then delete the run, report, and
  child records.
  PostgreSQL is authoritative and derived files are not retained beyond the
  same period. The application does not automate backups; operators may use
  `pg_dump`/restore and must secure and expire dumps in line with the data
  retention policy. Run deletion cascades to source outcomes and its report;
  report deletion cascades to metrics, highlights, and context pages.
- **G-12 — Partly answered:** The schedule must target Monday 09:00
  `Asia/Kolkata`; the run worker is in the Express process and startup marks
  abandoned runs failed. A KeepAlive LaunchAgent starts the app at login; a
  separate scheduled LaunchAgent triggers the local API. Missed/delayed
  triggers are logged and do not generate catch-up reports; a manual rerun is
  required. Retire the legacy Python generator schedule to prevent duplicate
  reports.
- **G-13 — Answered:** PostgreSQL schema, constraints, indexes, and transaction
  boundaries are Phase 1 design and implementation work. Reports store
  assessment completeness (`assessed`, `partially_assessed`, or
  `not_assessed`) separately from individual deterministic signals. An
  overall Green/Amber/Red classification is out of scope for v1.
- **G-14 — Phase 0 decision:** Define a measurable initial runtime/availability
  target, representative Jira/Confluence data volume, timeout budget, and
  maximum report size. Include load/performance verification appropriate to
  those agreed targets in Phase 4.
- **G-15 — Answered:** The target application uses the constitution's
  frontend/backend/database/infra/spec layout. Migration/cutover from Python
  must be planned and verified; Python is legacy, not the target.
- **G-16 — Answered:** Constitution status now records the selected target
  direction and pending implementation. Git history records amendments;
  formal approver/date governance remains unnecessary for this plan.

## Remaining implementation gates

Phase 0 must settle exact runtime/dependency versions.
Automatic retries are out of scope, duplicate active runs are rejected,
in-process worker/restart behavior is recorded, missed/delayed triggers do not
catch up, and the KeepAlive/scheduled macOS LaunchAgent model is approved.
The access boundary, artifact source of truth, 12-month retention, and
operator-managed backup decisions are recorded.
External gates remain: obtain the Jira HTTPS
base URL; confirm incident and service-request issue type
names; verify SLA fields/endpoints (otherwise report SLA unavailable); and
validate the Confluence API endpoint, permissions, and authentication. Do not
claim live integrations or metrics are verified until those checks pass.
