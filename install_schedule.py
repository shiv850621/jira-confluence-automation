import os
import plistlib
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import generate_report


LABEL = "com.local.weekly-status-report"


def main():
    try:
        generate_report.get_config()
    except ValueError as error:
        print(f"Schedule not installed: {error}", file=sys.stderr)
        return 1

    local_run_at = datetime.now(timezone.utc).replace(
        hour=9, minute=0, second=0, microsecond=0
    ).astimezone()
    weekday = (local_run_at.weekday() + 1) % 7
    report_dir = generate_report.REPORTS_DIR
    report_dir.mkdir(parents=True, exist_ok=True)

    plist_path = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    plist_data = {
        "Label": LABEL,
        "ProgramArguments": [
            sys.executable,
            str(generate_report.HERE / "generate_report.py"),
        ],
        "WorkingDirectory": str(generate_report.HERE),
        "StartCalendarInterval": {
            "Weekday": weekday,
            "Hour": local_run_at.hour,
            "Minute": local_run_at.minute,
        },
        "StandardOutPath": str(report_dir / "launchd.log"),
        "StandardErrorPath": str(report_dir / "launchd.log"),
    }
    plist_bytes = plistlib.dumps(plist_data)
    if plist_path.exists() and plist_path.read_bytes() != plist_bytes:
        print(
            f"Schedule not installed: an existing LaunchAgent differs at {plist_path}",
            file=sys.stderr,
        )
        return 1
    if not plist_path.exists():
        plist_path.write_bytes(plist_bytes)

    domain = f"gui/{os.getuid()}"
    result = subprocess.run(
        ["launchctl", "bootstrap", domain, str(plist_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown launchctl error"
        print(
            f"LaunchAgent saved but could not be loaded: {detail}\n"
            f"Plist: {plist_path}",
            file=sys.stderr,
        )
        return 1

    print(f"Weekly report scheduled for Monday {local_run_at:%H:%M} local time (09:00 UTC).")
    print(f"LaunchAgent: {plist_path}")
    print("The scheduled run generates an email draft; it does not send email.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
