# Specification Implementation Checklist

- **Reviewed:** 2026-12-03
- **Specification:** [`specification.md`](./specification.md)
- **Implementation inspected:** legacy [`generate_report.py`](../generate_report.py),
  [`install_schedule.py`](../install_schedule.py), and
  [`test_generate_report.py`](../test_generate_report.py)
- **Target architecture:** React 18/Vite, Node.js/Express, PostgreSQL 15/Docker

## Executive result

**The specified target web application is not implemented.** The repository
contains a legacy Python CLI/scheduler, but no `frontend/`, `backend/`,
`database/`, or `infra/` application implementation was found. Consequently,
the target API, UI, PostgreSQL persistence, and web acceptance scenarios
cannot be run or declared working.

The legacy CLI has a small amount of related behavior: it fetches Jira and
Confluence data, summarizes current issues, and writes Markdown and `.eml`
files. That implementation does not meet the target reporting semantics in
several important areas, including IST reporting windows, historical
snapshots, operational metrics, explicit assessment completeness, and the
09:00 IST schedule.

### Verification performed

- `python3 -m unittest -v test_generate_report` from the project root:
  **3 tests passed**. These cover a small current-state summary, basic report
  rendering, and creation/parsing of the `.eml` draft.
- `python3 -m unittest -v` from the workspace shell directory: **0 tests
  discovered**. This command is not evidence that the suite passed; use the
  explicit module command from the project root.
- No live Jira/Confluence request was made. Credentials, permissions,
  endpoint compatibility, pagination against the service, and source
  read-only behavior have not been verified live.
- No target HTTP server, browser UI, Docker Compose database, or migrations
  exist to run.

### Status key

- **No (target):** No implementation exists for the specified web application.
- **Partial (legacy):** The Python CLI has related behavior, but it does not
  fulfill the requirement as written.
- **Yes (legacy only):** The legacy CLI appears to fulfill that narrow
  behavior; this is not target-app acceptance.
- **Works — offline test:** An existing automated test exercises the behavior.
- **Static inspection only:** Code was inspected, but there is no suitable
  test or live validation.
- **Not verified:** Missing live services, credentials, implementation, or
  test coverage prevents a reliable conclusion.

## User stories and acceptance scenarios

| Requirement | Implemented? | Does it work? / evidence |
|---|---|---|
| US-1.1 — Previous complete Monday-to-Monday interval in `Asia/Kolkata`, labeled in report | No (target); no (legacy) | **No.** CLI uses `generated_at.date()` in UTC for date calculations and does not calculate or label a reporting interval. |
| US-1.2 — Retrieve all required Jira pages before calculations | Partial (legacy) | Jira search loops on `nextPageToken`; **pagination behavior is not covered by tests or live verification**. Its JQL limits results to unresolved or recently updated issues, not all historical records needed for snapshots. |
| US-1.3 — Repeatable metrics/report for fixed source data and window | No | **Not verified.** No fixed reporting-window input or deterministic-run test exists. Current generation timestamps and data retrieval are used. |
| US-2.1 — Completion count uses completion timestamp inside reporting interval | Partial (legacy) | Current `resolutiondate` is considered, but only against a lower seven-day bound from generation date; no interval end or IST reporting period is applied. |
| US-2.2 — Do not infer completion from current status alone | Partial (legacy) | Completed issues are gated on done status and a resolution date, but the date filter is not the specified reporting window. |
| US-2.3 — Upcoming due work/milestones in seven days after cutoff | Partial (legacy) | CLI lists due issues relative to generation date; no cutoff-based window or milestone query is implemented. |
| US-2.4 — Material open-work status changes from history | No | No changelog/history fetch or historical comparison exists. |
| US-3.1 — Operational measures only for confirmed incidents/service requests | No | Issue type is not requested or mapped; no incident/service-request measures exist. |
| US-3.2 — Unverified SLA visibly unavailable, never shown as zero/100% | No | No SLA measure or explicit unavailable metric state is rendered. |
| US-3.3 — Cutoff aging with proposed buckets | No | Creation date is not requested; no age buckets or cutoff snapshot are calculated. |
| US-4.1 — Each highlight names deterministic evidence | Partial (legacy) | Blockers are selected by blocked status/labels, but report rows do not identify which rule triggered each highlight. |
| US-4.2 — Highlight details limited to key, summary, owner, link | Partial (legacy) | Issue key, summary, owner, due date, and status are rendered; source issue links are not rendered. Owner names also appear for non-highlight due/completion lists. |
| US-4.3 — Evidence signals without overall RAG | Partial (legacy) | No RAG is calculated, which is consistent with the exclusion; however, no explicit report assessment-completeness state exists. |
| US-4.4 — Missing assessment inputs named; partial/not-assessed status | No | No assessment model or missing-input list exists. |
| US-5.1 — Confluence title, URL, update time, plain-text excerpt | Partial (legacy) | Basic title, link, date, and excerpt generation exists; URL and excerpt cases are only tested with a single fixture. |
| US-5.2 — Configurable maximum five pages and 300-character excerpts | Partial (legacy) | Excerpts are truncated to 300 characters, but the page limit is hard-coded to ten and neither limit is configurable. |
| US-5.3 — Confluence integration is read-only | Yes (legacy only) | Inspected code issues a content GET only. No live network audit was performed. |
| US-6.1 — Ignored Markdown and normal `.eml` addressed to configured recipients | Partial (legacy) | Both files are written; recipient and subject are populated. The focused test confirms file creation, recipient, subject substring, and body. Reporting date is generated UTC date, and filenames can overwrite same-day prior output. |
| US-6.2 — Never send email, open a mail client, or publish | Yes (legacy only) | Code writes an `EmailMessage` and prints a manual-review instruction; no send/open/publish call was found. Static inspection only. |
| US-6.3 — Required-source failure returns non-zero, identifies source, leaves no success-shaped output | Partial (legacy) | Main catches request/config errors and returns non-zero before saving if a fetch fails. Errors do not consistently identify source by name; prior same-date files remain, and writes are not atomic if output writing itself fails. |

