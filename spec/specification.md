# Feature Specification: Weekly Jira/Confluence Status Report

- **Status:** Draft — implementation gates remain open
- **Source:** `project_spec.md` and `spec/constitution.md`
- **Primary user:** Delivery Manager for the 15-person Managed Services team

## 1. Overview

Generate a concise, stakeholder-facing weekly status report using read-only
data from Jira project `MCDIFMS` and recent context from Confluence space
`MCDIFMSKB`. Save the report as a Markdown copy and a reviewable email draft.
A person reviews and sends the draft; the system never sends it automatically.

The report covers the previous complete Monday-to-Sunday week in India
Standard Time (IST, UTC+05:30). It combines delivery progress, upcoming work,
risks and blockers, operational measures for incidents and service requests,
stakeholder decisions or asks, and relevant Confluence context.

## Target application scope and precedence

The approved implementation direction is the React 18/Vite frontend,
Node.js/Express backend, and PostgreSQL 15 database described in
`spec/constitution.md`. The React UI, application API, database persistence,
and integration work in sections 10–12 are in scope for the target
application. The existing Python CLI and macOS LaunchAgent are the legacy
baseline and may be used as behavioral reference or for comparison during
migration; they are not the target architecture.

`project_spec.md` records product decisions and remains authoritative where
behavior is not elaborated here. This file defines the target application's
user scenarios, API, UI, persistence, acceptance criteria, and implementation
constraints. The constitution governs cross-cutting architecture and
engineering principles. If either source conflicts, record and resolve the
decision before implementation rather than silently choosing one.

The following clarified requirements apply to the target application:

- The reporting period is the previous complete Monday-to-Monday interval in
  `Asia/Kolkata` (Monday 00:00 inclusive to the next Monday 00:00 exclusive).
  The scheduled wall-clock time is Monday 09:00 `Asia/Kolkata`, not 09:00 UTC.
- Jira and Confluence are required sources. A successful Confluence query
  returning no eligible pages is a valid empty result. Source outage,
  authentication failure, or permission failure fails the report run. An
  individual page that cannot be read after a successful listing may be
  skipped only when the report records the omission as a limitation.
- A generated `.eml` is a normal email message with `To`, `Subject`, and MIME
  headers, with no attachments; “email-body-only” means the report is its only
  content. The subject is `Weekly status report — MCDIFMS — YYYY-MM-DD` using
  the report date. The application never sends email or opens a mail client.
- Define the scheduled date/window in `Asia/Kolkata`, independently of the
  server machine's display timezone. The scheduling/deployment mechanism,
  missed-run policy, and service startup dependencies must be decided in the
  implementation plan.
- Weekly completion and creation counts use the report interval `[start,end)`.
  The report must distinguish current values observed at generation time from
  true historical state at the reporting cutoff. Do not label present-day
  status as a historical snapshot; only claim historical state where a
  verified source supports it.
- Define current open as a Jira status category other than `done`; for
  cutoff-snapshot metrics, overdue means an open issue due strictly before
  the reporting-window cutoff date in IST, and due soon means an open issue
  due from the cutoff date through six calendar days later, inclusive. Age is
  measured from creation date to the relevant metric as-of date (the cutoff
  for snapshot metrics), using buckets 0–7, 8–30, 31–90, and 91+ calendar
  days unless stakeholders approve different buckets. If the source cannot
  establish cutoff state, label current-state values with their retrieval
  time and do not claim they are cutoff snapshots.
- Operational incident/service-request measures require confirmed issue-type
  mappings. SLA values require verified source fields/endpoints and agreed
  calculation rules. Until confirmed, report those measures as unavailable,
  not guessed.
- Risk highlights must name their deterministic evidence. Do not present
  Green/Amber/Red as authoritative, infer threatened commitments, or infer
  milestone risk until stakeholders approve measurable rules. Missing required
  inputs must be visible and prevent a misleading Green assessment.
- Order Confluence pages by last-updated time descending, include at most five,
  remove markup, normalize whitespace, and cap excerpts at 300 characters
  with an ellipsis if truncated. A successful empty listing is valid;
  inaccessible individual pages are recorded as limitations.
- The target application must protect credentials server-side, use
  environment-specific configuration, avoid persisting raw issue histories
  or unnecessary personal data, and keep integrations read-only. Secrets must
  never appear in browser responses, logs, reports, or source control.
