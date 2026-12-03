# Implementation Plan — Weekly Jira/Confluence Status Application

- **Status:** Proposed execution plan
- **Product requirements:** `spec/specification.md`
- **Architecture principles:** `spec/constitution.md`
- **Legacy reference:** Existing Python CLI and macOS LaunchAgent

## Objective and scope

Build the target weekly reporting application with a React 18/Vite frontend,
Node.js/Express backend, and PostgreSQL 15 database running through Docker.
The application reads Jira project `MCDIFMS` and Confluence space
`MCDIFMSKB`, produces a reviewable report and local email draft, and never
sends email or writes to either Atlassian source.

The existing Python implementation is a legacy behavioral reference during
migration. It is not the target runtime. Do not remove or disable it until the
new application passes acceptance checks and an explicit cutover is approved.
Avoid running both generators for the same reporting window during cutover.

The plan uses the requested delivery phases:

1. Backend setup (database and API skeleton).
2. Frontend setup (UI skeleton and routing).
3. Feature implementation (one vertical feature at a time).
4. Integration and testing.

Planning decisions and production cutover are included as gates around those
four implementation phases.

## Phase 0 — Resolve design and environment gates

**Purpose:** Make unresolved architecture choices explicit before scaffolding.

### Work

- Pin the Node.js supported LTS patch, React 18 version, Vite, Express,
  PostgreSQL 15 image tag/digest, Docker Compose, and
  supported browser baseline. Commit lockfiles and runtime/package constraints.
- Use npm with a committed `package-lock.json`.
- **Approved for v1:** localhost-only, one local user, no login/cookie
  sessions/CORS, loopback bind and Host/Origin checks. Implement and test
  these controls before serving requests; remote exposure requires a new
  reviewed design.
- **Approved configuration workflow:** use ignored local environment
  configuration for both secrets and non-secret settings; keep Atlassian
  tokens server-side. Implement validation and redaction in the backend.
- Select the Jira and Confluence API versions/endpoints, verify authentication
  independently for each host, obtain the Jira HTTPS base URL, and confirm
  read-only access to the project and space.
- Confirm Jira issue-type mappings for incidents and service requests;
  investigate available SLA fields/endpoints. Keep unverified metrics marked
  unavailable.
- **Approved for v1:** PostgreSQL is authoritative, Markdown/`.eml` files are
  derived, and report/run/source records and their child content are retained
  for 12 months from run completion before deletion. The application does not
  automate backups;
  operators may use `pg_dump`/restore and must secure and expire dumps in
  line with the same retention policy. Run deletion cascades to sources and
  its report; report deletion cascades to its child records.
- **Approved for v1:** Do not automatically retry transient Jira/Confluence
  fetch failures; fail the run and require a manual rerun. A KeepAlive macOS
  LaunchAgent starts the app at user login; a separate scheduled LaunchAgent
  triggers the local API. Retire the legacy Python generator schedule. Use
  one worker in the Express process;
  on startup, mark leftover queued/running runs from a prior process as failed
  without resuming them. Only one active run is allowed per reporting period;
  reject another submission as a conflict. Do not automatically catch up a
  missed/delayed trigger; log a sanitized miss and require a manual rerun.
- Verify service readiness and timezone behavior for the Monday 09:00
  `Asia/Kolkata` trigger; the KeepAlive app service and separate schedule
  LaunchAgent are the approved startup model.

### Milestone M0 — Architecture and access gates accepted

- Decisions above are recorded in the specification/ADR before the affected
  code is scaffolded.
- Source access is validated with safe read-only smoke tests, or blockers are
  explicitly recorded. No production credentials are committed or logged.
- No remote deployment proceeds without an approved security/access model.

**Can proceed while blocked:** UI/API scaffolding with mocked sources and
non-secret local configuration. Live integration and release cannot pass M0
until access and policy dependencies are resolved.

## Phase 1 — Backend setup: database and API skeleton

**Purpose:** Establish the runtime, persistence foundation, and stable API
contract before building feature behavior.

