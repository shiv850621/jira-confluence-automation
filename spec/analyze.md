# Task and Specification Analysis

**Status:** Initial provisional analysis; superseded by `spec/tasks.md` for
current task status and ordering

**Requested input:** `spec/tasks.md` — absent when this analysis was created

**Analyzed instead:** Work packages and milestones in `spec/plan.md`, checked
against `spec/specification.md`, `spec/constitution.md`, and the documented
clarifications in `spec/clarify.md`.

This document does not claim that tasks from `tasks.md` were inspected. The
task inventory below is derived from the implementation plan. `spec/tasks.md`
was subsequently created and is the current task-level source of truth.

## Complexity scale

- **Low:** Bounded, well-defined change with few external dependencies.
- **Medium:** Several modules or test paths; manageable with settled interfaces.
- **High:** Cross-system, security-sensitive, data-dependent, or blocked by
  unresolved external/policy decisions.

## Task assessment

### Phase 0 — Decisions and access gates

| ID | Plan work package | Complexity | Main risks | Dependencies / exit condition |
|---|---|---|---|---|
| P0-1 | Pin runtime, libraries, container image, and browser support | Medium | Versions may conflict with current toolchain or security support; Docker image tags may not be reproducible if mutable | npm/package-lock is selected; pin remaining exact versions before scaffolding |
| P0-2 | Decide localhost-only vs. remote deployment and security model | High | Sensitive Jira data/owner details exposed if approved loopback/Host/Origin controls are not enforced | Decision approved: localhost-only, one local user, no login/cookie sessions/CORS, bind to `127.0.0.1`; implement and test before serving requests |
| P0-3 | Define configuration editing/validation and secret handling | High | UI/API could leak or persist Atlassian tokens; settings changes may not take effect consistently | Depends on P0-2 and chosen secret source; test redaction and reload behavior |
| P0-4 | Verify Jira and Confluence URLs, API versions, auth, permissions, and read-only access | High | Prior access failures; product-specific API/auth behavior; live integration cannot be accepted without credentials and permissions | External Jira/Confluence admin access; safe read-only smoke tests for both sources |
| P0-5 | Confirm issue types, required field mappings, and SLA availability | High | Wrong issue-type filters corrupt operational metrics; SLA can be unavailable or semantically different from assumed rules | Depends on P0-4 and stakeholder confirmation; leave unverified measures unavailable |
| P0-6 | Decide data/artifact source of truth, retention, deletion, and backups | High | DB/file divergence, sensitive content retained too long, operator-managed dumps not secured/expired | Decisions approved: PostgreSQL authority, derived files, 12-month retention from run completion, cascading child deletion, no automated backups; document secured `pg_dump`/restore and expiry |
| P0-7 | Define asynchronous run ownership, recovery, and duplicate-run semantics | Medium | In-process processing may lose active work during restart | One Express-process worker marks leftover queued/running runs failed on startup; no retries, manual rerun only, and active duplicates return 409. These policies are approved |
| P0-8 | Implement and validate LaunchAgent startup and missed-run behavior | High | UTC/local-time drift; schedule may fire while the local API is unavailable | KeepAlive app service and separate scheduled trigger are approved; missed/delayed triggers are logged without catch-up. Verify service readiness and Monday 09:00 `Asia/Kolkata` on target environment |

### Phase 1 — Backend, database, and API skeleton

| ID | Plan work package | Complexity | Main risks | Dependencies |
|---|---|---|---|---|
| P1-1 | Scaffold backend with pinned Node/Express runtime, scripts, lint, and tests | Medium | Monorepo/package boundaries and CommonJS/ESM or JS/TS choices remain underspecified | P0-1; agree package layout and module system |
| P1-2 | Add PostgreSQL 15 Docker Compose service, health checks, and volume | Medium | Development secrets/ports or persistent volume may be unsafe; image pin may be mutable | P0-1, P0-2; container setup must not be exposed unintentionally |
| P1-3 | Add migrations and initial report/run/source schema | High | Retention cleanup and cascading deletion must match the approved logical model | T-003 logical model and approved T-005 decisions; implement and integration-test |
| P1-4 | Add constraints, indexes, lifecycle rules, assessment state, and failed-run invariants | High | Specification leaves several constraints and partial-assessment semantics unresolved | P1-3; align DB, API, and UI enums before migration |
| P1-5 | Implement Express app/server, config, logging, errors, request IDs, validation, shutdown | High | Security leakage, unhandled worker failures, unsafe readiness reporting, and validation gaps | P0-2, P0-3, P1-1 |
| P1-6 | Implement health/config/report-run/report/artifact API skeletons | High | Runtime implementation must preserve the published OpenAPI contract and localhost-only boundary | T-002 OpenAPI contract, P0-2, remaining T-007 decisions, P1-3–P1-5 |
| P1-7 | Add route, error, migration, and DB-readiness tests | Medium | Mock-only tests may miss database constraint/transaction behavior | P1-3–P1-6; include real PostgreSQL integration tests in later phase |