## Functional requirements

| ID | Requirement | Implemented? | Does it work? / evidence |
|---|---|---|---|
| FR-001 | Previous complete IST week; inclusive start/exclusive end | No | CLI calculates from UTC generation date; no IST period calculation or period label. |
| FR-002 | Snapshot measures as of reporting cutoff | No | CLI reports current state at generation time, not reconstructed historical state. |
| FR-003 | Upcoming work in seven days after cutoff, including available milestones | Partial (legacy) | Due dates are checked from generation date; milestone data is not fetched. |
| FR-004 | macOS Monday 09:00 IST schedule, installed after manual validation | No (target); non-compliant (legacy) | Installer schedules Monday 09:00 UTC in local wall time (14:30 in India). It validates configuration but does not require a successful manual report. |
| FR-005 | All required paginated Jira issues for the project | Partial (legacy) | `nextPageToken` loop exists, but JQL excludes resolved issues not recently updated. No pagination test/live check. |
| FR-006 | Fetch required fields and history while minimizing data | Partial (legacy) | Requests summary, status, assignee, priority, due date, updated, resolution/date, labels. Omits issue type, created date, components, and issue history. |
| FR-007 | Weekly completion from verified timestamp in interval | Partial (legacy) | Uses resolution date relative to generation date with no upper bound; does not use reporting interval. |
| FR-008 | Completed work, material changes, and cutoff backlog/status | Partial (legacy) | Current open/status breakdown and recent completions exist; no cutoff state/history reconstruction. |
| FR-009 | Incident/request volume, cutoff backlog, aging | No | No issue-type mapping, created-date retrieval, or aging calculation. |
| FR-010 | Verified SLA metrics or explicit unavailable | No | No SLA fields, endpoint, calculation, or unavailable output. |
| FR-011 | Confirmed deterministic signals with evidence; no unsupported inference | Partial (legacy) | Blocked labels/status and overdue logic exist, but no configurable/confirmed mapping state and no trigger evidence text. |
| FR-012 | No overall RAG; explicit assessment completeness and missing inputs | Partial (legacy) | No overall RAG is produced; assessment states and named missing inputs are also absent. |
| FR-013 | Confluence page metadata and plain-text excerpt | Partial (legacy) | Fetches page results and strips HTML; limited output is rendered. API response pagination and accessibility failures are not handled explicitly. |
| FR-014 | Configurable page/excerpt limits (initially five/300) | Partial (legacy) | 300-character cap exists; page count is ten, hard-coded; no configuration settings. |
| FR-015 | Confluence read-only operations | Yes (legacy only) | Static inspection found GET-only integration; not verified against a live account. |
| FR-016 | Complete stakeholder report sections and limitations | No | CLI emits counts, issue lists, Confluence and generic next steps. It omits the required assessment, delivery narrative, operational metrics, explicit decisions/asks, and data-limitations sections. |
| FR-017 | Local Markdown and normal email draft; configured recipients | Partial (legacy) | Files and recipients are implemented; no output atomicity, collision protection, or target artifact API. |
| FR-018 | No email sending/opening/publishing or source mutation | Yes (legacy only) | No such operation found by inspection; test suite does not assert network-write absence. |
| FR-019 | Required-source failure is clear, source-specific, and leaves no success-shaped output | Partial (legacy) | Non-zero error handling exists; source identity is not consistently included, and prior same-day outputs are not invalidated or distinguished from the failed run. |
| FR-020 | Unavailable optional data is explicitly documented | No | No metric availability or limitations model in generated reports. |
| FR-021 | No credentials/auth headers/sensitive upstream bodies in output/logs | Partial (legacy) | Token is not intentionally printed and response bodies are not included in handled errors. URL is included in request errors; no redaction/security tests or runtime log audit exists. |

