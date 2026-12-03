# Implementation Tasks

- **Source:** `spec/plan.md`, aligned with `spec/specification.md` and
  `spec/constitution.md`
- **Status:** T-001 through T-003 are complete; the remaining tasks are not
  started or are blocked on the decisions/dependencies listed below.
- **Ordering:** Low-risk, high-value clarification and contract work comes
  first, followed by its prerequisites and dependent implementation. A task
  marked blocked must not be started until its listed decisions/dependencies
  are complete.

## Priority and complexity

- **Priority P1:** Required for a safe, useful first release.
- **Priority P2:** Required for the complete target scope, but can follow P1
  foundations.
- **Complexity:** Low, medium, or high, based on uncertainty, breadth, and
  integration burden.
- **Risk / gain:** Qualitative delivery risk and expected benefit; ordering
  favors low-risk, high-gain tasks when dependencies permit.

## Task list

| ID | Priority | Complexity | Risk / gain | Status | Depends on |
|---|---|---|---|---|---|
| T-001 | P1 | Low | Low / High | Done | None |
| T-002 | P1 | Medium | Medium / High | Done | T-001 |
| T-003 | P1 | Medium | Medium / High | Done | T-001, T-002 |
| T-004 | P1 | High | High / High | Decision approved; controls pending T-009 | T-001 |
| T-005 | P1 | Medium | Medium / High | Decisions approved; implementation in T-008/T-017 | T-001 |
| T-006 | P1 | High | High / High | Done; Compose runtime verification deferred to T-008 | T-001, T-004 |
| T-007 | P1 | Medium | Medium / High | Decisions approved; implementation/verification pending | T-001, T-004, T-005 |
| T-008 | P1 | Medium | Medium / High | Blocked on T-003–T-006 | T-003, T-004, T-005, T-006 |
| T-009 | P1 | Medium | Medium / High | Blocked on T-004, T-006 | T-004, T-006 |
| T-010 | P1 | High | High / High | Blocked on T-002–T-009 | T-002, T-003, T-004, T-005, T-006, T-007, T-008, T-009 |
| T-011 | P1 | High | High / High | Blocked on T-006, T-008 | T-006, T-008 |
| T-012 | P1 | High | High / High | Blocked on T-006–T-011 | T-006, T-007, T-008, T-009, T-010, T-011 |
| T-013 | P2 | High | High / High | Blocked on external access and T-010, T-012 | T-004, T-007, T-010, T-012 |
| T-014 | P2 | High | High / High | Blocked on external access and T-010, T-012 | T-004, T-007, T-010, T-012 |
| T-015 | P1 | High | High / High | Blocked on T-001, T-013 | T-001, T-013 |
| T-016 | P1 | High | High / High | Blocked on T-010–T-015 | T-010, T-011, T-012, T-013, T-014, T-015 |
| T-017 | P2 | High | High / High | Blocked on T-016 and release decisions | T-016 |

### T-001 — Align clarified reporting semantics across project documents

- **Scope:** Update `spec/specification.md`, `spec/plan.md`, and any affected
  dispositions in `spec/clarify.md` using decisions already recorded in the
  approved clarifications. Do not invent new business rules.
- **Risk / gain:** Low implementation risk and high gain: prevents misleading
  historical metrics and conflicting implementation behavior.
- **Acceptance checks:**
  - Every metric states its as-of time; current observations are never
    represented as historical cutoff snapshots without verified history.
  - v1 does not claim authoritative RAG or infer threatened commitments while
    required policy inputs remain unapproved; missing inputs are visible.
  - Age buckets are consistently labeled proposed/configurable until approved.
  - Confluence source-level failure and individual-page omission behavior is
    consistent in requirements and plan.
  - No new stakeholder policy is silently selected.

### T-002 — Publish API contract and canonical lifecycle states

- **Scope:** Define request/response schemas, status/error enums, validation,
  run lifecycle, pagination, artifact content types, and safe error shape for
  the endpoints in specification section 10. Identify unresolved auth and
  idempotency decisions instead of assuming them.
- **Risk / gain:** Medium risk; high gain by enabling independent backend and
  frontend work against one contract.
- **Acceptance checks:** Every planned endpoint has an example request and
  response, success/failure states, validation behavior, and testable schema.
  Run, assessment, source, and metric-availability states agree across API,
  UI, and persistence requirements.
