# Weekly Jira Status Report — Implementation Backlog

Backlog is ordered by dependency within the requested phases: **Setup → Core
Features → Integration → Testing → Documentation**. Completed checkboxes reflect
work already present in the repository; unchecked items remain to be done.

Batch approach key (from the comparison table): **Approach 1** = single request
for a small batch (about 3–5 files/items); **Approach 2** = iterative reread for
a medium batch (about 10–15 files/items); **Approach 3** = script automation for
large or unbounded batches.

## Setup

- [x] Record the Jira project key (`MCDIFMS`), Confluence space (`MCDIFMSKB`),
  reporting audience, weekly reporting purpose, and no-auto-send constraint in
  `project_spec.md`. (GitHub issue #1)
- [x] Provide a local `.env` loading path, an `.env.example`, and Git ignore
  rules for real environment files and generated reports.
- [ ] Confirm the canonical HTTPS Jira base URL and configure it in the local
  environment without committing credentials. (GitHub issue #2)
- [ ] Restore valid least-privilege Jira API authentication; verify the
  configured account can read project `MCDIFMS`, its issues, and issue history.
- [ ] Verify the configured Confluence API host, version, authentication flow,
  and read access to `MCDIFMSKB`. (GitHub issue #3)
- [ ] Discover and record the exact Jira issue type names/IDs for incidents and
  service requests; confirm the mappings with the project owner.
- [ ] Inventory Jira fields and endpoints available for creation, resolution,
  status history, due dates, milestones, priorities, blockers, and JSM SLAs.
  (Approach 2)
- [ ] Agree with stakeholders on operational aging buckets, SLA targets and
  measurement rules, priority mappings, blocker signals, and provisional or
  approved RAG thresholds.
- [ ] Confirm the intended local email-draft workflow and recipients; document
  that generation must never send email or publish content.
- [ ] Decide how a Mac schedule should behave when the computer is asleep,
  offline, changes timezone, or misses a run; choose a strategy that maintains
  Monday 09:00 IST rather than assuming the machine's local timezone.

### Setup blockers to resolve

- Jira API authentication previously returned HTTP 401; the project lookup
  returned HTTP 404. Project visibility and issue type mappings are unverified.
- Confluence API access previously returned HTTP 401, and the space URL
  redirected to sign-in. API access and permissions are unverified.
- Do not infer incident/request types, SLA rules, or project health policy until
  the relevant source data and stakeholder decisions are available.

## Core Features

### Configuration and source retrieval

- [x] Implement the initial Python report-generator entry point, environment
  loading, Jira/Confluence request helpers, and local report/email-draft output.
- [ ] Validate required settings at startup: HTTPS Jira and Confluence URLs,
  account email, token, project/space identifiers, and valid recipient list.
- [ ] Keep the project key, issue-type mappings, Jira field IDs, SLA mappings,
  age buckets, risk policy, Confluence limits, recipients, and schedule settings
  configurable rather than embedded in report logic.
- [ ] Retrieve all required Jira issues with supported API versioning and
  pagination; request only fields needed for the report. (Approach 3)
- [ ] Retrieve changelog/history needed to establish status changes and
  completion within the reporting window, handling pagination where required.
  (Approach 3)
- [ ] Retrieve Confluence pages in `MCDIFMSKB` ordered by modification time,
  following pagination and using the verified API/version/authentication flow.
  (Approach 3)

### Reporting calculations

- [ ] Compute the previous complete Monday 00:00 IST inclusive to current Monday
  00:00 IST exclusive window; use explicit timezone-aware boundaries throughout.
- [ ] Calculate created and completed counts using creation and
  resolution/completion timestamps inside the reporting window, not current
  status alone. (Approach 3)
- [ ] Summarize material status changes to open delivery work during the
  reporting window from issue history when that data is available. (Approach 3)
- [ ] Calculate open delivery backlog and status breakdown at the reporting
  cutoff, ensuring the data query can support a cutoff snapshot. (Approach 3)
- [ ] List supported upcoming open issues and milestones in the seven days after
  the cutoff, with dates interpreted consistently in IST. (Approach 3)
- [ ] Filter operational ticket counts and backlog to the confirmed incident
  and service-request issue types only, across the full `MCDIFMS` project.
  (Approach 3)
- [ ] Calculate open-ticket age at the reporting cutoff using stakeholder-approved
  age buckets; label buckets provisional until approved. (Approach 3)
- [ ] Read SLA data from a validated Jira/JSM source and report target,
  measurement window, and met/breached counts or attainment as supported.
  (Approach 3)
- [ ] Report SLA as **Unavailable** with the missing source/field explained when
  reliable SLA data cannot be read; never infer attainment from issue status.
  (Approach 3)
- [ ] Detect candidate risks using configurable evidence (blocker field/status/
  label, critical priority, overdue work, near-term threatened milestone, and
  validated SLA breach); state the triggering signal for each highlight.
  (Approach 3)
- [ ] Assign provisional Red/Amber/Green or **Not fully assessed** using only
  verified inputs; include a concise evidence-based explanation and do not claim
  Green when required sources or fields are missing. (Approach 3)
- [ ] Keep summaries aggregate; include Jira key, summary, owner, and link only
  for significant highlighted risks/blockers, with impact, mitigation, and
  target date where available. (Approach 3)

### Report and draft content

- [x] Add a stakeholder report template, report-filling instructions, and a
  clearly fictional example.
- [ ] Produce every required stakeholder section: reporting period, generation
  and retrieval times, source status, overall status, executive summary,
  progress, upcoming work, risks/blockers, operational metrics, decisions/asks,
  Confluence context, and data limitations. (Approach 2)
- [ ] Use only significant risks and asks; make each ask a specific action with
  a responsible role/person, requested-by date, and impact if delayed.
- [ ] Include up to five relevant recent Confluence pages by default, with title,
  working link, last-updated date, and a plain-text excerpt no longer than
  300 characters; make both limits configurable. (Approach 1)
- [ ] Ensure the `.eml` draft is addressed to the configured recipients, includes
  the report body and reporting-period subject, and is never sent automatically.
  (Approach 1)
- [ ] Ensure the Markdown report and `.eml` contain no token, password,
  authorization header, unnecessary personal data, or unescaped page content.
  (Approach 1)

## Integration

- [ ] Wire validated configuration, Jira retrieval, Confluence retrieval,
  calculations, report rendering, and draft creation into one CLI workflow.
  (Approach 3)
- [ ] Use the exact Jira project key `MCDIFMS` consistently across queries,
  report titles, links, tests, and documentation. (Approach 1)
- [ ] Confirm Jira and Confluence may require distinct authentication/API
  configurations; support each verified flow without forwarding credentials
  across hosts. (Approach 1)
- [ ] Treat Jira and Confluence as required sources: on either source failure,
  return non-zero with a safe, source-specific error and create no misleading
  report or draft. (Approach 1)
- [ ] Write report and draft safely so a failed or interrupted run cannot leave
  partially written files or overwrite a valid report with incomplete content.
  (Approach 1)
- [ ] Confirm the output directory is ignored by Git while the template,
  instructions, and fictional example remain tracked. (Approach 1)
- [ ] Implement the macOS LaunchAgent only after a successful manual end-to-end
  run and valid configuration; schedule for Monday 09:00 IST with documented,
  verified timezone behavior.
- [ ] Make schedule installation safe to repeat; detect conflicting existing
  LaunchAgents and report load/unload failures explicitly. (Approach 3)
- [ ] Keep Jira and Confluence integration strictly read-only and never invoke
  email sending or open a mail client.

## Testing

- [x] Add baseline offline unit tests for issue summaries, report context, and
  creation/parsing of the local email draft.
- [ ] Add deterministic tests for Monday/Sunday boundaries, exclusive cutoff,
  previous-week completion/creation, and IST timezone handling. (Approach 3)
- [ ] Test Jira pagination, supported response shapes, field omissions, empty
  projects, and changelog-based completion/status changes with mocked responses.
  (Approach 3)
- [ ] Test incident/request filtering so unrelated issue types do not affect
  ticket volume, backlog, aging, or SLA measures. (Approach 3)
- [ ] Test each approved aging bucket at its lower/upper boundary and verify
  age uses the reporting cutoff rather than runtime time. (Approach 3)
- [ ] Test valid SLA metrics, absent SLA data, missing targets, and partial SLA
  data; assert no fabricated percentages or counts appear. (Approach 3)
- [ ] Test each blocker/risk trigger and every RAG branch, including missing
  critical inputs producing **Not fully assessed**. (Approach 3)
- [ ] Test Confluence pagination, links, updated dates, HTML-to-text extraction,
  empty page bodies, and configurable page/excerpt limits. (Approach 3)
- [ ] Test required report sections, recipient configuration, email subject/body,
  and that ticket-level owner details appear only for highlighted items.
  (Approach 3)
- [ ] Test Jira and Confluence authentication, permission, timeout, malformed
  response, and network failures; assert clear non-zero failure and no output
  file creation/overwrite. (Approach 3)
- [ ] Test that errors, logs, and generated artifacts do not expose secrets or
  authorization headers, and that no source write/send operation is performed.
  (Approach 3)
- [ ] Test schedule generation for Monday 09:00 IST, timezone/DST behavior,
  missed-run assumptions, repeat installation, and `launchctl` failure paths.
  (Approach 3)
- [ ] Run the complete offline test suite and a safe live read-only smoke test
  after access, mappings, and thresholds have been validated. (Approach 1)

## Documentation

- [x] Document initial configuration, local execution, offline tests, schedule
  installation, draft review, and the no-auto-send behavior in `README.md`.
- [x] Document report interpretation, data limitations, privacy expectations,
  and the fictional nature of the example in `reports/instructions.md`.
- [ ] Update `README.md` with the verified Jira base URL setup, corrected
  configuration step numbering, exact project key, required mappings, and
  source-access troubleshooting.
- [ ] Document confirmed Jira issue types, field IDs/endpoints, age buckets,
  SLA definitions, and whether each RAG/risk rule is approved or provisional.
- [ ] Document the IST reporting-window and snapshot definitions, including
  source retrieval time and treatment of unavailable fields.
- [ ] Document LaunchAgent timezone semantics, missed-run behavior, Mac
  availability requirements, safe installation/reinstallation, and removal.
- [ ] Document operational recovery steps for expired tokens, revoked
  permissions, API changes, and failed report generation without including
  secret values.
- [ ] Reconcile `README.md`, `project_spec.md`, `reports/instructions.md`,
  `reports/template.md`, and `.env.example` so they describe the same verified
  configuration and behavior. (Approach 1)
- [ ] Review the final docs and fictional example for fabricated live claims,
  accidental secrets, unintended per-person reporting, or implied automatic
  email delivery. (Approach 1)