### Work

1. Create the backend application under `backend/` with pinned Node.js and
   Express versions, runtime constraints, package scripts, lockfile, lint,
   formatting, and test commands.
2. Create PostgreSQL 15 development configuration under `infra/compose.yaml`;
   use a pinned PostgreSQL 15 image (never `latest`), health checks, named
   local volumes, and non-production development credentials.
3. Add database migration tooling and the initial schema for `report_runs`,
   `reports`, `report_metrics`, `report_highlights`, `report_context_pages`,
   and `report_sources`, following section 12 of the specification and
   `spec/data-model.md`.
4. Add database constraints, indexes, foreign-key deletion rules, validation
   for JSON payload shapes, period invariants, and a distinct assessment
   completeness state. Do not persist an overall RAG color in v1. Enforce
   that failed runs cannot have successful report records.
5. Implement Express app/server separation, configuration validation,
   structured redacted logging, request IDs, centralized error handling,
   input validation, and safe shutdown/database connection behavior.
6. Implement API skeletons for health, redacted configuration status, report
   run submission/list/detail, report list/detail, and artifact download as
   specified in section 10. Run creation is asynchronous and returns `202`;
   later failure is available from the run resource.
7. Add backend tests for route shapes, invalid input, not-found behavior,
   error redaction, database readiness, and migration up/down or clean
   initialization. Database migration tests must also cover period/state
   constraints, uniqueness/foreign keys, unavailable-versus-zero metrics,
   failed-run/report consistency, 12-month retention cleanup, and approved
   retry behavior.

### Milestone M1 — Backend foundation operational

- PostgreSQL 15 starts through Docker Compose and migrations create a clean
  schema reproducibly.
- Express starts with validated configuration and exposes the documented API
  skeleton with tests passing.
- No Jira token is returned to the frontend, logs, or health responses.

**Dependency:** M0 version/package/security decisions. External source access
is not required for skeleton work.

## Phase 2 — Frontend setup: UI skeleton and routing

**Purpose:** Create the React application shell and accessible routes using
the agreed API contract.

### Work

1. Scaffold React 18/Vite under `frontend/`, pin versions, add lockfile,
   runtime constraints, build/lint/test scripts, and development proxy to
   the backend.
2. Add routing and shared layout for:
   - Reports dashboard.
   - Report review.
   - Run status/error detail.
   - Configuration and source readiness.
3. Add typed-by-validation client functions (runtime schema validation where
   appropriate) for API requests and responses; centralize error/loading
   handling and request correlation display.
4. Implement empty/loading/error states and a mock API/data mode so UI work
   does not require Atlassian credentials or production data.
5. Ensure keyboard operation, accessible labels, status text in addition to
   color, responsive report reading, and safe rendering of external text.
6. Add frontend route/component tests for navigation, empty states,
   validation errors, accessible status, and mocked API responses.

### Milestone M2 — Frontend shell usable against mocks

- All specified screens are reachable through routes.
- UI tests pass with mocked data; layout and interaction are keyboard
  accessible.
- No screen displays or stores Atlassian secrets.

**Dependency:** M0 access/security decisions and M1 API shapes. Backend may be
stubbed/mocked until Phase 3 vertical slices are integrated.

## Phase 3 — Feature implementation: one vertical slice at a time

**Purpose:** Implement each user-facing capability as a complete backend,
database, and UI slice. Complete and validate each slice before beginning the
next; keep Jira/Confluence clients read-only.

### Feature 3.1 — Source readiness and configuration

- Load server-side secrets/configuration using the approved local secret
  mechanism.
- Validate required HTTPS URLs, project/space keys, recipient addresses, and
  source-specific authentication configuration.
- Return only redacted readiness and validation state to the UI.
- Test missing/malformed configuration and prove token redaction.

**Milestone M3.1:** UI readiness screen accurately identifies missing or
unverified source configuration without exposing secrets.

### Feature 3.2 — Report-run lifecycle and reporting window

