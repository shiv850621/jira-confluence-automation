# Weekly Jira Status Report Generator

## 1. Purpose

Build a weekly report generator for a Delivery Manager overseeing a 15-person Managed Services team. It will collect Jira project data, add relevant context from Confluence, and format a concise, stakeholder-facing email draft.

This specification records interview decisions and identifies items that must be verified during implementation. It does not authorize automatic email delivery.

## 2. Goals and success criteria

- Generate a stakeholder-ready update for Jira project `MCDIFMS`.
- Cover the previous complete Monday-to-Sunday reporting week in India Standard Time (IST, UTC+05:30).
- Run on the manager's Mac each Monday at 09:00 IST.
- Summarize project progress, upcoming work, risks/blockers, decisions or asks, and Managed Services operational metrics.
- Add links and short excerpts from recently updated pages in Confluence space `MCDIFMSKB`.
- Save the report as an email-body-only draft addressed to `shivendra_sisodia@epam.com`; a person reviews and sends it.
- Avoid individual workload reporting or productivity rankings.
- Fail clearly if a required source cannot be reached; do not create a success-shaped partial report.

## 3. Users and audience

- **Primary user:** Delivery Manager for a 15-person Managed Services team.
- **Stakeholder recipient:** `shivendra_sisodia@epam.com`.
- **Report style:** Concise executive summary, quantified highlights, and clear decisions/asks.
- **Ticket-level detail:** Aggregate summaries by default. Include Jira key, summary, owner, and link only for highlighted risks or blockers.
- **Team reporting:** No team workload section, per-person counts, or individual productivity ranking.

## 4. Scope

### Included

- Jira project `MCDIFMS` as the source for project-wide delivery status and progress.
- Incidents and service requests in `MCDIFMS` for operational volume, backlog, aging, and SLA reporting.
- Confluence space `MCDIFMSKB` for recently updated project context.
- Weekly report generation and local email-draft creation.
- A local macOS schedule, subject to successful configuration and installation.

### Excluded

- Sending email automatically.
- Publishing or changing Jira or Confluence content.
- Creating, assigning, or updating Jira issues.
- Per-person capacity, workload, or performance reporting.
- Filtering the whole report to IAM-access issues. IAM access is context only; operational metrics cover all incidents and service requests in `MCDIFMS`.

## 5. Schedule and reporting window

- **Schedule:** Every Monday at 09:00 IST.
- **Reporting window:** The previous Monday at 00:00 IST, inclusive, through the current Monday at 00:00 IST, exclusive (the full prior Monday-to-Sunday week).
- **Snapshot metrics:** Open backlog, overdue work, and issue state are evaluated at the reporting-window cutoff.
- **Upcoming work:** Open issues due in the seven days following the reporting-window cutoff, plus Jira milestones scheduled in that period when such data is available.
- **Local execution constraint:** A Mac-based scheduler requires the Mac to be powered on and able to run the job. Schedule behavior must be validated across sleep, network availability, timezone changes, and daylight-saving changes where applicable.

## 6. Data sources and access

### Jira

- **Project key:** `MCDIFMS`.
- **Base URL:** Not yet known. It must be supplied as an HTTPS configuration value for the Jira site hosting this project; the Confluence URL is not a substitute.
- **Authentication:** Atlassian account email plus the existing API token, read from a local ignored `.env` file or an approved secret source. The token must never be logged, printed, or committed.
- **Account email:** `shivendra_sisodia@epam.com`.
- **Required access:** Read permission for project issues, issue history needed to determine weekly progress, and service-metric fields or endpoints if available.
- **Issue types:** Project progress covers all relevant Jira issues. Operational metrics cover issue types representing incidents and service requests. Exact Jira issue type names must be discovered and confirmed during implementation.

### Confluence

- **Space key:** `MCDIFMSKB`.
- **Space URL supplied:** `https://kb.epam.com/spaces/viewspace.action?key=MCDIFMSKB`.
- **Usage:** List recently updated pages, include page links, and provide short text excerpts as context.
- **Access/API validation:** Confirm the Confluence deployment/API version, API endpoint, and that the configured Atlassian identity can read the space. Do not assume the Jira and Confluence hosts accept the same API authentication flow.

### Configuration

