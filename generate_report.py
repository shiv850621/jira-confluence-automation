import base64
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


HERE = Path(__file__).resolve().parent
PROJECT_ENV = HERE.parent / "module03-task" / ".env"
REPORTS_DIR = HERE / "reports"
PROJECT_KEY = "Mcd-IFMS"
DEFAULT_SPACE_KEY = "MCDIFMSKB"
DEFAULT_CONFLUENCE_URL = "https://kb.epam.com"


def load_env_file(path):
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


def get_config():
    load_env_file(PROJECT_ENV)
    load_env_file(HERE / ".env")
    config = {
        "jira_base_url": os.environ.get("JIRA_BASE_URL", "").rstrip("/"),
        "email": os.environ.get("ATLASSIAN_EMAIL", ""),
        "token": os.environ.get("JIRA_API_TOKEN", ""),
        "confluence_base_url": os.environ.get(
            "CONFLUENCE_BASE_URL", DEFAULT_CONFLUENCE_URL
        ).rstrip("/"),
        "space_key": os.environ.get("CONFLUENCE_SPACE_KEY", DEFAULT_SPACE_KEY),
        "recipients": [
            address.strip()
            for address in os.environ.get(
                "REPORT_RECIPIENTS", "shivendra_sisodia@epam.com"
            ).split(",")
            if address.strip()
        ],
    }
    missing = [
        name
        for name, value in (
            ("JIRA_BASE_URL", config["jira_base_url"]),
            ("ATLASSIAN_EMAIL", config["email"]),
            ("JIRA_API_TOKEN", config["token"]),
        )
        if not value
    ]
    if missing:
        raise ValueError("Missing required configuration: " + ", ".join(missing))
    if not config["jira_base_url"].startswith("https://"):
        raise ValueError("JIRA_BASE_URL must start with https://")
    if not config["confluence_base_url"].startswith("https://"):
        raise ValueError("CONFLUENCE_BASE_URL must start with https://")
    return config


class SameHostRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        if urlsplit(request.full_url).netloc.lower() != urlsplit(new_url).netloc.lower():
            raise HTTPError(
                new_url, code, "Refusing cross-host API redirect", headers, file_pointer
            )
        return super().redirect_request(
            request, file_pointer, code, message, headers, new_url
        )


