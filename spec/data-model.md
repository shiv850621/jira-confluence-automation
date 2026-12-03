# Logical Data Model and Migration Acceptance

- **Status:** Logical design for implementation; not an executable migration
- **Aligned contracts:** `specification.md` section 12 and `openapi.yaml`
- **Database target:** PostgreSQL 15
- **Out of scope here:** SQL migration files, retention policy approval,
  artifact source-of-truth decision, and retry policy

## Design principles

- Persist only report/run data required to render, review, and reproduce saved
  report artifacts. Do not persist raw Jira payloads, complete issue histories,
  credentials, authorization headers, or unrelated personal data.
- Use the lifecycle values and response shapes in `openapi.yaml`. Persist
  assessment completeness separately from metric availability and source
  outcomes; v1 has no overall RAG field.
- Store timestamps as `TIMESTAMPTZ`. Reporting period boundaries are instants
  representing Monday 00:00 through the following Monday 00:00 in
  `Asia/Kolkata`, start-inclusive and end-exclusive. Retain the IANA timezone
  identifier as period metadata.
- A report must not become visible as successful until all required sources
  have succeeded and report persistence completes. Failed runs may persist
  sanitized run/source diagnostics but never a report.
- Keep unresolved operational decisions as gates. This design does not select
  artifact authority/deletion behavior (T-005), retry or attempt-history
  semantics (T-007), or deployment/security behavior (T-004).

## Entity relationships

```mermaid
erDiagram
    REPORT_RUNS ||--o| REPORTS : "produces on success"
    REPORT_RUNS ||--o{ REPORT_SOURCES : records
    REPORTS ||--o{ REPORT_METRICS : contains
    REPORTS ||--o{ REPORT_HIGHLIGHTS : contains
    REPORTS ||--o{ REPORT_CONTEXT_PAGES : contains
```

`REPORT_RUNS` and `REPORTS` have a one-to-zero-or-one relationship during
generation: only a successful run has a report, and `reports.run_id` is
unique. Later deletion/retention may change what remains available; the policy
is unresolved and must be approved in T-005.

## Tables and field lifecycle

### `report_runs`

One record per accepted manual or scheduled run.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | API `runId`; stable identifier for status polling. |
| `status` | Text; `queued`, `running`, `succeeded`, `failed` | Canonical run lifecycle. Terminal state is set only after its transaction outcome is known. |
| `period_start` | `TIMESTAMPTZ NOT NULL` | Inclusive start instant. |
| `period_end` | `TIMESTAMPTZ NOT NULL` | Exclusive end instant; must be later than `period_start`. |
| `timezone` | Text, required; currently `Asia/Kolkata` | IANA zone used to derive and display the period. |
| `trigger` | Text; `manual` or `scheduled` | Run origin, not user identity. |
| `created_at` | `TIMESTAMPTZ NOT NULL` | Acceptance time. |
| `started_at` | Nullable `TIMESTAMPTZ` | Worker start time; null before processing begins. |
| `completed_at` | Nullable `TIMESTAMPTZ` | Terminal completion time; null until terminal state. |
| `error_code` | Nullable text | Sanitized machine-readable terminal failure code. |
| `error_message` | Nullable text | Sanitized user-safe message; never raw upstream body or credentials. |
| `request_id` | Nullable text | Correlation identifier; not an authorization credential. |

Rules:

- Require `period_end > period_start`.
- `queued` has no `started_at` or `completed_at`; `running` has
  `started_at` and no `completed_at`; terminal states have `completed_at`.
- A succeeded run has no error fields. A failed run has sanitized failure
  diagnostics and no report at transaction commit.
- Treat the state/time/error rules as both input validation and migration
  invariants. Use a database constraint where expressible; use a transaction
  or trigger plus integration test where cross-table state must be enforced.

### `reports`

One rendered report per successful run.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | API `reportId`. |
| `run_id` | Required unique FK to `report_runs.id` | Enforces at most one report per run. Do not cascade-delete runs/reports until T-005 retention and recovery behavior is approved. |
| `project_key` | Required text | Jira project key used for the report. |
| `space_key` | Required text | Confluence space key used for the report. |
| `generated_at` | Required `TIMESTAMPTZ` | Report generation instant. |
| `assessment_status` | Required text; `assessed`, `partially_assessed`, `not_assessed` | API `assessmentStatus`; describes completeness, not a RAG score. |
| `executive_summary` | Required text | Summary returned in report list/detail. |
| `markdown_content` | Required text | Persisted report body used for review and artifact reconstruction. |
| `email_content` | Required text | Email body only; no send state or SMTP credentials. |
| `recipients` | Required JSONB array of email strings | Recipient metadata for the reviewable draft; validate array shape and email values at the application boundary. |
| `limitations` | Required JSONB array of strings, default empty | Visible limitations; validate array shape. |

### `report_metrics`

One record per report metric; unavailable is never represented as numeric zero.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | Stable metric row identifier. |
| `report_id` | Required FK to `reports.id` | Owning report. Child deletion behavior is subject to T-005 retention policy. |
| `metric_key` | Required text | Stable metric identifier used by report/API consumers. |
| `value` | Nullable JSONB | Aggregate number or non-negative bucket-count object only; null when unavailable or not applicable. Never store individual issue payloads here. |
| `unit` | Nullable text | Display/calculation unit. |
| `as_of_at` | Nullable `TIMESTAMPTZ` | Required for an available point-in-time value; null for interval aggregates or unavailable values. |
| `availability` | Required text; `available`, `unavailable`, `not_applicable` | Explicitly separates a measured zero from unavailable data. |
| `definition` | Required text | Human-readable calculation definition. |
| `limitation` | Nullable text | Why the value is unavailable or qualified. |