- **Completion:** Added `spec/openapi.yaml` as the machine-readable contract
  and aligned section 10 of `spec/specification.md`. YAML parsing, all eight
  operation IDs, 60 local schema references, response declarations, endpoint
  coverage, and canonical lifecycle enums were checked. No backend server
  exists yet, so live HTTP endpoint verification is deferred to T-010.

### T-003 — Define data model and migration acceptance criteria

- **Scope:** Reconcile the entities in specification section 12 with the
  canonical states from T-001/T-002; document keys, relations, constraints,
  indexes, retention implications, and transaction boundaries in
  `spec/data-model.md`. Reflect the approved T-005 storage/retention decisions
  and keep unresolved T-007 worker/idempotency behavior as an explicit gate.
- **Risk / gain:** Medium risk; high gain by avoiding a costly schema/API
  mismatch.
- **Acceptance checks:** Every persisted field has a purpose and lifecycle;
  unavailable values are distinct from zero; failed runs cannot appear to
  have complete reports; migration acceptance includes PostgreSQL 15 clean
  initialization, invariant/constraint tests, and rollback/reinitialization.
  T-003 does not implement SQL migrations.
- **Completion:** Added `spec/data-model.md`, aligned specification section 12
  and Phase 1 migration checks, and corrected the dependency on T-002.
  Cross-document links, lifecycle enums against `openapi.yaml`, approved
  T-005 policies, remaining T-007 gates, PostgreSQL 15 acceptance criteria,
  and whitespace were checked.
  No SQL migration or live database was available or changed; implementation
  remains T-008.

### T-004 — Approve deployment, access-control, and secret-handling model

- **Scope:** Decide localhost-only vs. remote exposure, authentication and
  authorization, session/origin protections as applicable, configuration
  editing boundaries, and approved backend-only secret loading.
- **Risk / gain:** High risk and high gain; mandatory before network exposure
  or credential-handling implementation.
- **Acceptance checks:** A documented decision states the threat boundary,
  who may use the app, how secrets are supplied/redacted, and which deployment
  modes are permitted. Remote exposure remains prohibited until approved
  controls are implemented and tested.
- **Decision:** Approved for v1: one local user; bind backend to `127.0.0.1`;
  no login or cookie-based sessions; reject non-loopback Host/Origin requests;
  same-origin frontend only; no CORS; credentials and non-secret settings
  supplied through ignored local environment configuration, not browser
  requests or UI editing. Any remote exposure requires a new reviewed design.
- **Implementation status:** Decision complete; enforcement remains part of
  T-009 before the API serves requests. Do not mark runtime security verified
  until those controls have tests.

### T-005 — Approve artifact storage, retention, deletion, and recovery

- **Scope:** Select the authoritative report/artifact store and define
  retention, deletion, backup, and recovery behavior for report records and
  generated Markdown/`.eml` files.
- **Risk / gain:** Medium-to-high risk; high gain by making persistence and
  artifact consistency implementable.
- **Acceptance checks:** The decision identifies the source of truth,
  filesystem/database failure behavior, retention owner, backup expectations,
  and deletion semantics.
- **Decision:** PostgreSQL is authoritative for persisted report content,
  metrics, highlights, context pages, and email body. Markdown and `.eml`
  downloads are derived from persisted content and may be regenerated;
  filesystem copies are not authoritative. Derived-file failure must not
  corrupt or hide the persisted report.
- **Decision:** Retain report/run/source records, report and email bodies,
  metrics, highlights (including owner display names), and context excerpts
  for 12 months from run completion, then delete the run, report, and child
  records. Do not retain derived filesystem copies beyond the same period.
- **Decision:** The application will not automate backups. Operators may use
  `pg_dump`/restore; they must secure dumps and expire them in line with the
  12-month data-retention policy. Delete a run with cascading deletion of its
  source outcomes and associated report; deleting a report cascades to its
  metrics, highlights, and context pages.
- **Implementation:** Add retention cleanup and document manual backup,
  restore, dump security, and expiry procedures in the database and release
  work.

### T-006 — Pin the runtime and establish repository application scaffolding