- Define report retention, deletion, backups, exact API authentication, and
  localhost-only versus remote deployment before production exposure. Do not
  expose the application without an approved access-control design.
- The current Python project may remain operational during migration. The
  implementation plan must specify how scheduling and local artifacts are
  transitioned; do not install two active generators for the same reporting
  window without an explicit cutover plan.

## 2. Goals

- Give the Delivery Manager a reliable, concise view of project delivery and
  Managed Services operations.
- Ground report statements in source data and explicit calculation rules.
- Make data limitations, unavailable measures, and proposed risk/status rules
  visible to the reviewer.
- Produce a local report and email draft without changing Jira or Confluence
  data or sending email.

## 3. Non-goals

- Sending email, opening an email client, or publishing the report.
- Creating, assigning, or modifying Jira issues.
- Creating or modifying Confluence pages.
- Reporting per-person workload, capacity, counts, or productivity rankings.
- Limiting operational metrics to IAM-access issues; IAM access is context
  only, while operational measures cover all confirmed incidents and service
  requests in the project.
- Treating proposed risk rules, RAG thresholds, or unverified metrics as
  approved business policy.

## 4. Users and permissions

- **Primary user:** Delivery Manager overseeing the Managed Services team.
- **Audience:** Project stakeholders receiving a concise executive update.
- **Default recipient:** `shivendra_sisodia@epam.com`; recipient addresses must
  be configurable.
- **Source access:** The configured Atlassian identity must have read
  permissions for the Jira project, required issue history and metric fields,
  and the Confluence space.
- The integrations must use read-only access and retrieve only data needed for
  this report.

## 5. User scenarios and acceptance tests

### User Story 1 — Generate the weekly report (Priority: P1)

As the Delivery Manager, I want a report for the previous complete reporting
week so I can review project progress and operations before updating
stakeholders.

**Acceptance scenarios:**

1. **Given** valid configuration and readable Jira and Confluence sources,
   **when** report generation runs for a reporting date, **then** it uses the
   previous Monday 00:00 IST inclusive through the current Monday 00:00 IST
   exclusive and labels that period in the report.
2. **Given** Jira results span multiple pages, **when** data is fetched,
   **then** all required pages are retrieved before calculations are made.
3. **Given** the same source data, configuration, and reporting window,
   **when** generation is repeated, **then** the same metrics and report
   content are produced apart from generation metadata.

### User Story 2 — Review delivery progress and upcoming work (Priority: P1)

As the Delivery Manager, I want concise progress and upcoming-work summaries
so stakeholders can understand delivery changes and near-term commitments.

**Acceptance scenarios:**

1. **Given** Jira issues with resolution/completion timestamps, **when** the
   report is generated, **then** completed counts include only issues whose
   completion timestamp falls inside the reporting window.
2. **Given** an issue's current status is complete but it has no verifiable
   completion timestamp in the window, **when** the report is calculated,
   **then** it is not counted as completed during that week solely because of
   its current status.
3. **Given** open issues due in the seven days following the reporting-window
   cutoff, **when** the report is generated, **then** those issues and
   supported Jira milestones in the interval are summarized as upcoming work.
4. **Given** status history is available, **when** open work changed status
   during the reporting window, **then** material changes may be summarized
   without listing every issue.

### User Story 3 — Review operational measures (Priority: P1)

As the Delivery Manager, I want incident and service-request volume, backlog,
aging, and available SLA measures so I can understand operational health.

**Acceptance scenarios:**

1. **Given** confirmed issue-type mappings, **when** operational measures are
   calculated, **then** they include only incidents and service requests in
   `MCDIFMS`.
2. **Given** SLA data is unavailable or unverified, **when** the report is
   generated, **then** it says SLA performance could not be measured and does
   not report zero breaches or 100% attainment.
3. **Given** open issues at the reporting cutoff, **when** aging is
   calculated, **then** each issue is assigned using the approved, documented
   age buckets; the bucket definitions are configurable until confirmed.

### User Story 4 — Review risks and overall status (Priority: P1)

As the Delivery Manager, I want risks, blockers, and an explainable proposed
overall status so I can identify issues needing stakeholder attention.

**Acceptance scenarios:**

1. **Given** a highlighted issue, **when** it appears in the report, **then**
   the report names the signal/rule that triggered it.
2. **Given** a highlighted risk or blocker, **when** ticket-level detail is
   shown, **then** it includes only the Jira key, summary, owner, and source
   link needed to explain the issue.
