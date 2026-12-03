# How to Fill Out the Weekly Status Report

Use [template.md](./template.md) to prepare a concise report for stakeholders. The report covers Jira project `MCDIFMS`, with incident and service-request metrics for the full project, and relevant context from Confluence space `MCDIFMSKB`.

## 1. Set the reporting period and data cutoff

- Prepare the report on Monday at 09:00 India Standard Time (IST, UTC+05:30).
- Cover the previous complete Monday-to-Sunday week: from Monday 00:00 IST inclusive through the report Monday 00:00 IST exclusive.
- Use the reporting-window cutoff for snapshot values such as open backlog, overdue work, and issue state.
- For upcoming work, look at open issues due in the seven days after the cutoff, and include milestone dates when Jira supports them.
- Record the generation time and the source retrieval time. Do not mix timezone windows.

## 2. Gather project progress from Jira

- Confirm that the Jira project key is `MCDIFMS` and that the query includes all project work needed for delivery reporting.
- Count issues completed in the reporting period using their resolution/completion timestamp or validated issue history. Current status by itself does not prove when an issue was completed.
- Summarize material changes to open work during the week only when Jira history supports that comparison.
- Record the current open backlog at the cutoff and, if useful, its status breakdown.
- Keep the summary aggregate. Do not add per-person workload totals or productivity rankings.
- Mention IAM access only when it is useful context. It is not a filter for this project-wide report.

## 3. Calculate service metrics

Count incidents and service requests across `MCDIFMS`, using the Jira issue type names confirmed for this instance. Fill in:

- **Tickets created:** incidents and requests created during the reporting period.
- **Open backlog:** matching issues open at the reporting cutoff.
- **Aging:** age of the open tickets at the cutoff, grouped into the approved age buckets. If bucket thresholds have not been agreed, label the buckets as provisional.
- **SLA:** use Jira Service Management SLA data or another validated source. Record the target and measurement window. If the source or fields are not available, write “Unavailable” and explain why; do not estimate from status or report a fabricated percentage.

## 4. Choose and explain the overall status

Use the organization's approved Red/Amber/Green thresholds if available. Until the proposed policy is approved, label the status as provisional and name the signals used.

Proposed starting signals for review:

- **Red:** A critical/highest-priority blocker threatens a commitment, or measured SLA attainment is below an agreed target.
- **Amber:** Overdue open work, an unresolved blocker, a near-term milestone at risk, or an SLA breach that does not meet the Red condition.
- **Green:** No Red or Amber signal is detected.
- **Not fully assessed:** Required fields or source data are missing, so the status cannot be supported.

Include one short explanation tied to data. Do not call the project Green just because a required data source failed.

## 5. Highlight risks, blockers, and asks

- Include only significant items that need stakeholder awareness or action.
- For each item, give its Jira key and link, short summary, triggering signal, impact, owner, mitigation/next action, and target date.
- Use signals such as an explicit blocker field/label, a critical priority, an overdue date, a threatened near-term milestone, or validated SLA breach. Say which signal triggered the highlight.
- The proposed rules are not established policy until approved. Avoid presenting a rule match as a confirmed business risk without describing its evidence and impact.
- Write each decision/ask as a specific action, identify who needs to respond, provide a requested-by date, and state the impact of delay.
- If no significant risk or ask exists, explicitly write “None identified” or “None”.

## 6. Add Confluence context

- Use the `MCDIFMSKB` space and select a few recently updated pages that are relevant to the reporting period.
- For each, include its title, working link, last-updated date, and a short factual excerpt or paraphrase.
- Keep excerpts brief and relevant; do not paste large page contents or sensitive material into the stakeholder email.
- If Confluence cannot be accessed, state that the source is unavailable and follow the report's failure policy rather than implying the pages were checked.

## 7. Protect sensitive information and review

- Never place an API token, password, authorization header, or secret in the report.
- Include owner names only for highlighted risks/blockers; do not rank or compare team members.
- Verify counts, reporting-window boundaries, issue-type filters, links, dates, and timezone before sharing.
- Distinguish observed facts from proposed interpretations, assumptions, and unavailable data.
- Keep the report concise. The intended delivery is an email body saved as a draft for manual review; do not send it automatically.

## 8. Example

See [example.md](./example.md) for a fictional illustration. Its figures, Jira keys, people, and events are placeholders and must not be treated as live project data.