## Non-functional requirements

| Requirement | Implemented? | Does it work? / evidence |
|---|---|---|
| HTTPS, least privilege, protected credentials | Partial (legacy) | Config requires HTTPS URLs and uses Basic auth; credential permission scope is not verified. No target backend or secret service exists. |
| Minimize personal data; owners only for significant highlights | No | CLI issue lists include owner names for due-soon/completed items, not only risk/blocker highlights. |
| Timeouts, complete pagination, API-version compatibility, safe/atomic output | Partial (legacy) | HTTP timeout and Jira token pagination exist; there is no retry policy, full pagination test, API-version negotiation, or atomic multi-file write. |
| Auditability: generation time, period, sources, definitions, limitations | Partial (legacy) | UTC generated time exists. Reporting period, per-source status, metric definitions, and limitations are absent. |
| Maintainable configurable identifiers/mappings/recipients/schedule/limits | Partial (legacy) | Some URLs, space, and recipients are configurable; project key, schedules, page cap, metrics, and mappings are fixed or missing. |
| Automated tests use fixtures/mocks and no production credentials | Partial (legacy) | Three offline unit tests use constructed fixtures and do not call live APIs. They do not cover most specified behaviors. |

## Success criteria

| ID | Implemented? | Does it work? / evidence |
|---|---|---|
| SC-001 — Complete Jira pagination and recent Confluence pages | Partial (legacy) | Jira pagination loop exists but is not tested and uses a restricted JQL; Confluence pagination is absent. Live access not verified. |
| SC-002 — Automated IST boundary tests | No | No reporting-window implementation or boundary tests. |
| SC-003 — Verified completion timestamps within period | No | No reporting period; completion test covers one single-date fixture only. |
| SC-004 — Confirmed incident/request mappings | No | No mapping or metrics. |
| SC-005 — Missing SLA clearly unavailable | No | No SLA output. |
| SC-006 — Highlight evidence and privacy-limited fields | Partial (legacy) | Blocker selection exists but its trigger is not named; owners/due/status also appear in other issue lists. |
| SC-007 — Markdown and `.eml` generated without sending/publishing | Partial (legacy) | Basic output tested; date semantics, collision/failure behavior, and no-send behavior are not automated checks. |
| SC-008 — Required source failure is clear and avoids misleading output | Partial (legacy) | Non-zero error path is present but no source-failure tests; existing same-day outputs can remain. |
| SC-009 — Required calculation/privacy/output/failure test coverage | No | Only three narrow tests; no timezone, source failure, pagination, metrics, privacy, or atomic-write tests. |
| SC-010 — Schedule after manual validation and correct target timing | No | Existing schedule is 09:00 UTC (14:30 IST) and README documents that mismatch. |
| SC-011 — API contract tests and no-send behavior | No | Contract documentation exists, but no API server or endpoint tests exist. |
| SC-012 — UI and accessibility acceptance tests | No | No frontend/UI exists. |
| SC-013 — Database integrity/transactions/privacy tests | No | No database, migrations, or database integration tests exist. |
| SC-014 — Explicit metric as-of instant and verified historical snapshot | No | Legacy reports use current data without metric timestamp semantics or cutoff history. |
| SC-015 — Assessment completeness separate from signals and no RAG | Partial (legacy) | No RAG output, but no assessment completeness or API exists. |

## API requirements (section 10 / `openapi.yaml`)

| API operation | Implemented? | Does it work? / evidence |
|---|---|---|
| `GET /api/v1/health` | No | No Express server or route exists. |
| `GET /api/v1/configuration/status` | No | No route; Python config validation is CLI-only. |
| `POST /api/v1/report-runs` | No | No asynchronous run service or route. |
| `GET /api/v1/report-runs` | No | No persistence or route. |
| `GET /api/v1/report-runs/{runId}` | No | No run resource or route. |
| `GET /api/v1/reports` | No | No report store or route. |
| `GET /api/v1/reports/{reportId}` | No | No report review API. |
| `GET /api/v1/reports/{reportId}/artifact` | No | Legacy files are written directly; no download route. |
| OpenAPI schemas, validation, errors, lifecycle enums | Contract only | `spec/openapi.yaml` defines these; no implementation/server contract tests exist. Authentication remains an explicit decision gate. |