- **Scope:** Select and record supported Node.js LTS, React 18, Vite, Express,
  module format, browser baseline, PostgreSQL 15 image reference, and Compose
  version. Create the constitution-compliant `frontend/`, `backend/`, and
  `infra/` application skeletons with lockfiles and standard commands. Use npm
  with a committed `package-lock.json`.
- **Selected versions:** Node.js 22.23.5, React/React DOM 18.3.1, Vite 8.4.1,
  Express 5.3.0, ECMAScript modules, npm workspaces, and an ES2022 browser
  target. PostgreSQL uses the `postgres:15` image on the Compose Specification.
- **Risk / gain:** Medium risk; high gain by establishing reproducible
  development foundations.
- **Acceptance checks:** Runtime constraints and exact dependency resolutions
  are committed; frontend/backend install, lint/test/build commands run;
  no secrets or sensitive generated reports are added.
- **Completion:** Added frontend/backend workspaces, local-only dev servers,
  the initial accessible dashboard shell, PostgreSQL Compose configuration,
  environment examples, and npm scripts/lockfile. `npm test`, `npm run lint`,
  and `npm run build` pass; npm audit reports no vulnerabilities. Compose YAML
  parses, but Docker is unavailable in this environment, so container startup
  is deferred to T-008 validation.

### T-007 — Define run execution, retry, idempotency, and scheduling behavior

- **Scope:** Use one worker in the Express process; on startup, mark leftover
  queued/running runs from a prior process as failed without resuming them.
  Allow one active run per reporting period; reject a duplicate submission as
  a conflict. Automatic retries are out of scope: transient source failures
  fail the run, and recovery requires a manual rerun as a new run. A KeepAlive
  macOS LaunchAgent starts the app at user login; a separate scheduled
  LaunchAgent triggers the local API. Retire the legacy Python generator
  schedule. Do not automatically catch up a missed trigger; log a sanitized
  miss and require a manual rerun.
- **Risk / gain:** Medium risk; high gain for reliable operations.
- **Acceptance checks:** One active run per period is enforced and conflicts
  return 409; a terminal run may be manually rerun as a new run; automatic
  source retries do not occur; startup marks abandoned queued/running runs
  failed and does not resume them. The service starts at user login; the
  scheduled agent triggers the local API. A missed/delayed trigger is logged
  and never catches up automatically. Verify the legacy Python schedule is
  disabled and only one scheduled trigger remains.

### T-008 — Scaffold PostgreSQL 15 and migrations

- **Scope:** Add the development Compose database, readiness checks, safe
  local configuration, migration tooling, and initial schema from T-003.
- **Risk / gain:** Medium risk; high gain as the persistence foundation.
- **Acceptance checks:** A clean PostgreSQL 15 instance starts locally;
  migrations initialize and roll back or reinitialize deterministically;
  credentials are non-production and no database state is tracked.

### T-009 — Scaffold Express app and safe service foundations

- **Scope:** Separate app/server startup; add validated configuration,
  structured redacted logging, request IDs, centralized errors, input
  validation, database readiness, and graceful shutdown.
- **Risk / gain:** Medium risk; high gain as the shared API foundation.
- **Acceptance checks:** Startup fails clearly on invalid required
  configuration; health/readiness responses disclose no secrets; errors are
  sanitized; focused tests pass.

### T-010 — Implement API skeleton against the published contract

- **Scope:** Implement health, redacted source/config status, report-run
  submission/list/detail, report list/detail, and artifact download routes.
- **Risk / gain:** High risk; high gain because it connects persistence and
  frontend work.
- **Acceptance checks:** Routes validate inputs, return documented schemas
  and errors, enforce approved access controls, and pass route/DB tests.

### T-011 — Scaffold React UI shell and API client

- **Scope:** Add dashboard, report-review, run-status, and readiness routes;
  shared layout; runtime-validated API client; mock mode; loading, empty, and
  error states.
- **Risk / gain:** Medium risk; high gain for early user feedback without live
  credentials.
- **Acceptance checks:** Routes work against contract fixtures; UI is
  keyboard-operable and displays status without relying on color alone; no
  credentials enter browser code.

### T-012 — Implement report-run lifecycle and reporting-window feature