3. **Given** the initial proposed Red/Amber/Green rules, **when** a status is
   assigned, **then** the report includes its underlying signals and marks
   the status as proposed until its policy and required thresholds are
   confirmed.
4. **Given** required status inputs are missing, **when** the report is
   generated, **then** status is marked not fully assessed and missing inputs
   are named.

### User Story 5 — Include Confluence context (Priority: P2)

As the Delivery Manager, I want recent relevant Confluence context linked in
the report so stakeholders can find supporting project information.

**Acceptance scenarios:**

1. **Given** readable pages in `MCDIFMSKB`, **when** the report is generated,
   **then** each included page has a title, URL, last-updated date, and short
   plain-text excerpt.
2. **Given** the proposed limits, **when** context is included, **then** the
   configurable initial defaults are at most five pages and 300 characters
   per excerpt.
3. **Given** a page's contents, **when** an excerpt is produced, **then** the
   integration does not modify the page.

### User Story 6 — Review and send the draft manually (Priority: P1)

As the Delivery Manager, I want a correctly addressed, local draft and report
copy so I can review and decide whether to send the update.

**Acceptance scenarios:**

1. **Given** a successful generation, **when** output is saved, **then** a
   Markdown report and email-body-only `.eml` draft are written under an
   ignored output directory and addressed to configured recipients.
2. **Given** generated output, **when** the process completes, **then** it
   does not send the email, open an email client, or publish the report.
3. **Given** a failure fetching either required source, **when** generation
   ends, **then** it returns a non-zero result, identifies the failed source,
   and does not create or overwrite an output that appears complete.

## 6. Functional requirements

### Reporting window and schedule

- **FR-001:** Calculate the prior complete Monday-to-Sunday week in IST using
  an inclusive start and exclusive end at Monday 00:00 IST.
- **FR-002:** Evaluate snapshot measures such as open backlog, overdue work,
  and issue state at the reporting-window cutoff.
- **FR-003:** Define upcoming work as open issues due in the seven days after
  the cutoff, plus Jira milestones in that interval when such data is
  available.
- **FR-004:** Support a local macOS schedule for Monday at 09:00 IST. Install
  it only after configuration and a successful manual run; document and
  validate local-time, sleep, availability, and timezone behavior.

### Jira data and calculations

- **FR-005:** Read all required, paginated issues from Jira project `MCDIFMS`
  using the site's supported API version.
- **FR-006:** Retrieve only necessary fields, including status, issue type,
  summary, assignee, priority, created/updated/resolved timestamps, due date,
  labels/components, and issue history needed for reporting.
- **FR-007:** Determine weekly completion from a reliable completion or
  resolution timestamp. Do not infer completion during the week from current
  status alone.
- **FR-008:** Summarize completed work, material status changes to open work
  when available, and open backlog/status breakdown at the cutoff.
- **FR-009:** Calculate operational ticket volume created during the window,
  open backlog at the cutoff, and open-ticket aging for confirmed incident
  and service-request issue types.
- **FR-010:** Report SLA measures only when reliable source fields/endpoints
  and calculation rules are verified. Explicitly identify unavailable SLA
  data.
- **FR-011:** Apply configurable risk and blocker detection rules based on
  available signals, including blocker status/labels, critical priority,
  overdue open work, at-risk upcoming work, and verified SLA breaches. Identify
  the triggering rule; treat proposed rules as unapproved until confirmed.
- **FR-012:** Calculate a proposed overall RAG status from transparent rules:
  Red for a critical/highest-priority blocker threatening a commitment or
  measured SLA below an agreed target; Amber for overdue open work, unresolved
  blockers, at-risk near-term milestones, or non-Red SLA breaches; Green when
  neither Red nor Amber applies. Do not present it as authoritative until
  priority mappings, SLA target, and commitment-risk criteria are confirmed.
  If required signals are missing, mark status not fully assessed.

### Confluence context

- **FR-013:** Read recently updated pages from space `MCDIFMSKB` and include
  title, URL, update date, and a short plain-text excerpt.
- **FR-014:** Keep page count and excerpt length configurable; use five pages
  and 300 characters as proposed initial defaults.
- **FR-015:** Keep all Confluence operations read-only.

### Output and failure handling