### Phase 2 — Frontend shell and routing

| ID | Plan work package | Complexity | Main risks | Dependencies |
|---|---|---|---|---|
| P2-1 | Scaffold React 18/Vite, scripts, lockfile, proxy, and runtime constraints | Medium | Exact versions and browser baseline are still a Phase 0 gate | P0-1 |
| P2-2 | Add dashboard, review, run-status, and configuration routes/layout | Medium | Screen scope may imply configuration editing when spec currently only defines readiness display | P1-6 API contract; resolve UI/config scope |
| P2-3 | Add validated API client and centralized loading/error handling | Medium | No machine-readable request/response schema currently exists | P1-6; define schemas and error envelope |
| P2-4 | Add mock API mode and empty/loading/error states | Medium | Mock data can drift from real contracts and give false confidence | P2-3; share fixtures/schema validation |
| P2-5 | Implement accessibility, responsive layout, and safe external-text rendering | Medium | Confluence/Jira text may contain markup or hostile content; no detailed WCAG target named | P0-2; sanitize/render as text and choose accessibility target |
| P2-6 | Add route/component tests | Medium | Tests may miss keyboard/screen-reader behavior without explicit criteria | P2-2–P2-5; define minimum accessible test coverage |

### Phase 3 — Vertical feature slices

| ID | Plan work package | Complexity | Main risks | Dependencies |
|---|---|---|---|---|
| P3-1 | Source readiness, server-side config, and redacted status | High | “Credentials configured” status can reveal sensitive operational information; authentication/config workflow unresolved | P0-2–P0-4, P1-5, P2-2 |
| P3-2 | Run lifecycle, reporting window, persistence, polling, duplicate/manual rerun | High | Schedule ownership and missed-run recovery remain undefined; automatic retries are disabled | Remaining T-007 schedule decisions, P1-3–P1-6, P2-2 |
| P3-3 | Jira integration, pagination, history, delivery and operational metrics | High | External access, Jira edition/API, changelog availability, cutoff reconstruction, issue-type mapping, and SLA semantics | P0-4–P0-5, P3-2 |
| P3-4 | Confluence integration, page ordering, excerpts, limitations | High | API version/auth may differ from Jira; page listing/content permission behavior uncertain | P0-4, P3-2 |
| P3-5 | Deterministic risk signals and operational metrics | High | Specification/plan differ on approved vs. proposed age buckets; signal source quality may cause misleading highlights | P0-5, P3-3; stakeholder approval for any authoritative policy |
| P3-6 | Report rendering, persistence, artifact download, and consistency | High | Multi-record database writes and derived-file failures require clear transaction and regeneration behavior | Approved PostgreSQL source of truth and artifact behavior; P1-3–P1-6, P3-2–P3-5 |

### Phase 4 — Integration and testing

| ID | Plan work package | Complexity | Main risks | Dependencies |
|---|---|---|---|---|
| P4-1 | Integrate frontend, backend, PostgreSQL, Compose startup/shutdown | High | Port/origin configuration, service readiness, migrations, and local secret injection may differ across environments | P1-1–P1-6, P2-1–P2-4 |
| P4-2 | End-to-end report-run, review, artifact, failure, manual-rerun scenarios | High | Required-source failure and artifact consistency span all system layers | P3-1–P3-6 |
| P4-3 | DB integration tests for constraints, transactions, and consistency | High | Requires a disposable PostgreSQL environment and deterministic cleanup | P1-3–P1-4, P3-2, P3-6 |
| P4-4 | Cross-system timezone, pagination, timeout, malformed-response tests | High | Tests may not match real Atlassian API behavior; verify failures do not trigger automatic retries and manual reruns create new runs | P0-4, P0-7, P3-2–P3-4 |
| P4-5 | Security/privacy review: secrets, source read-only behavior, access controls, DB queries | High | Approved loopback/Host/Origin controls must be enforced; real source writes must be prevented by design, not just tests | P0-2–P0-3, P3-1, P3-3–P3-4 |
| P4-6 | Run full unit/integration/E2E, lint, build, dependency checks | Medium | No CI workflow, supported browser matrix, or required coverage threshold is specified | P1-1, P2-1, prior phases |
| P4-7 | Live read-only smoke test and manual output/privacy review | High | Blocked by external credentials, permissions, Jira URL, mappings, and safe test window | P0-4–P0-5, P3-3–P3-6 |