- **Scope:** Implement previous-complete-week calculation in
  `Asia/Kolkata`, completed-Monday validation, asynchronous run state,
  approved idempotency/retry, dashboard submission, polling, and run errors.
- **Risk / gain:** High risk; high gain as the first end-to-end feature slice.
- **Acceptance checks:** Boundary tests verify inclusive Monday start and
  exclusive next-Monday end; invalid/future/incomplete windows are rejected;
  deterministic mocked runs succeed and fail visibly without success-shaped
  reports.

### T-013 — Implement read-only Jira integration and verified metrics

- **Scope:** After Jira URL, API version, credentials, permissions, issue-type
  mappings, fields, and history availability are confirmed, implement
  pagination, validation, timeouts, supported metrics, and limitations.
- **Risk / gain:** High risk; high gain for core report data.
- **Acceptance checks:** Only read operations occur; historical claims require
  verified history; unverified SLA/mappings are unavailable; fixtures cover
  pagination, failures, timestamps, and redaction.

### T-014 — Implement read-only Confluence context integration

- **Scope:** After Confluence URL/API/auth/permissions are confirmed, list
  recent pages, order by update time, include at most five normalized
  300-character excerpts, and record item-level omissions.
- **Risk / gain:** High risk; high gain for report context.
- **Acceptance checks:** Empty successful listings are valid; source-level
  failures fail the run; inaccessible individual pages are recorded as
  limitations; no source writes occur.

### T-015 — Implement deterministic signals and approved operational measures

- **Scope:** Implement only approved blocker/risk signals, confirmed issue-type
  mappings, and approved age buckets. Keep unapproved RAG, SLA, or commitment
  inferences unavailable.
- **Risk / gain:** High risk; high gain for trustworthy report conclusions.
- **Acceptance checks:** Each highlight names its evidence; missing policy/data
  yields an explicit incomplete assessment; no individual productivity
  measures are exposed.

### T-016 — Implement report rendering, persistence, and reviewable artifacts

- **Scope:** Render report sections, source metadata, limitations, and
  supported metrics; persist transactionally; generate Markdown and a normal
  `.eml` with configured `To`, subject, MIME headers, and no attachments.
- **Risk / gain:** High risk; high gain for the primary user outcome.
- **Acceptance checks:** Output is deterministic for fixed inputs; artifact
  storage follows T-005; failure cannot expose a complete/stale report; no
  send or publish operation exists.

### T-017 — Integrate, verify, deploy, and cut over safely

- **Scope:** Run frontend/backend/database integration and end-to-end tests,
  privacy/security checks, controlled live read-only smoke tests, local
  deployment, schedule validation, backup/retention procedures, and an
  approved rollback-capable migration from the Python implementation.
- **Risk / gain:** High risk; required release gate.
- **Acceptance checks:** Unit, integration, and end-to-end checks pass; live
  tests are explicitly marked blocked if external access is unavailable;
  schedule is verified at Monday 09:00 `Asia/Kolkata`; cutover prevents two
  active generators for one reporting window and has a rollback procedure.

## Dependency order

1. T-001 resolves known semantic conflicts from already approved requirements.
2. T-002 and T-003 establish consistent API and persistence contracts.
3. T-004 and T-005 decisions are recorded; implement and test the access
   controls, retention, deletion, and operator-managed backup procedures in
   their dependent tasks. T-007 still requires explicit scheduling/retry
   decisions before worker/scheduler behavior is built.
4. T-006 establishes pinned tooling after required decisions; T-008 and T-009
   then build the backend foundation.
5. T-010 and T-011 can proceed in parallel once the contract and foundations
   are stable.
6. T-012 is the first vertical feature. T-013 and T-014 are independently
   gated on their respective external source access and can proceed in
   parallel; T-015 and T-016 consume their verified outputs.
7. T-017 is the final release/cutover gate.

## Current blockers

- T-006 scaffold is complete; T-008 must start and verify PostgreSQL with
  Docker Compose before database implementation proceeds.
  T-004/T-005 decisions are recorded. T-007's no-retry, duplicate-run,
  in-process worker/recovery, KeepAlive app service, scheduled trigger, and
  no-catch-up decisions are recorded; implementation and verification remain
  pending.
- Jira/Confluence URLs, API/auth access, Jira mappings, SLA rules, and history
  support require external verification.