def api_request(url, email, token, payload=None):
    credentials = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/json",
        "Authorization": f"Basic {credentials}",
        "User-Agent": "weekly-status-report/1.0",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = Request(
        url,
        data=body,
        headers=headers,
    )
    try:
        with build_opener(SameHostRedirectHandler()).open(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise RuntimeError(f"API request failed with HTTP {error.code}: {url}") from None
    except URLError as error:
        raise RuntimeError(f"Could not connect to API: {error.reason}") from None
    except TimeoutError:
        raise RuntimeError(f"API request timed out: {url}") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RuntimeError(f"API returned an invalid JSON response: {url}") from None


def fetch_jira_issues(config):
    jql = f'project = "{PROJECT_KEY}" AND (resolution IS EMPTY OR updated >= -7d)'
    issues = []
    next_page_token = None
    endpoint = f'{config["jira_base_url"]}/rest/api/3/search/jql'
    while True:
        payload = {
            "jql": jql + " ORDER BY priority DESC, updated DESC",
            "maxResults": 100,
            "fields": [
                "summary",
                "status",
                "assignee",
                "priority",
                "duedate",
                "updated",
                "resolution",
                "resolutiondate",
                "labels",
            ],
        }
        if next_page_token:
            payload["nextPageToken"] = next_page_token
        data = api_request(
            endpoint,
            config["email"],
            config["token"],
            payload,
        )
        issues.extend(data.get("issues", []))
        next_page_token = data.get("nextPageToken")
        if not next_page_token or data.get("isLast") is True:
            break
    return issues


class PlainTextHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        text = " ".join(data.split())
        if text:
            self.parts.append(text)

    def text(self):
        return " ".join(self.parts)


def strip_html(value):
    parser = PlainTextHTML()
    parser.feed(value or "")
    return html.unescape(parser.text())


def fetch_confluence_pages(config):
    query = urlencode(
        {
            "spaceKey": config["space_key"],
            "type": "page",
            "limit": 100,
            "orderby": "modified",
            "expand": "body.storage,version",
        }
    )
    url = f'{config["confluence_base_url"]}/rest/api/content?{query}'
    data = api_request(url, config["email"], config["token"])
    return data.get("results", [])


def issue_is_overdue(issue, today):
    due_date = (issue.get("fields") or {}).get("duedate")
    status = (issue.get("fields") or {}).get("status") or {}
    resolution = (issue.get("fields") or {}).get("resolution")
    return bool(
        due_date
        and due_date < today.isoformat()
        and not resolution
        and status.get("statusCategory", {}).get("key") != "done"
    )


def summarize(issues, today):
    open_issues = []
    recently_completed = []
    overdue = []
    due_soon = []
    blockers = []
    status_counts = {}
    week_end = today + timedelta(days=7)

    for issue in issues:
        fields = issue.get("fields") or {}
        status = fields.get("status") or {}
        status_name = status.get("name", "Unknown")
        status_counts[status_name] = status_counts.get(status_name, 0) + 1
        done = status.get("statusCategory", {}).get("key") == "done"

        if done:
            if fields.get("resolutiondate", "")[:10] >= (
                today - timedelta(days=7)
            ).isoformat():
                recently_completed.append(issue)
            continue

        open_issues.append(issue)
        due_date = fields.get("duedate")
        if issue_is_overdue(issue, today):
            overdue.append(issue)
        elif due_date and today.isoformat() <= due_date <= week_end.isoformat():
            due_soon.append(issue)

        labels = {label.lower() for label in fields.get("labels") or []}
        if "blocked" in status_name.lower() or labels.intersection(
            {"blocked", "blocker", "impediment"}
        ):
            blockers.append(issue)

    return {
        "open": open_issues,
        "recently_completed": recently_completed,
        "overdue": overdue,
        "due_soon": due_soon,
        "blockers": blockers,
        "status_counts": status_counts,
    }


def issue_line(issue):
    fields = issue.get("fields") or {}
    status = (fields.get("status") or {}).get("name", "Unknown")
    assignee = fields.get("assignee") or {}
    owner = assignee.get("displayName", "Unassigned")
    due = fields.get("duedate") or "No due date"
    key = issue.get("key", "Unknown")
    summary = fields.get("summary", "(no summary)")
    return f'- {key} — {summary} (status: {status}; owner: {owner}; due: {due})'


def confluence_link(base_url, page):
    webui = (page.get("_links") or {}).get("webui", "")
    return urljoin(base_url + "/", webui) if webui else ""


def build_report(issues, pages, generated_at, confluence_base_url):
    today = generated_at.date()
    summary = summarize(issues, today)
    project_url = f'{confluence_base_url}/'
    lines = [
        f"# Weekly status report — {PROJECT_KEY}",
        "",
        f"Generated {generated_at.strftime('%Y-%m-%d %H:%M UTC')}.",
        "",
        "## Overall status",
        "",
        f"- Open issues: {len(summary['open'])}",
        f"- Completed in the last 7 days: {len(summary['recently_completed'])}",
        f"- Overdue open issues: {len(summary['overdue'])}",
        f"- Open issues due in the next 7 days: {len(summary['due_soon'])}",
        f"- Identified blockers: {len(summary['blockers'])}",
        "",
        "### Jira status breakdown",
        "",
    ]
    if summary["status_counts"]:
        lines.extend(
            f"- {status}: {count}"
            for status, count in sorted(summary["status_counts"].items())
        )
    else:
        lines.append("- No matching Jira issues were returned.")

    for title, key in (
        ("Blockers", "blockers"),
        ("Overdue", "overdue"),
        ("Due in the next 7 days", "due_soon"),
        ("Completed in the last 7 days", "recently_completed"),
    ):
        lines.extend(["", f"### {title}", ""])
        if summary[key]:
            lines.extend(issue_line(issue) for issue in summary[key][:15])
            if len(summary[key]) > 15:
                lines.append(f"- And {len(summary[key]) - 15} more.")
        else:
            lines.append("- None identified.")

    lines.extend(["", "## Confluence updates", ""])
    if pages:
        for page in pages[:10]:
            title = page.get("title", "(untitled page)")
            link = confluence_link(confluence_base_url, page)
            updated = (page.get("version") or {}).get("when", "unknown date")[:10]
            body = strip_html(
                ((page.get("body") or {}).get("storage") or {}).get("value", "")
            )
            excerpt = re.sub(r"\s+", " ", body).strip()
            if len(excerpt) > 300:
                excerpt = excerpt[:297].rstrip() + "..."
            label = f"[{title}]({link})" if link else title
            lines.append(f"- {label} (updated {updated})")
            if excerpt:
                lines.append(f"  - {excerpt}")
    else:
        lines.append("- No pages were returned from the configured Confluence space.")

    lines.extend(
        [
            "",
            "## Next steps",
            "",
            "- Review overdue issues and confirm recovery plans with their owners.",
            "- Follow up on blockers and issues due in the next 7 days.",
            "- Confirm that Jira milestones and Confluence project updates are current.",
            "",
            f"Confluence space: {project_url}",
        ]
    )
    return "\n".join(lines) + "\n"


def save_draft(report, recipients, generated_at):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    date_stamp = generated_at.strftime("%Y-%m-%d")
    report_path = REPORTS_DIR / f"weekly-status-{date_stamp}.md"
    draft_path = REPORTS_DIR / f"weekly-status-{date_stamp}.eml"
    subject = f"Weekly status report — {PROJECT_KEY} — {date_stamp}"
    report_path.write_text(report, encoding="utf-8")

    message = EmailMessage()
    message["To"] = ", ".join(recipients)
    message["Subject"] = subject
    message.set_content(report)
    draft_path.write_bytes(message.as_bytes())
    return report_path, draft_path


def main():
    try:
        config = get_config()
        generated_at = datetime.now(timezone.utc)
        issues = fetch_jira_issues(config)
        pages = fetch_confluence_pages(config)
        report = build_report(
            issues, pages, generated_at, config["confluence_base_url"]
        )
        report_path, draft_path = save_draft(
            report, config["recipients"], generated_at
        )
    except (ValueError, RuntimeError) as error:
        print(f"Weekly status report failed: {error}", file=sys.stderr)
        return 1

    print(f"Report saved: {report_path}")
    print(f"Email draft saved: {draft_path}")
    print("Review the draft and open it in your mail application to send.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
