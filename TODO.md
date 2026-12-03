# Project Tasks

## Phase 1: Setup

- [ ] Set the Jira base URL and validate access to project `MCDIFMS`. (Configured `https://mcd-tools.atlassian.net`; blocked on Jira API authentication, which returned HTTP 401.)
- [ ] Confirm incident/request issue types and verify Confluence access to `MCDIFMSKB`. (Issue types could not be read because Jira authentication returned HTTP 401; Confluence API also returned HTTP 401 and the browser requires sign-in.)

## Phase 2: Implementation

- [x] Create the Jira/Confluence report generator and email-draft formatter.
- [x] Build the stakeholder report template, instructions, and example.
- [ ] Verify SLA fields, aging buckets, and risk/RAG rules against project data.

## Phase 3: Validation and scheduling

- [ ] Run against live data, review the draft, then install the Monday 09:00 IST schedule.

## Progress Notes

_AI updates this section as work progresses_

- Generator, tests, template, instructions, and fictional example are in place.
- Live Jira/Confluence configuration and validation remain outstanding.
- Phase 1 progress: configured Jira base URL `https://mcd-tools.atlassian.net` and aligned the report generator to project key `MCDIFMS`. Jira authentication at `/rest/api/3/myself` returned HTTP 401; direct project lookup returned HTTP 404, so project access and issue types remain unverified. Confluence API access to `MCDIFMSKB` returned HTTP 401, and the space URL redirected to sign-in. No issue types were inferred without project access.