## UI requirements (section 11)

| Screen/behavior | Implemented? | Does it work? / evidence |
|---|---|---|
| Reports dashboard, recent periods, run states, generate confirmation | No | No frontend files or routes. |
| Report review, metrics, evidence, limitations, download controls | No | CLI Markdown output is not the specified web review UI. |
| Run status/error detail and correlation ID | No | No run service/UI. |
| Configuration/source readiness without secret exposure | No | Python CLI validates configuration locally; no UI or readiness API. |
| Keyboard, screen-reader announcements, responsive layout, heading navigation | No | No frontend implementation or accessibility tests. |

## Persistence requirements (section 12)

| Entity/rule | Implemented? | Does it work? / evidence |
|---|---|---|
| `report_runs` lifecycle and sanitized failures | No | No PostgreSQL or run records. |
| `reports` with assessment state and artifacts | No | No report persistence; files only in legacy CLI. |
| `report_metrics` with availability and `as_of_at` | No | No metric table or explicit availability. |
| `report_highlights` with evidence | No | Highlights are computed in memory; no persistence. |
| `report_context_pages` with bounded excerpt/order | No | Context is rendered directly; no persistence. |
| `report_sources` with per-source outcome | No | No source outcome records. |
| PostgreSQL constraints, indexes, transactions, migrations | No | No `database/` or `infra/` implementation found. |
| Retention/deletion/backup/artifact source of truth | Decisions approved / not implemented | PostgreSQL is authoritative; report/run/source records and child data are retained for 12 months from run completion then deleted. No automated backups; operators may use secured, user-managed `pg_dump`/restore and must expire dumps in line with retention. Run/report deletions cascade to child records; no runtime behavior can be assessed. |

## Target stack and migration readiness

| Requirement | Status |
|---|---|
| React 18/Vite target frontend | Partially implemented; React/Vite shell and test exist, but routing and report features are not implemented. |
| Node.js/Express target backend | Partially implemented; Express server scaffold binds to `127.0.0.1`, but API routes, Host/Origin checks, and integrations remain unimplemented. |
| PostgreSQL 15 via Docker | Compose file and local env example exist; Docker is unavailable here, and migrations/database integration remain unimplemented. |
| Constitution folder layout and pinned versions | T-006 scaffold complete; Node 22.23.5, React 18.3.1, Vite 8.4.1, Express 5.3.0, npm workspaces, lockfile, and ES2022 target are recorded. |
| Python legacy behavior | Partially implemented; three offline tests pass, but multiple report semantics conflict with the current target spec. |
| Safe migration/cutover with no duplicate scheduler | Not implemented; the approved target is a KeepAlive app LaunchAgent plus a separate scheduled API-trigger LaunchAgent. The legacy Python schedule must be disabled and cutover verified. |

## Recommended implementation order

1. T-004/T-005/T-007 decisions and T-006 scaffolding are recorded. Start
   T-008 PostgreSQL and migration work, then implement the T-009 API access
   controls before adding API routes.
2. Do not claim the database or server requirements are implemented until
   PostgreSQL startup, migrations, and API behavior are exercised.
3. Implement and test the reporting-window/run lifecycle and API against the
   OpenAPI contract using controlled fixtures.
4. Add UI and read-only source integrations, keeping Jira/Confluence access
   separately gated on verified URLs, credentials, permissions, mappings,
   and SLA/history availability.
5. Re-run the acceptance matrix after each feature; do not mark live source,
   schedule, privacy, or cutover requirements verified based on offline unit
   tests alone.

## Review disposition: gaps, exclusions, and nice-to-haves

The checklist's `No` and `Partial (legacy)` results are not all equivalent.
The decisions below classify them against the approved target scope. A legacy
feature does not count as implemented for the web application.

### Real in-scope gaps — implement as the target-app tasks unblock

These are not polish items and are not removed from scope:

- **Core target app:** US-1.1–US-6.1 and US-6.3; FR-001–FR-010 and
  FR-013–FR-017, FR-019–FR-021; SC-001–SC-015; all eight API operations;
  dashboard, report-review, run-status, and configuration UI; all six
  persistence entities and database constraints; target stack, tests,
  integration, and migration/cutover. They remain real gaps because the
  React/Express/PostgreSQL application is absent.
