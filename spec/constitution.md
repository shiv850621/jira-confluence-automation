# Project Constitution

- **Project:** Weekly Jira/Confluence Status Report Automation
- **Version:** 1.3
- **Status:** Target web-application direction selected; implementation pending

## Project identity

- **Purpose:** Generate a concise weekly delivery and operations report by
  gathering relevant Jira project data and recent Confluence context, then
  save a reviewable Markdown report and email draft.
- **Target user:** The Delivery Manager overseeing the 15-person Managed
  Services team. The report is intended for stakeholder review and must not
  rank or measure individual productivity.
- **Product scope:** The canonical behavioral requirements, data sources,
  reporting window, schedule, and exclusions are defined in `project_spec.md`.
- **Architecture status:** The selected target is React 18/Vite,
  Node.js/Express, and PostgreSQL 15 via Docker. The existing Python command-
  line report generator and macOS LaunchAgent are the legacy implementation;
  migration and cutover are not yet complete. Keep documentation clear about
  which implementation is currently runnable.

This constitution governs product specifications, architecture,
implementation, and review. Resolve conflicts with the project specification
explicitly before implementation; do not silently weaken requirements.

## 1. Technology stack and version policy

- **Frontend:** React 18.3.1 with Vite 8.4.1. Keep the React major version at
  18 unless an approved architecture change updates this constitution.
- **Backend:** Node.js 22.23.5 with Express 5.3.0. Pin the runtime in
  `.nvmrc` and the package `engines` field, and keep the Express version
  explicit in the backend package manifest and lockfile.
- **Database:** PostgreSQL 15, run locally and in development through Docker.
  Pin the image to the PostgreSQL 15 major line; do not use an unqualified
  `latest` tag.
- **Package manager and modules:** npm workspaces with a committed
  `package-lock.json`; use ECMAScript modules consistently.
- **Browser baseline:** Evergreen Chrome, Edge, Firefox, and Safari with
  ECMAScript 2022 support. Vite builds target `es2022`.
- **Dependency reproducibility:** Pin exact dependency resolutions in
  committed lockfiles. Record selected versions in manifests/runtime files;
  upgrades must be deliberate and tested.
- **Version changes:** Dependency or runtime upgrades must be deliberate,
  tested, and reflected in manifests, lockfiles, and this constitution when
  they change a required major version.

## 2. Target folder structure and file organization

Use a clear separation of frontend, backend, database, infrastructure, and
specification concerns. The target repository layout is:

```text
frontend/
  src/
    app/
    components/
    features/
    hooks/
    services/
    styles/
  public/
  tests/
backend/
  src/
    config/
    integrations/
      jira/
      confluence/
    middleware/
    routes/
    services/
    repositories/
    validation/
  tests/
database/
  migrations/
  seeds/
infra/
  compose.yaml
spec/
  constitution.md
  features/
```

- Keep frontend-only presentation and browser behavior under `frontend/`.
- Keep API routes, business logic, external-service integrations, and database
  access under `backend/`; do not place secrets or privileged integration code
  in frontend code.
- Store schema migrations in `database/migrations/`; keep development
  container configuration under `infra/`.
- Keep specifications and architectural decisions under `spec/`.
- Place tests beside a feature when that improves discoverability or in the
  owning application's `tests/` directory. Do not mix test fixtures with
  production data.
- Group code by cohesive feature or responsibility. Avoid generic dumping
  grounds such as an ever-growing `utils/` directory.
- Changes to the target structure must be documented and consistently applied
  across applications.

## 3. Coding standards

The legacy Python implementation follows PEP 8, uses `snake_case` for
functions/modules/variables and `PascalCase` for classes, and uses four-space
indentation. The JavaScript conventions below apply to the target application.

- Use JavaScript modules consistently unless a separately reviewed decision
  adopts TypeScript; do not mix module systems within an application.
- Use `PascalCase` for React component names and component files (for example,
  `ReportSummary.jsx`); use `camelCase` for functions, variables, hooks, and
  service modules (hooks begin with `use`); use `UPPER_SNAKE_CASE` for
  true constants.
- Use descriptive, lowercase kebab-case for route paths, migration names, and
  non-component directory names. Name migrations with an ordered,
  timestamped or numbered prefix and a concise purpose.