All environment-specific settings must be configurable outside source control:

- `JIRA_BASE_URL` (required; currently unknown)
- `ATLASSIAN_EMAIL`
- `JIRA_API_TOKEN` (secret)
- `CONFLUENCE_BASE_URL`
- `CONFLUENCE_SPACE_KEY`
- `REPORT_RECIPIENTS`
- Jira issue type names and any agreed JQL or field mappings
- SLA field/endpoint mapping and thresholds, once verified

The checked-in example configuration must contain placeholders only. A real `.env` file must be ignored by Git and restricted to the local user.

## 7. Functional requirements

### FR-1: Retrieve Jira project data

Fetch the issues required to calculate project progress and operational measures, handling pagination and the Jira instance's supported API version. Retrieve status, issue type, summary, assignee, priority, created/updated/resolved timestamps, due date, labels/components, and other fields only where necessary for the report.

Use Jira issue history/changelog or an equivalent reliable source to identify status changes during the reporting window. Do not treat an issue's current status alone as proof that it completed during the week.

### FR-2: Calculate delivery progress

Report:

- Issues completed during the reporting window, based on resolution/completion timestamps.
- Material status changes to open work during the reporting window, if available.
- Current open backlog and status breakdown at the reporting cutoff.
- Upcoming work due in the following seven days and scheduled milestones, when supported by Jira data.

Summarize counts and notable trends. Avoid listing every issue.

### FR-3: Calculate Managed Services operational metrics

For incidents and service requests in `MCDIFMS`, report:

- Ticket volume created during the reporting window.
- Open backlog at the reporting cutoff.
- Age of open tickets at the cutoff, using validated age buckets.
- SLA met/breached measures when the Jira instance exposes reliable SLA data.

Determine the exact issue type names, age buckets, SLA endpoints/fields, and SLA calculation rules during implementation. If SLA data is unavailable, state that it could not be measured; never infer attainment from issue status or omit the limitation silently.

### FR-4: Identify risks and blockers

Risk and blocker tracking is not currently standardized. Propose configurable detection rules using available Jira signals, such as:

- Explicit blocked/blocker status or label.
- Highest/critical priority.
- An open issue past its due date.
- An upcoming due date or milestone with an unresolved blocker.
- SLA breaches, once the SLA source and target are validated.

The report must identify which rule triggered each highlighted item. Do not imply that these rules represent approved business policy until confirmed.

### FR-5: Assign an overall status

Include a proposed Red/Amber/Green status with a short explanation and the underlying signals. Suggested initial policy:

- **Red:** A critical/highest-priority blocker threatens a commitment, or measured SLA attainment is below an agreed target.
- **Amber:** There is overdue open work, an unresolved blocker, a near-term milestone at risk, or one or more SLA breaches that do not meet the Red condition.
- **Green:** No Red or Amber condition is detected.

The SLA target, what constitutes a threatened commitment, and priority mappings must be confirmed before this status is treated as authoritative. If required input fields are unavailable, mark the status as not fully assessed and name the missing data.

### FR-6: Add Confluence context

Retrieve recently modified pages from `MCDIFMSKB`, then include each page's title, URL, last-updated date, and a short plain-text excerpt. Limit the number and excerpt length to keep the email concise; use configurable limits, with five pages and 300 characters per excerpt as proposed initial defaults.

The generator is read-only. It must not update page content.

### FR-7: Format and save the email draft

- Create a concise email body with subject, reporting period, overall status, executive summary, progress, upcoming work, risks/blockers, service metrics, decisions/asks, and Confluence context.
- Include key, summary, owner, and link for highlighted risks/blockers only.
- Address the draft to `shivendra_sisodia@epam.com` by default; allow recipients to be configured.
- Save a reviewable local draft (for example, an `.eml` file) and a plain-text/Markdown report copy under an ignored output directory.
- Do not send the email, open an email client, or publish the report without an explicit later request.

### FR-8: Handle failures transparently

- If Jira or Confluence cannot be fetched, stop the run, return a non-zero status, and explain which source failed.
- Do not write or overwrite a report that appears complete after a required source failure.
- If an optional metric or field is unavailable, identify it as unavailable in the report rather than fabricating a value.
- Do not expose credentials, full authorization headers, or sensitive response bodies in logs or error messages.