- **FR-016:** Produce a concise stakeholder report containing reporting
  period, overall status, executive summary, delivery progress, upcoming
  work/milestones, risks/blockers, operational measures, decisions/asks,
  Confluence context, and data limitations.
- **FR-017:** Save an email-body-only local draft and a Markdown report copy
  under an ignored output directory. Default recipient:
  `shivendra_sisodia@epam.com`; allow recipient configuration.
- **FR-018:** Never send email, open an email client, publish the report, or
  mutate Jira/Confluence.
- **FR-019:** On required Jira or Confluence fetch failure, stop with a
  non-zero result and clear, source-specific error; do not write or overwrite
  a success-shaped partial report.
- **FR-020:** For unavailable optional fields or measures, state the
  limitation in the report. Never fabricate values or silently omit a known
  limitation.
- **FR-021:** Do not include credentials, authorization headers, or sensitive
  response bodies in logs, error output, report content, or generated drafts.

## 7. Data and configuration requirements

The following values must be configurable outside source control. Checked-in
examples contain placeholders only; a real `.env` file is Git-ignored and
restricted to the local user.

| Setting | Requirement |
|---|---|
| `JIRA_BASE_URL` | Required HTTPS base URL for the Jira site hosting `MCDIFMS`; currently unknown. |
| `ATLASSIAN_EMAIL` | Account email used for authentication; default account is `shivendra_sisodia@epam.com`. |
| `JIRA_API_TOKEN` | Secret from an approved source or ignored local configuration; never print or commit it. |
| `CONFLUENCE_BASE_URL` | Configurable Confluence API host; supplied page URL is on `kb.epam.com`. |
| `CONFLUENCE_SPACE_KEY` | Defaults to `MCDIFMSKB`. |
| `REPORT_RECIPIENTS` | Configurable comma-separated recipients; default is `shivendra_sisodia@epam.com`. |
| Issue types and field mappings | Confirm issue types, required fields, JQL/filters, and mappings before live metrics. |
| SLA and age configuration | Configure verified SLA source/rules and approved aging buckets; do not assume defaults are approved. |
| Risk/RAG configuration | Keep proposed signals, thresholds, and mappings configurable until stakeholder approval. |

## 8. Non-functional requirements

- **Security:** HTTPS only; least-privilege read access; protect credentials;
  never put secrets in frontend assets, source control, logs, reports, or
  command-line arguments.
- **Privacy:** Avoid unnecessary descriptions, comments, and personal data.
  Owner names may appear only on highlighted risks/blockers.
- **Reliability:** Use explicit timeouts, complete pagination, API-version-aware
  requests, clear failures, and safe/atomic output writes.
- **Auditability:** Include generation time, reporting period, source status,
  metric definitions, and limitations.
- **Maintainability:** Keep project identifiers, filters, field mappings,
  thresholds, recipients, schedule, and output limits configurable.
- **Read-only integrations:** Jira and Confluence clients perform no write
  operations.
- **Testing:** Use controlled fixtures/mocks; automated tests require no
  production credentials and do not change real Jira or Confluence data.

## 9. Success criteria

- **SC-001:** With valid permissions, the generator retrieves every required
  Jira result page for `MCDIFMS` and recent pages from `MCDIFMSKB`.
- **SC-002:** Automated tests prove the IST period boundaries, including
  start-inclusive/end-exclusive behavior and dates exactly on each boundary.
- **SC-003:** Completion counts include only issues with verified completion
  timestamps inside the period.
- **SC-004:** Operational counts include only confirmed incidents and service
  requests and use confirmed mappings.
- **SC-005:** Missing SLA data is visibly unavailable, never represented as
  zero breaches or 100% attainment.
- **SC-006:** Every highlighted risk/blocker shows its triggering rule and
  only the permitted ticket-level details.
- **SC-007:** Successful runs produce a correctly addressed local `.eml` draft
  and Markdown copy and do not send or publish either.
- **SC-008:** Failure of either required source returns a non-zero result,
  identifies the source, and does not leave a misleading partial output.
- **SC-009:** Tests cover reporting boundaries, metric calculations, missing
  data, report formatting, privacy rules, output behavior, and failure paths.
- **SC-010:** The weekly schedule is installed only after configuration and
  successful manual validation; its behavior is documented for the target
  Mac environment.
- **SC-011:** API contract tests verify request validation, response shapes,
  permissions/error handling, redaction, and that artifact retrieval never
  sends or publishes email.