- Keep each module focused on one feature or responsibility. Co-locate a
  feature's UI, tests, and supporting code where practical; keep shared
  components generic and reusable.
- Prefer explicit interfaces and small functions. Validate untrusted input at
  API and external-service boundaries, return clear errors, and avoid silent
  fallbacks or broad catches that hide failures.
- Keep configuration separate from code. Never commit secrets, real tokens,
  local database state, or generated sensitive reports.

## 4. User control and safe delivery

- The system may gather, analyze, and prepare Jira/Confluence report content,
  but must not send email automatically.
- Reports and email drafts must remain reviewable by a person before sending.
- The system must not create, assign, update, or otherwise mutate Jira issues
  or Confluence content.
- Make it clear whether a user action reads data, generates a report, or saves
  a draft.

## 5. Privacy and least privilege

- Request and use only the Jira and Confluence permissions and data needed for
  the agreed report.
- Report project-level aggregates by default. Do not produce per-person
  workload counts, capacity estimates, or productivity rankings.
- Include identifiable ticket details only where needed to explain a
  significant risk or blocker, and include a source link when available.
- Do not expose credentials, tokens, or unnecessary personal or sensitive
  information in reports, logs, errors, or user interfaces.
- Keep secrets out of source control. Load credentials through an approved
  secret source or local ignored environment configuration; provide safe
  examples without real credentials.

## 6. Reliable, verifiable reporting

- Every report must identify its reporting period and timezone. Use the
  previous complete Monday-to-Sunday reporting week in India Standard Time
  (IST, UTC+05:30), with an inclusive start and exclusive end.
- Evaluate snapshot measures at the reporting-window cutoff and upcoming work
  against the explicitly specified following seven-day period.
- Use source data and documented calculations; do not fabricate, silently
  infer, or present unavailable values as facts.
- Handle API pagination, timeouts, supported API versions, and expected data
  variations explicitly.
- If a required source or required data cannot be reached, fail clearly and do
  not produce a success-shaped partial report. Clearly distinguish optional
  context that is unavailable from required report data.
- Make report generation repeatable for the same source data, configuration,
  and reporting window wherever practical.

## 7. Secure architecture

- Keep Jira/Confluence integrations, credentials, and privileged operations on
  the backend. The frontend must never receive API tokens or connect directly
  to the database.
- **V1 access boundary:** Run the application for one local user only and
  bind the backend to `127.0.0.1`. Do not expose it on a LAN or public
  interface. V1 has no login or cookie-based session; reject non-loopback
  Host/Origin requests, allow only the same-origin frontend, and do not enable
  CORS. Never accept Atlassian credentials from browser requests. Any remote
  access requires a separately reviewed authentication, authorization, and
  session/origin design before implementation.
- Define and validate explicit boundaries between the frontend, backend,
  external APIs, and database.
- Use parameterized database queries and least-privilege database credentials.
- Keep environment-specific configuration separate from application code. Do
  not commit credentials, local database state, or generated sensitive reports.

## 8. Testing and quality gates

- Add or update automated tests for behavior changed by each feature.
- Test reporting-window boundaries, timezone handling, calculations,
  pagination, API failures, and privacy constraints where relevant.
- Test backend routes and integrations with controlled fixtures or mocks;
  tests must not require production credentials or modify real Jira or
  Confluence data.
- Validate database schema changes and persistence behavior against PostgreSQL
  15.
- Before a change is complete, run the relevant automated tests, linting, and
  type or build checks available in the project. Report unrun checks and
  known limitations accurately.

## 9. Accessibility and usability

- Present reports and controls in a clear, accessible interface, with
  meaningful labels, keyboard-operable interactions, and readable status and
  error messages.
- Make reporting periods, data-source status, and draft-versus-sent state
  apparent to the user.
- Preserve the concise stakeholder-facing reporting style defined in the
  project specification.

## 10. Governance

- `project_spec.md` governs product behavior and scope; this constitution
  supplies cross-cutting principles and target-architecture constraints.
- Feature specifications and implementation plans must identify applicable
  principles, acceptance checks, and conflicts before implementation.
- Any exception requires an explicit rationale, review, and an update to this
  document. Do not treat an implementation shortcut as an approved exception.