## 8. Non-functional requirements

- **Security:** HTTPS only; local token storage excluded from source control; least-privilege read access; no secrets in logs, reports, or command-line arguments.
- **Privacy:** Avoid unnecessary issue descriptions, comments, and personal information. Owner names may appear only on highlighted risks/blockers.
- **Reliability:** Use explicit timeouts, pagination, API-version-aware requests, clear errors, and safe output writes.
- **Maintainability:** Keep project, filters, field mappings, thresholds, recipients, schedule, and formatting limits configurable.
- **Dependencies:** Prefer the Python standard library unless Jira/Confluence API requirements justify a maintained dependency.
- **Auditability:** Include generation time, reporting period, data-source status, and definitions/limitations for key metrics.
- **Read-only behavior:** No write operations to Jira or Confluence.

## 9. Proposed email outline

1. Subject and reporting period.
2. Overall RAG status and one-paragraph executive summary.
3. Delivery progress and key changes.
4. Upcoming work/milestones.
5. Highlighted risks and blockers with owner and Jira link.
6. Managed Services ticket volume, backlog, aging, and SLA result/availability.
7. Decisions or stakeholder asks.
8. Recently updated Confluence context with links and short excerpts.
9. Data limitations, if any.

## 10. Acceptance criteria

1. With valid read access, the generator retrieves paginated issues for `MCDIFMS` and pages from `MCDIFMSKB`.
2. All weekly calculations use the defined IST reporting window, including boundary dates.
3. Completion counts use a completion/resolution timestamp within the window.
4. Operational metrics include incidents and service requests only, using confirmed issue type mappings.
5. Missing SLA data is explicitly reported as unavailable and is not represented as zero breaches or 100% attainment.
6. The report includes the selected stakeholder sections, concise aggregate summaries, and only limited ticket-level details for risks/blockers.
7. It creates a correctly addressed local email draft and report copy without sending either.
8. If either required source fails, the run fails clearly and does not create a misleading partial report.
9. Automated tests cover reporting-window boundaries, counts, missing data, formatting, and failure paths.
10. The Monday 09:00 IST schedule is installed only after configuration and a successful manual run; its local-time behavior is documented and verified.

## 11. Open questions and implementation gates

These are known items to resolve before a live run:

1. **Jira URL:** Obtain the HTTPS base URL for the Jira site hosting `MCDIFMS`.
2. **Jira issue types:** Confirm exact names for incidents and service requests.
3. **SLA support:** Inspect available Jira/Jira Service Management fields and endpoints; agree on the SLA target and calculation.
4. **Age buckets:** Confirm business-preferred aging ranges or approve proposed configurable defaults.
5. **Risk policy:** Validate priority mappings, blocker signals, and RAG thresholds with stakeholders.
6. **Confluence access:** Verify API version, endpoint, permissions, and authentication against `kb.epam.com`.
7. **Schedule operation:** Confirm the Mac is expected to be available at run time and decide how missed runs should be handled.
8. **Delivery output:** Confirm that a local `.eml` draft and report copy are the desired review workflow before implementing draft handling.

## 12. Interview decisions recorded

- Jira project: `MCDIFMS`.
- Reporting window: previous complete Monday-to-Sunday week.
- Schedule: Monday at 09:00 IST.
- Stakeholder sections: executive summary, progress, upcoming work, risks/blockers, and decisions/asks.
- Detail level: aggregate summaries; highlight key risks/blockers.
- Operational scope: incidents and service requests across the Jira project.
- Metrics: ticket volume, open backlog, aging, and SLA met/breached where data is available.
- IAM access is context only and does not filter the report.
- Risk/blocker identification is not standardized; propose rules for review.
- Overall RAG: include proposed, transparent thresholds for review.
- Recipients: `shivendra_sisodia@epam.com`.
- Delivery: email body only, saved as a draft for manual review; do not auto-send.
- Execution: scheduled local script on the manager's Mac.
- Documentation source: Confluence space `MCDIFMSKB`, with recent page links and short excerpts.
- Authentication: existing locally stored Atlassian API token paired with `shivendra_sisodia@epam.com`.
- Failure policy: fail clearly on required Jira/Confluence fetch failure; no misleading partial report.