- Implement timezone-aware previous-complete-week calculation in
  `Asia/Kolkata`, with `[start, end)` semantics.
- Validate optional `weekStart` as a completed Monday; reject incomplete or
  future windows.
- Persist queued/running/succeeded/failed run states, safe stage information,
  and sanitized errors. Implement the approved duplicate-run and retry policy.
- Wire dashboard submission, polling, run list, and error detail.

**Milestone M3.2:** A run can be submitted and tracked end-to-end using a
deterministic mocked worker, including failed state behavior.

### Feature 3.3 — Jira read-only integration and delivery metrics

- Implement the verified Jira client, pagination, timeouts, supported API
  version, field selection, host-safe authentication, and response validation.
- Fetch only the needed issue data and verified history. Do not infer
  historical snapshots from current Jira state.
- Implement created/completed interval counts and cutoff-snapshot
  open/status/due/overdue measures only where verified Jira history supports
  them. Otherwise label current-state observations with retrieval time and
  mark historical values unavailable. Implement operational incident/request
  measures only when mappings are confirmed.
- Keep unavailable SLA/history data explicit; do not fabricate results.
- Add mocked tests for pagination, API errors, boundary timestamps, missing
  fields, and source redaction.

**Milestone M3.3:** Jira-backed metrics and limitations appear in the report
review UI and pass focused tests.

### Feature 3.4 — Confluence read-only context

- Implement the verified Confluence client and host-specific authentication.
- Retrieve pages in modified-time descending order; cap output to five pages
  and 300 characters per normalized plain-text excerpt.
- Treat an empty successful listing as valid; record inaccessible individual
  pages as limitations; fail the run on source-level outage/authentication/
  permission failure.
- Add tests for pagination, links, timestamps, markup removal, truncation,
  empty results, inaccessible pages, and safe failures.

**Milestone M3.4:** Confluence context is linked in report review without any
source writes; source limitations are visible.

### Feature 3.5 — Risk signals and operational metrics

- Implement only deterministic, configured signals (such as blocker label or
  status and overdue work), with the triggering signal named.
- Apply confirmed incident/request mappings and the initial proposed age
  buckets (0–7, 8–30, 31–90, and 91+ days), labeling them provisional until
  stakeholders confirm or change them.
- Keep SLA unavailable until source and calculation rules are verified.
- Do not calculate an overall RAG status in v1. Do not infer threatened
  commitments, milestone risk, or SLA breaches without approved measurable
  rules.
- Test each signal, missing-field behavior, assessment state, and privacy
  constraints.

**Milestone M3.5:** Review UI shows verified highlights and metric availability
without an overall RAG status or per-person workload reporting.

### Feature 3.6 — Report rendering, persistence, and artifact review

- Render the required stakeholder sections, period/source metadata, metrics,
  limitations, Confluence excerpts, and allowed highlight details.
- Persist report content and normalized child records transactionally.
- Implement artifact generation/download for Markdown and normal `.eml`
  (`To`, subject, MIME headers; no attachments; report as the only body).
- Resolve storage-of-record and filesystem/database failure recovery per M0;
  ensure failed generation cannot expose a complete report or stale artifact.
- Add tests for formatting, recipients, subject, artifact consistency,
  collision/retry behavior, transaction failure, and secrets/privacy.

**Milestone M3.6:** A complete mocked run produces a persisted, reviewable
report and downloadable Markdown/`.eml` artifacts; no send operation exists.

**Phase 3 exit:** Every vertical slice is independently tested and integrated
with its UI route before advancing; all six feature milestones pass using
controlled fixtures.

## Phase 4 — Integration and testing

**Purpose:** Validate the full target application as one system, including
source failures, persistence, and security boundaries.

### Work

1. Integrate frontend, Express API, PostgreSQL, migrations, and local
   Docker Compose. Verify clean startup/shutdown and documented developer
   commands.
2. Run end-to-end tests for report submission, run polling, successful
   report review, artifact download, source failure, optional metric
   unavailability, and duplicate/retry behavior.
