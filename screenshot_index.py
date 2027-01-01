"""Build a portable index of browser screenshots from one run."""
import json
from pathlib import Path


def write_index(folder, results):
    events = [json.loads(line) for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = ["# Browser screenshots", ""]
    latest = {}
    for pos, event in enumerate(events):
        ac = event.get("criterion")
        if event["event"] == "Snapshot":
            latest[ac] = Path(event["file"]).with_suffix(".png")
        if event["event"] != "Browser action" or ac not in latest:
            continue
        before = Path(event.get("before") or latest[ac])
        after = latest[ac].with_name(latest[ac].stem + "-after.png")
        frames = [("Before", before), ("After", after)]
        if "before" not in event and not (folder / after).exists():
            for later in events[pos + 1:]:
                if later.get("criterion") != ac or later["event"] in ("Browser action", "Verdict"):
                    break
                if later["event"] == "Snapshot":
                    frames[1] = ("Next observation", Path(later["file"]).with_suffix(".png"))
                    break
        links = [f"[{label}]({path.name})" for label, path in frames if (folder / path).is_file()]
        lines.append(f"- AC{ac} {event['action']} {event.get('element', '')}: " + (" | ".join(links) or "No capture"))
    lines.extend(["", "## Passing steps", ""])
    for ac, result in enumerate(results, 1):
        if result["passed"] and ac in latest:
            path = latest[ac]
            link = f"[Screenshot]({path.name})" if (folder / path).is_file() else "Capture unavailable"
            lines.append(f"- {result['criterion']} — {link}")
    (folder / "screenshots.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