- **SC-012:** UI acceptance tests cover dashboard, report review, run failure,
  configuration readiness, keyboard operation, and accessible status/error
  announcements.
- **SC-013:** Database tests verify referential integrity, transactional
  report persistence, distinction between unavailable and zero-valued
  metrics, and absence of credentials or raw source payloads.

## 10. Application API contract

The following is the proposed same-origin backend API for the target
React/Express application. It describes the application's API, not
vendor-specific Jira or Confluence URLs. Exact external API endpoints and
versions must be confirmed during integration discovery. JSON responses use
UTF-8; errors use a consistent envelope:

```json
{
  "error": {
    "code": "SOURCE_UNAVAILABLE",
    "message": "A required data source could not be reached.",
    "source": "jira",
    "requestId": "opaque-correlation-id"
  }
}
```

Error messages and logs must not contain credentials, authorization headers,
or sensitive upstream response bodies.

### Endpoints

| Method and path | Request data | Response/data flow |
|---|---|---|
| `GET /api/v1/health` | None | `200` with application readiness and database connectivity only; no secrets or infrastructure details. |
| `GET /api/v1/configuration/status` | None | `200` with redacted readiness: whether Jira/Confluence URLs and credentials are configured, whether checks passed, configured project/space keys, and non-secret validation errors. Never return token values. |
| `POST /api/v1/report-runs` | Optional JSON `{ "weekStart": "YYYY-MM-DD" }`. If omitted, use the previous complete week. If supplied, it must be a Monday in IST for a completed week; derive the exclusive end seven days later. Do not accept credentials or arbitrary Jira/Confluence queries. | `202` with `{ "runId": "uuid", "status": "queued" }`. Starts a background read/compute/persist job; this endpoint never sends email. Invalid input returns `400`. |
| `GET /api/v1/report-runs?limit={n}` | Optional bounded page size; default 20, maximum 100. | `200` with recent run summaries: `runId`, reporting period, status, timestamps, and `reportId` when successful. Do not include issue-level source data. |
| `GET /api/v1/report-runs/{runId}` | UUID path parameter. | `200` with run status (`queued`, `running`, `succeeded`, or `failed`), stage, period, sanitized failure information, and `reportId` when successful. Unknown IDs return `404`. |
| `GET /api/v1/reports?limit={n}` | Optional bounded page size; default 20, maximum 100. | `200` with recent successful report summaries: ID, period, generated time, proposed RAG status/assessment state, and short executive-summary text. |
| `GET /api/v1/reports/{reportId}` | UUID path parameter. | `200` with report metadata and rendered section data for review, including period, status and caveats, metrics and availability, risks, Confluence references, recipient list, and limitations. Unknown IDs return `404`. |
| `GET /api/v1/reports/{reportId}/artifact?format={format}` | `format` is required and restricted to `markdown` or `eml`. | `200` downloads the Markdown report or email-body-only `.eml` draft with the appropriate content type and safe filename. This route does not open a mail client or send the message. |

Use `400` for invalid input, `404` for missing records, `409` for a
conflicting duplicate active run when applicable, and `500` for unexpected
internal errors. A failed required-source fetch is recorded as a failed run
and exposed through the run resource; it must not create a successful report
or artifacts. Prevent accidental duplicate run submissions.

### Data flow

1. The browser requests redacted readiness and submits a report-run request.
2. Express validates the period and creates a run record. Backend-only
   integration clients load credentials from the configured secret source.
3. The Jira client fetches paginated issue and required history data for the
   configured project. The Confluence client fetches recent page metadata and
   text for the configured space. Raw credentials and upstream payloads are
   never returned to the browser.
4. Backend services normalize the minimum required fields, calculate report
   metrics, apply proposed configurable risk rules, and render report content.
5. On success, the backend persists the report and writes its Markdown and
   `.eml` artifacts under the ignored local output directory. On required
   source failure, it records a sanitized failed run and produces no
   success-shaped report.
6. The browser polls the run endpoint, then loads report details and downloads
   either artifact for human review.

The macOS scheduler invokes the same backend report-generation service
through a trusted local mechanism; it must not expose an unauthenticated
public scheduling endpoint.

## 11. UI screens

The initial UI is for the single local Delivery Manager. It must not be
exposed to the network by default. Screens below are logical screens; they may
be implemented as routes or panels.

### 11.1 Reports dashboard