### Phase 5 — Deployment, schedule, and cutover (in plan, beyond requested four)

| ID | Plan work package | Complexity | Main risks | Dependencies |
|---|---|---|---|---|
| P5-1 | Local Compose deployment, safe ports, DB volume, health, secret mounting | High | Development Compose is not automatically production deployment; backup and secret handling need operational ownership | P0-1–P0-3, P4-1, P4-5 |
| P5-2 | Scheduler/worker execution at Monday 09:00 IST | High | DST/timezone or service-readiness failures may prevent a run | Approved LaunchAgent model; verify on target Mac; P0-8, P4-2, P5-1 |
| P5-3 | Startup, recovery, backup, retention, operator documentation | High | Cleanup and user-managed backup procedures must match approved retention | P0-6, P5-1 |
| P5-4 | Manual validated run, legacy scheduler stop, controlled cutover and rollback | High | Duplicate/missed reports or loss of legacy reports; rollback acceptance/observation period undefined | P4-7, P5-1–P5-3 |
| P5-5 | Retire Python implementation after observation period | High | No observation-period length, owner, or retirement approval gate defined | P5-4; explicit release/cutover approval |

## Dependency assessment

The plan's broad order is sensible, but the written critical-path diagram is
overly serial and some dependencies are missing:

1. **Phase 0 gates should be split by blocking effect.** Versioning, package
   layout, and security decisions block scaffolding; external credentials and
   Jira mappings block live integration but need not block mock-driven
   backend/frontend skeletons.
2. **Backend and frontend skeletons can proceed in parallel** after the API
   contract and basic runtime/security decisions are agreed. The plan says
   frontend depends on M1 API shapes but its diagram makes all of M1 precede
   M2; distinguish contract definition from completed backend implementation.
3. **Vertical slices are not strictly linear.** Jira and Confluence clients
   can be developed/tested independently after shared run lifecycle and API
   contracts; rendering/storage depends on both data slices. Sequence by
   dependencies rather than enforcing P3-1 through P3-6 as one chain.
4. **Database schema must wait for artifact/retention decisions.** P1 schema
   work currently precedes the P0 authoritative-store decision in the written
   diagram only nominally; enforce that M0 decision as a hard prerequisite.
5. **Scheduling/cutover is outside the four named phases** but is essential
   to product scope. Treat deployment and cutover as a distinct release phase
   with its own acceptance gate, not as an implied part of integration tests.
6. **Live testing is not a substitute for offline verification.** Keep all
   calculation, failure, privacy, and report tests deterministic and mocked;
   live access is a separately gated validation task.

## Gaps, contradictions, and unclear requirements

### A. Missing task artifact and task traceability

- `spec/tasks.md` does not exist. There are no task IDs, per-task completion
  states, estimates, assignees, or acceptance checks to review directly.
- The plan has phase work packages but no task-level checklist linking each
  requirement/acceptance criterion to implementation and test tasks.
- Add `tasks.md` from the approved plan, with stable IDs, dependencies,
  acceptance checks, and status placeholders. Do not copy the full plan as
  task entries without decomposition.

### B. Contradictions or mismatches across current artifacts

1. **Metric date and snapshot conflict:** The specification's clarified rule
   says overdue/due-soon metrics use reporting cutoff dates, while earlier
   functional requirements describe evaluating snapshots at the cutoff. The
   plan partly implements cutoff status where history exists, but does not
   state precisely which metrics degrade to generation-time observations.
   Define each metric's as-of timestamp and unavailable behavior in one table.
