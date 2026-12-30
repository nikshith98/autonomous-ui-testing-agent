"""Format a single RFQA run as an issue comment."""
import json
import os
from pathlib import Path


def format_verdict(folder, run_url):
    reports = list(folder.glob("*/report.json"))
    results = json.loads(reports[0].read_text(encoding="utf-8")) if len(reports) == 1 else []
    if not results:
        return f"### QA verdict · Blocked\n\nExecution ended before criteria could be scored. [Run logs]({run_url})"
    passed = sum(result["passed"] for result in results)
    verdict = "Pass" if passed == len(results) else "Fail"
    lines = [f"### QA verdict · {verdict}", "", f"{passed}/{len(results)} acceptance criteria passed.", ""]
    for number, result in enumerate(results, 1):
        status = "PASS" if result["passed"] else "FAIL"
        lines.append(f"- **AC{number} · {status}** — {result['criterion']}")
        if not result["passed"]:
            lines.append(f"  {result['reason']}")
    lines.extend(["", f"[Run logs and browser evidence]({run_url})"])
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_verdict(Path("current-evidence"), os.environ["RUN_URL"]))
