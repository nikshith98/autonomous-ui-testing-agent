"""Format a single RFQA run as an issue comment."""
import json
import os
from pathlib import Path
if __package__:
    from . import verdict_status as scoring
else:
    import verdict_status as scoring


def format_verdict(folder, run_url):
    reports = list(folder.glob("*/report.json"))
    results = json.loads(reports[0].read_text(encoding="utf-8")) if len(reports) == 1 else []
    if not results:
        blocked = next(folder.glob("*/blocked.txt"), None)
        message = blocked.read_text(encoding="utf-8") if blocked else "Execution ended before criteria could be scored."
        return f"### QA verdict · Blocked\n\n{message} [Run logs]({run_url})"
    passed = sum(result["passed"] for result in results)
    verdict = scoring.overall(results)
    blocked = sum(scoring.status(r) == "Blocked" for r in results)
    lines = [f"### QA verdict · {verdict}", "", f"{passed}/{len(results)} acceptance criteria passed. {blocked} blocked.", ""]
    for number, result in enumerate(results, 1):
        status = scoring.status(result).upper()
        lines.append(f"- **AC{number} · {status}** — {result['criterion']}")
        if not result["passed"]:
            lines.append(f"  {scoring.reason(result)}")
    lines.extend(["", f"[Run logs and browser evidence]({run_url})"])
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_verdict(Path("current-evidence"), os.environ["RUN_URL"]))