- Shows recent report periods, generated time, run status, and proposed RAG
  status with clear "not fully assessed" labeling where needed.
- Provides a **Generate report** action showing the period to be generated
  (default: previous complete IST week) and requests confirmation before
  starting.
- Provides a link to each completed report and visible queued, running,
  failed, and successful states.
- Empty state explains how to check source configuration; failure state shows
  a sanitized explanation and retry action.
- Never offers a send-email or publish action.

### 11.2 Report review

- Displays reporting period, generation time, data-source status, overall
  proposed status, and the signals behind it.
- Presents executive summary, delivery progress, upcoming work, operational
  metrics, highlighted risks/blockers, decisions/asks, and Confluence context.
- Labels unavailable metrics and unconfirmed policies; does not silently hide
  them.
- Shows Jira key, summary, owner, and source link only for highlighted
  risks/blockers.
- Offers separate **Download Markdown** and **Download email draft** actions.
  The recipient list is visible before download. No action sends email.

### 11.3 Run status and error detail

- Shows progress state and stage without exposing raw issue payloads, tokens,
  or sensitive upstream response bodies.
- On failure, identifies whether Jira or Confluence failed, provides a
  sanitized message and correlation ID, and confirms that no complete report
  was produced.

### 11.4 Configuration and source readiness

- Shows non-secret settings and whether required configuration is present:
  Jira base URL/project, Confluence base URL/space, account identity, and
  recipients.
- Shows source connectivity/permission-check state only when a safe validation
  is available.
- Never displays or returns API tokens. Token editing and storage remain
  outside the browser in the approved local secret configuration.
- Makes unresolved issue-type, SLA, aging, and risk-policy mappings visible
  as setup blockers or unconfirmed configuration.

### UI accessibility and interaction requirements

- All actions are keyboard-operable and have accessible labels.
- Loading, success, empty, and error states are announced and visually
  distinguishable.
- Status uses text and accessible labels in addition to color.
- Long report content remains readable at narrow widths and supports
  meaningful heading navigation.

## 12. Data model and persistence

Persist only the data needed to track runs, render/review reports, and
reproduce the saved artifacts. Use PostgreSQL 15 migrations. Do not persist
raw Jira issue payloads, complete issue histories, credentials, authorization
headers, or unnecessary personal data.

### Entities

#### `report_runs`

One row per requested or scheduled generation.

- `id UUID PRIMARY KEY`
- `status TEXT` constrained to `queued`, `running`, `succeeded`, or `failed`
- `period_start TIMESTAMPTZ NOT NULL`
- `period_end TIMESTAMPTZ NOT NULL` (exclusive)
- `timezone TEXT NOT NULL` (initially `Asia/Kolkata`)
- `trigger TEXT NOT NULL` constrained to `manual` or `scheduled`
- `created_at`, `started_at`, `completed_at TIMESTAMPTZ`
- `error_code TEXT NULL`
- `error_message TEXT NULL` (sanitized, no secrets/upstream bodies)
- `request_id TEXT NULL` for correlation

#### `reports`

One successful rendered report per successful run.

- `id UUID PRIMARY KEY`
- `run_id UUID NOT NULL UNIQUE REFERENCES report_runs(id)`
- `project_key TEXT NOT NULL`
- `space_key TEXT NOT NULL`
- `generated_at TIMESTAMPTZ NOT NULL`
- `rag_status TEXT NULL` constrained to `red`, `amber`, `green`, or `not_assessed`
- `rag_is_proposed BOOLEAN NOT NULL`
- `executive_summary TEXT NOT NULL`
- `markdown_content TEXT NOT NULL`
- `email_content TEXT NOT NULL` (email body only; no SMTP/send state)
- `recipients JSONB NOT NULL` (validated email-address strings)
- `limitations JSONB NOT NULL DEFAULT '[]'`

#### `report_metrics`

One row per metric in a report, with value and availability recorded
separately so unavailable is never confused with zero.

- `id UUID PRIMARY KEY`
- `report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE`
- `metric_key TEXT NOT NULL`
- `value JSONB NULL` (aggregate scalar or bucket counts only)
- `unit TEXT NULL`
- `availability TEXT NOT NULL` constrained to `available`, `unavailable`, or
  `not_applicable`
- `definition TEXT NOT NULL`
- `limitation TEXT NULL`
- Unique constraint on (`report_id`, `metric_key`)

#### `report_highlights`

