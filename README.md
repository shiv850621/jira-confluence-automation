# Weekly Jira status report

This Python 3 script reads issues from Jira project `MCDIFMS` and recent project context from Confluence space `MCDIFMSKB`. It produces a Markdown report and an `.eml` email draft; it does not send email.

## Configure

1. Set `JIRA_BASE_URL` in the existing `.env` file to the HTTPS base URL of the Jira site that hosts `MCDIFMS`. This is required; do not use the Confluence URL for it. `.env.example` is provided as a reference.
3. Confirm `ATLASSIAN_EMAIL` and `REPORT_RECIPIENTS`. The latter accepts comma-separated addresses.
4. `JIRA_API_TOKEN` is read from the existing `../module03-task/.env` file or from the process environment. That file is already excluded by Git. The script never prints the token.
5. If the Confluence space is on a different API host, update `CONFLUENCE_BASE_URL`. The defaults point to `https://kb.epam.com` and space `MCDIFMSKB`.

The Atlassian account must be allowed to read the Jira project and Confluence space. The API token must be accepted by both configured API sites.

## Run

From this directory:

```bash
python3 generate_report.py
```

The script writes a dated `.md` report and `.eml` draft under `reports/`. Review the draft in a mail application before sending it. API, authentication, and configuration errors are reported to stderr and return a non-zero exit code.

To run the focused offline tests:

```bash
python3 -m unittest -v
```

## Schedule on macOS

After completing the configuration above, install the weekly schedule:

```bash
python3 install_schedule.py
```

The installer creates and loads a per-user macOS LaunchAgent for Monday at 09:00 UTC, converted to the Mac's current local timezone. For the current `Asia/Kolkata` timezone, that is Monday at 14:30. If the Mac's timezone changes or observes daylight-saving time, reinstall or adjust the schedule to keep it aligned with 09:00 UTC. A scheduled run generates the draft files; sending the email remains a manual step.

## Target web application scaffold

The React/Vite, Express, and PostgreSQL target is being added alongside the
legacy Python generator. The current web scaffold does not yet connect to
Jira/Confluence, expose the report API, or generate reports.

Use Node.js `22.23.5`, npm, and Docker Compose v2. Create local configuration
files from the examples, then set a random development database password in
`infra/.env` and use the same password in `backend/.env`:

```bash
cp infra/.env.example infra/.env
cp backend/.env.example backend/.env
npm ci
docker compose -f infra/compose.yaml up -d
npm run dev
```

The frontend and backend bind to `127.0.0.1`. Run the available checks with
`npm test`, `npm run lint`, and `npm run build`. To stop PostgreSQL without
deleting its local volume, run `docker compose -f infra/compose.yaml down`.