- **Legacy correctness gaps:** the 09:00 `Asia/Kolkata` schedule, IST
  reporting-window boundaries, true-vs-current-state labeling, evidence on
  highlights, omission/error limitations, and safe artifact behavior are
  specified product behaviors. They must be implemented in the target app;
  any legacy correction is separate and must not silently change a schedule
  already installed on the user's machine.
- **Not covered by the three existing tests:** pagination, reporting-window
  boundaries, historical completion/snapshot behavior, source failures,
  privacy/redaction, output collision/failure behavior, and required-data
  limitations. Add deterministic fixture tests with the relevant feature;
  live integration remains a separately gated check.

The following in-scope work is blocked pending explicit decisions; do not
silently pick an architecture or policy:

| Blocked work | Checklist areas affected | Decision/task gate |
|---|---|---|
| Local-only vs. remote exposure; auth, origin/CSRF, secret handling | API security, configuration UI, source credentials, target deployment | **Decision approved:** T-004. Bind only to loopback, reject non-loopback Host/Origin, no CORS/cookie sessions/login, and keep credentials in ignored local environment configuration. Implement/enforce in the backend before serving requests. |
| Backup/recovery and FK delete actions | Persistence, artifact exports, database operations | **Decision approved:** no automated backups; document secured, user-managed `pg_dump`/restore and expiry in line with retention. Run/report deletion cascades to associated children. Implement and test before production use. |
| Worker/retry/idempotency and missed-run behavior | US-1.3, API run submission, FR-004, SC-010, cutover | **Decisions approved / not implemented:** automatic retries are disabled; transient source failure fails the run and requires a manual rerun. Only one active run per period is allowed; duplicate submissions return 409. A single in-process worker marks leftover queued/running runs failed on startup without resuming them. A KeepAlive LaunchAgent starts the app at login; a separate scheduled LaunchAgent triggers the local API. The legacy generator schedule is retired; missed/delayed triggers are logged without catch-up. Runtime behavior remains unimplemented/unverified. |
| Exact runtime/dependency versions and package layout | Target stack, API/UI/database builds | **Partially decided:** npm and committed `package-lock.json` selected. T-006 must pin supported Node.js, React 18, Vite, Express, PostgreSQL 15 image, Compose, module format, and browser baseline before scaffolding. |
| Jira/Confluence endpoints, permissions, history, mappings, SLA | US-1–US-5; FR-002–FR-015; SC-001–SC-006 | External access and product-data confirmation. Mocked development may proceed; live claims remain unverified. |

### Explicitly out of scope — do not implement

These are constraints, not missing features. They should be enforced by
architecture and tests, not implemented as user-facing capabilities:

- **US-6.2 / FR-018:** Sending email, opening a mail client, or publishing a
  report.
- **FR-018 and the read-only requirements:** Creating, assigning, updating,
  or otherwise mutating Jira issues or Confluence content.
- **US-4.3 / FR-012 / SC-015:** Calculating an overall Green/Amber/Red status
  in v1. The absence of RAG is intentional; the missing assessment-completeness
  model remains an in-scope gap.
- **FR-011 / non-goals:** Inferring threatened commitments, milestone risk,
  or SLA breach from unapproved rules.
- **Privacy non-goals:** Per-person workload, capacity, count, or productivity
  rankings. Identifiable owner details remain limited to justified
  risk/blocker highlights.
- **Remote deployment:** Not approved by default. This is gated by T-004 and
  must not be treated as an implementation shortcut.

### Nice to have — defer until acceptance requirements pass

These items are not necessary to satisfy the current v1 specification:

- Cursor/offset pagination for report/run listing beyond the documented
  newest-record limit (maximum 100).
- Additional report presentation themes or customization beyond accessible,
  responsive, keyboard-operable requirements.
- Performance/load targets beyond those later agreed in the open operational
  requirements; do not invent thresholds.
- Extra live-source diagnostics beyond safe, read-only validation and the
  required sanitized per-source outcomes.

## Immediate action

T-004's single-user deployment boundary is approved and recorded in the
constitution, specification, and clarification dispositions. T-005's
authoritative-store, 12-month retention, cascading deletion, and manual
backup decisions are also approved. T-007's no-automatic-retry,
single-active-run, in-process worker/recovery, KeepAlive and scheduled
LaunchAgent, and no-catch-up decisions are recorded. T-006's application
scaffold is complete; runtime behavior remains to be implemented and verified.
External Atlassian access and policy confirmations remain gates for live
integration and cutover.
Approved loopback/origin protections must be implemented before the backend
serves API requests.