Only risk/blocker items explicitly selected for the report. Do not use this
table as a general issue mirror.

- `id UUID PRIMARY KEY`
- `report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE`
- `issue_key TEXT NOT NULL`
- `summary TEXT NOT NULL`
- `owner_display_name TEXT NULL`
- `issue_url TEXT NOT NULL`
- `category TEXT NOT NULL` (risk or blocker)
- `trigger_rule TEXT NOT NULL`
- `priority TEXT NULL`

#### `report_context_pages`

The limited Confluence context included in a report.

- `id UUID PRIMARY KEY`
- `report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE`
- `page_id TEXT NULL`
- `title TEXT NOT NULL`
- `page_url TEXT NOT NULL`
- `last_updated_at TIMESTAMPTZ NULL`
- `excerpt TEXT NOT NULL` (bounded by configured character limit)
- `position INTEGER NOT NULL`

#### `report_sources`

Sanitized source-fetch outcome for each run.

- `id UUID PRIMARY KEY`
- `run_id UUID NOT NULL REFERENCES report_runs(id) ON DELETE CASCADE`
- `source TEXT NOT NULL` constrained to `jira` or `confluence`
- `status TEXT NOT NULL` constrained to `succeeded`, `failed`, or
  `unavailable`
- `fetched_at TIMESTAMPTZ NULL`
- `error_code TEXT NULL`
- `error_message TEXT NULL` (sanitized)
- Unique constraint on (`run_id`, `source`)

### Data lifecycle and constraints

- Store settings such as URLs, issue-type mappings, recipients, SLA
  definitions, age buckets, and risk thresholds in environment-specific
  configuration unless a reviewed requirement introduces a protected
  configuration store. Never store API tokens in these tables.
- Generate downloadable artifacts from persisted report content or from the
  corresponding safe local files; ensure both representations are tied to the
  same report ID and reporting period.
- Use parameterized queries, database constraints, and transactional writes.
  A report, metrics, highlights, context pages, and successful source records
  become visible together only when required-source processing succeeds.
- Failed run metadata may be persisted for diagnosis, but must be sanitized
  and must not be represented as a report.
- Apply least-privilege database access and avoid logging stored report bodies.
- Define and approve retention/deletion periods for report content and
  highlighted owner data before production use; the policy remains an open
  question.

## 13. Assumptions, dependencies, and constraints

- Jira and Confluence are read-only sources. Their API versions, endpoints,
  permissions, and authentication compatibility must be validated.
- The provided Confluence space URL is
  `https://kb.epam.com/spaces/viewspace.action?key=MCDIFMSKB`; it does not
  establish the Jira base URL.
- The Mac must be powered on and able to run the scheduled job. Missed-run
  behavior is not yet decided.
- The report is a local review artifact; a human is responsible for sending
  it.
- The target architecture in `spec/constitution.md` is React 18/Vite,
  Node.js/Express, and PostgreSQL 15 via Docker. The existing Python
  implementation is legacy. The migration is not complete until the target
  application passes the acceptance criteria and an explicit cutover is
  approved.
- Exact Node.js, Express, Vite, Docker Compose, and PostgreSQL image patch
  versions must be selected and pinned before scaffolding/deployment, as
  required by the constitution.

## 14. Open questions and implementation gates

Resolve these environment/source questions before relying on live report
output or exposing the target application.

1. What is the HTTPS Jira base URL for project `MCDIFMS`?
2. What exact Jira issue type names represent incidents and service requests?
3. Which Jira/Jira Service Management fields or endpoints provide reliable
   SLA data? Until verified, SLA metrics remain unavailable.
4. Which Confluence API version/endpoint applies, and does the configured
   identity have access to `MCDIFMSKB`?
5. What authentication/access-control model is required before any
   non-localhost deployment?
6. What retention/deletion period applies to saved reports, owner names, and
   Confluence excerpts?
7. Which storage location is authoritative for rendered artifacts: PostgreSQL
   content, generated files, or both with a defined recovery process?

## 15. Review checklist

- [ ] Confirm the Jira URL, issue-type mappings, SLA availability, and
      Confluence API/access before live generation.
- [ ] Ensure examples use placeholder credentials only.
- [ ] Ensure the implementation plan preserves read-only integrations and
      human-reviewed delivery.
- [ ] Keep the legacy Python generator and the target application from
      producing duplicate reports during migration/cutover.