Enforce uniqueness on (`report_id`, `metric_key`). Validate JSON value shape
and availability/value consistency at the application boundary; use database
checks where the chosen PostgreSQL JSON constraints can express them clearly.

### `report_highlights`

Only selected risk/blocker records, not a mirror of Jira.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | Stable highlight identifier. |
| `report_id` | Required FK to `reports.id` | Owning report. |
| `issue_key` | Required text | Jira issue key for a selected highlight. |
| `summary` | Required text | Minimum text needed to explain the signal. |
| `owner_display_name` | Nullable text | Include only when needed to explain a selected risk/blocker; retention remains a T-005 decision. |
| `issue_url` | Required text/URI | Link to the source issue. |
| `category` | Required text; `risk` or `blocker` | Highlight type. |
| `trigger_rule` | Required text | Deterministic evidence/signal that selected the item. |
| `priority` | Nullable text | Source priority when needed; never infer missing priority. |

### `report_context_pages`

The bounded Confluence context included in a successful report.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | Stable context record identifier. |
| `report_id` | Required FK to `reports.id` | Owning report. |
| `page_id` | Nullable text | Source page identifier when provided. |
| `title` | Required text | Page title. |
| `page_url` | Required text/URI | Source link. |
| `last_updated_at` | Nullable `TIMESTAMPTZ` | Source update time when available. |
| `excerpt` | Required text, max 300 characters | Plain-text, normalized excerpt; do not store full page contents. |
| `position` | Required non-negative integer | Stable order in the report; unique within a report. |

### `report_sources`

Final sanitized source outcome for each required source in a run.

| Field | Type / constraint | Purpose and lifecycle |
|---|---|---|
| `id` | UUID primary key | Stable source outcome identifier. |
| `run_id` | Required FK to `report_runs.id` | Owning run. |
| `source` | Required text; `jira` or `confluence` | Source identity. |
| `status` | Required text; `succeeded`, `failed`, `unavailable` | Final source outcome for the run. |
| `fetched_at` | Nullable `TIMESTAMPTZ` | Retrieval time where applicable. |
| `error_code` | Nullable text | Sanitized source error code. |
| `error_message` | Nullable text | Sanitized source error; never credentials or raw response body. |

Enforce uniqueness on (`run_id`, `source`) for one final outcome per source.
Whether retries are stored separately as attempt history is unresolved in T-007;
do not overload this table with undocumented attempt semantics.

## Constraints and indexes

Required integrity rules:

- Primary keys on all entities.
- Foreign keys from reports to runs, source outcomes to runs, and report child
  records to reports.
- Unique `reports.run_id`, unique (`report_id`, `metric_key`), unique
  (`run_id`, `source`), and unique (`report_id`, `position`).
- Check constraints for enumerated status/category values and period ordering.
- JSON array/object shape and non-negative bucket counts validated before
  persistence; add database checks only where they are robust and readable.
- A failed run must not have a report at the generation transaction commit.
  Enforce this with a transaction/state-transition design and integration
  tests; use a database trigger only if the implementation demonstrates that
  ordinary constraints are insufficient.
- For a successful run, all required sources must have succeeded before report
  and child records become visible with the succeeded state. A failed run may
  retain sanitized source/run diagnostics, but cannot yield a report.
- Never store secrets, full upstream payloads, raw Jira histories, or issue
  mirrors.

Index candidates are based on the current API access patterns and must be
confirmed against actual queries during T-008:

- `report_runs(created_at DESC)` for newest-run listing.
- `reports(generated_at DESC)` for newest-report listing.
- Foreign-key columns used for joins/deletes: report child `report_id`,
  source `run_id`, and report `run_id` (the unique index also supports the
  latter lookup).
- Avoid adding indexes to low-cardinality status fields without measured
  query evidence.

## Deletion, retention, and artifact decisions

- T-005 must approve retention, deletion, backup, and recovery before
  production use. This design does not select cascade vs. restrict for parent
  deletion.
- The specification currently persists Markdown/email bodies in PostgreSQL
  and also writes local artifacts. T-005 must determine which representation
  is authoritative, how the other is regenerated/reconciled, and how partial
  filesystem/database failures are recovered.
- Apply retention consistently to report bodies, email drafts, owner names,
  highlights, context excerpts, and source outcomes. Do not infer a retention
  period from local-file behavior.

## Migration and verification acceptance criteria

T-008 migration implementation must verify:

1. A clean PostgreSQL 15 database initializes the schema deterministically.
2. Every enum/check/unique/FK/period invariant is tested for both accepted and
   rejected values.
3. A zero metric is distinct from an unavailable metric (`value = null` and
   explicit availability/limitation).
4. A succeeded run and its report/source/child records commit consistently;
   failed required-source processing cannot expose a report.
5. Foreign-key and deletion behavior matches the approved T-005 policy.
6. Retry/source-attempt representation matches the approved T-007 policy.
7. Rollback or clean reinitialization is deterministic and leaves no
   application test data behind.
8. No credentials or raw source payloads are present in schema fixtures or
   persisted test records.

This logical design is not executable SQL and does not authorize running or
changing a database. Convert it into versioned migrations only in T-008.