3. Run database integration tests for constraints, indexes, referential
   integrity, transaction rollback, report/run consistency, and distinction
   between unavailable metrics and zero.
4. Test timezone boundaries, API pagination, timeout/retry behavior,
   malformed responses, and sanitized failures across the entire request path.
5. Verify security: no tokens in frontend bundles/network responses/logs;
   read-only Jira/Confluence behavior; approved local/remote binding; safe
   origin/CSRF/session behavior if remote; parameterized database access.
6. Run unit, integration, and end-to-end suites; lint, build, and dependency
   checks. Record any test requiring unavailable live access.
7. With access gates passed, run a controlled read-only smoke test against
   Jira and Confluence. Compare a generated report with source records and
   manually inspect data limitations, privacy, recipients, and `.eml`
   formatting. Never send or publish it.

### Milestone M4 — Integrated application verified

- Frontend build, backend tests, database integration tests, and end-to-end
  tests pass.
- Required-source failure is visible and cannot yield a success-shaped report.
- Security/privacy checks pass; no Jira/Confluence writes or email sends occur.
- Live integration is verified or explicitly blocked on an external access
  gate; no unverified behavior is represented as live-validated.

## Phase 5 — Deployment, scheduling, and migration cutover

**Purpose:** Put the verified app into its intended local environment and
transition safely from the Python implementation.

### Work

- Finalize a local Docker Compose deployment for the frontend/backend/
  PostgreSQL components with safe ports, persistent database volume,
  health/readiness checks, and documented secret mounting.
- Implement a KeepAlive macOS LaunchAgent for the app service and a separate
  scheduled LaunchAgent trigger so reports target Monday 09:00 `Asia/Kolkata`
  regardless of machine display timezone. Verify on the target Mac that
  missed/delayed triggers are logged and do not run catch-up reports.
- Add startup/recovery instructions, database backup and retention procedures,
  and operator guidance consistent with M0 decisions. Retention must enforce
  the approved 12-month period; document user-managed `pg_dump`/restore,
  backup security, and expiry (without automated backups).
- Run a successful manual report before enabling the schedule.
- Define a cutover checklist: stop/disable the Python LaunchAgent, ensure only
  one generator owns each reporting window, preserve required legacy reports,
  verify the new schedule, and provide rollback to the Python CLI if needed.
- Do not delete the Python implementation until the new app has passed the
  agreed observation period and rollback decision is approved.

### Milestone M5 — Local deployment and controlled cutover

- The web application starts reproducibly with pinned dependencies and
  PostgreSQL 15.
- One manual report is validated before scheduling.
- Schedule behavior matches Monday 09:00 `Asia/Kolkata`; missed-run and
  rollback behavior are documented.
- Python-to-web cutover is explicit, reversible, and does not create duplicate
  reports or send email.

## Dependencies and critical path

```text
M0 decisions/access
        |
        v
M1 Backend setup (PostgreSQL + API skeleton)
        |
        v
M2 Frontend setup (React UI skeleton + routing)
        |
        v
M3.1 -> M3.2 -> M3.3 -> M3.4 -> M3.5 -> M3.6
        |
        v
M4 Integration and testing
        |
        v
M5 Deployment, schedule, and migration cutover
```

Backend skeleton work and mock-driven frontend work can proceed before live
Atlassian access is restored. Jira/Confluence feature completion and live
acceptance cannot pass without verified URLs, permissions, and source
behavior. Do not represent a mocked integration as live validation.

## Definition of done

- All four requested delivery phases pass their milestones.
- The target React/Express/PostgreSQL application satisfies the acceptance
  criteria in `spec/specification.md`.
- Offline tests and end-to-end tests pass; live integration is verified or
  accurately recorded as externally blocked.
- Reports and artifacts are source-backed, private, reviewable, and correctly
  labeled with period, timezone, generation time, and limitations.
- Jira/Confluence remain read-only; email is never sent or opened by the
  application.
- Schedule and Python cutover behavior are validated and reversible before
  the legacy generator is retired.
