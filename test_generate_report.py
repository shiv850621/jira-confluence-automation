from email import policy
from email.parser import BytesParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from datetime import date, datetime, timezone

import generate_report


def make_issue(
    key,
    status,
    category,
    due=None,
    updated="2026-09-29T00:00:00.000+0000",
    labels=None,
    resolution=None,
    resolutiondate=None,
):
    return {
        "key": key,
        "fields": {
            "summary": f"Summary for {key}",
            "status": {
                "name": status,
                "statusCategory": {"key": category},
            },
            "assignee": {"displayName": "A. Owner"},
            "duedate": due,
            "updated": updated,
            "labels": labels or [],
            "resolution": resolution,
            "resolutiondate": resolutiondate,
        },
    }


class ReportTests(unittest.TestCase):
    def test_summarize_counts_open_overdue_blocked_and_recently_completed(self):
        issues = [
            make_issue("MCD-1", "In Progress", "indeterminate", due="2026-09-28"),
            make_issue("MCD-2", "To Do", "new", due="2026-10-02", labels=["blocked"]),
            make_issue(
                "MCD-3",
                "Done",
                "done",
                resolution={"name": "Fixed"},
                resolutiondate="2026-09-25T00:00:00.000+0000",
            ),
        ]

        summary = generate_report.summarize(issues, date(2026, 9, 29))

        self.assertEqual(len(summary["open"]), 2)
        self.assertEqual([issue["key"] for issue in summary["overdue"]], ["MCD-1"])
        self.assertEqual([issue["key"] for issue in summary["blockers"]], ["MCD-2"])
        self.assertEqual([issue["key"] for issue in summary["due_soon"]], ["MCD-2"])
        self.assertEqual(
            [issue["key"] for issue in summary["recently_completed"]], ["MCD-3"]
        )

    def test_build_report_includes_counts_and_confluence_context(self):
        report = generate_report.build_report(
            [make_issue("MCD-4", "In Progress", "indeterminate")],
            [
                {
                    "title": "Milestone plan",
                    "_links": {"webui": "/spaces/MCDIFMSKB/pages/123"},
                    "version": {"when": "2026-09-28T10:00:00.000Z"},
                    "body": {
                        "storage": {
                            "value": "<p>Delivery milestone is next week.</p>"
                        }
                    },
                }
            ],
            datetime(2026, 9, 29, 9, 0, tzinfo=timezone.utc),
            "https://kb.epam.com",
        )

        self.assertIn("Open issues: 1", report)
        self.assertIn("[Milestone plan](https://kb.epam.com/spaces/MCDIFMSKB/pages/123)", report)
        self.assertIn("Delivery milestone is next week.", report)

    def test_save_draft_creates_readable_email_and_report(self):
        original_reports_dir = generate_report.REPORTS_DIR
        with TemporaryDirectory() as temp_dir:
            generate_report.REPORTS_DIR = Path(temp_dir)
            try:
                report_path, draft_path = generate_report.save_draft(
                    "# Weekly update\n",
                    ["stakeholder@example.com"],
                    datetime(2026, 9, 29, 9, 0, tzinfo=timezone.utc),
                )
                draft = BytesParser(policy=policy.default).parsebytes(
                    draft_path.read_bytes()
                )

                self.assertTrue(report_path.is_file())
                self.assertEqual(draft["To"], "stakeholder@example.com")
                self.assertIn("Weekly status report", draft["Subject"])
                self.assertIn("Weekly update", draft.get_content())
            finally:
                generate_report.REPORTS_DIR = original_reports_dir


if __name__ == "__main__":
    unittest.main()