2. **Age bucket status conflict:** Clarification calls buckets
   `0–7/8–30/31–90/91+` proposed, while the specification and plan describe
   them as initial/approved implementation values. Decide whether they are
   prototype defaults or require stakeholder approval, then label consistently.
3. **RAG/assessment mismatch:** The specification still has user stories and
   API/model fields for proposed RAG status, while clarified behavior and
   plan say not to calculate authoritative RAG and identify missing fields.
   Separate color from assessment completeness and explicitly define whether
   any provisional RAG is shown in v1.
4. **UI/configuration mismatch:** The configuration screen is described as
   readiness-only with token management outside browser, but plan includes
   “configuration editing” decisions without defining a supported editor.
   State exactly which settings are displayed/editable and how backend config
   reload works.
5. **Source-fetch semantics mismatch:** Required-source failure is fatal, but
   inaccessible individual Confluence pages may be skipped. Define whether
   the page-read failure is an optional-item limitation or a permission
   failure that makes the whole source unavailable.
6. **Artifact storage mismatch:** Data flow says persist reports and write
   local artifacts; plan recognizes unresolved storage-of-record. API artifact
   endpoints, retention, deletion, and backup cannot be finalized until this
   decision is made.
7. **Scheduling mismatch:** Specification still says Mac availability and
   questions missed-run behavior, while plan proposes target scheduling but
   has no concrete worker/scheduler architecture or exact missed-run policy.
8. **Version commitment mismatch:** Constitution requires exact versions and
   says pin them during scaffold; plan places this in Phase 0. No specific
   versions or package-manager decision exists yet, so M1 cannot start
   reproducibly.
9. **State and API mismatch:** API has run status plus a vague `stage`;
   database lists `rag_status` values, while UI says “not fully assessed.”
   Define canonical enums and error states across schema, endpoints, and UI.
10. **“Report for completed week” API ambiguity:** `weekStart` must be a
    completed Monday, but no exact comparison/as-of date is defined for
    historical reruns, UTC serialization, or timezone offsets.

### C. Missing implementation artifacts

At the time of this analysis, the spec directory includes constitution,
specification, clarification review, and plan; it has no `tasks.md`. For a
build-ready web project, also add or schedule:

- Architecture decision records for deployment/authentication, worker/
  scheduler, artifact source of truth, and retention.
- OpenAPI/API schema (or equivalent machine-readable contract) with
  request/response examples and error codes.
- ER diagram or versioned migration design aligned with the API's assessment
  and source-status states.
- Threat model and data classification/retention policy before any remote
  exposure.
- Environment template with placeholders, secret-loading instructions, and
  safe local Compose configuration.
- CI workflow for frontend/backend tests, lint, builds, migration checks, and
  dependency/security scanning.
- Migration/cutover and rollback runbook for the legacy Python scheduler and
  report artifacts.

### D. Acceptance and estimation gaps

- No implementation estimates, owners, or task statuses are provided.
- No test coverage threshold, CI gate, supported browser matrix, runtime
  target, source volume, timeout budget, or report-size limit is defined.
- No endpoint-specific authentication/rate limit/idempotency/retry details
  are approved.
- No detailed definition of “material status changes,” acceptable history
  coverage, or “historical state unavailable” output is specified.
- No stakeholder decision/ask generation criteria or whether these are
  manually authored vs. derived from source data is defined.
- No handling rules for malformed source dates, deleted issues, duplicate
  Jira keys across projects, timezone-naive timestamps, or changing project
  configuration are stated.

## Recommended next actions

1. Create `spec/tasks.md` with stable IDs mapped to the plan milestones and
   acceptance criteria. Mark the current state as unstarted/blocked rather
   than assuming work is done.
2. Resolve remaining Phase 0 decisions: runtime versions and configuration.
   Access,
   storage/retention, manual backup, run conflict, worker/restart, and
   no-auto-retry decisions are recorded.
3. Normalize metric definitions and assessment enums between specification,
   plan, API, and database model.
4. Treat the published OpenAPI and logical data model as the contract for
   backend and frontend implementation; add migrations and runtime tests.
5. Re-baseline the dependency graph so independent source clients can proceed
   in parallel, with live integration explicitly gated on Atlassian access.
6. Add CI and cutover/rollback deliverables before declaring integration
   complete.
