"""Shared verdict rules for current and archived QA reports."""
QUOTA_REASON = (
    "Gemini reached its API quota or rate limit (HTTP 429). "
    "Wait for quota to become available, then rerun the issue."
)


def quota_error(error):
    text = str(error).upper()
    return ("RESOURCE_EXHAUSTED" in text or
            ("429" in text and any(token in text for token in ("QUOTA", "RATE LIMIT", "TOO MANY REQUESTS"))))


def status(result):
    if result.get("status"):
        return result["status"]
    if result["passed"]:
        return "Pass"
    if result.get("reason", "").startswith("Recovery exhausted: Error calling model") and quota_error(result["reason"]):
        return "Blocked"
    return "Fail"


def reason(result):
    if status(result) == "Blocked" and not result.get("status"):
        return QUOTA_REASON + " This criterion could not be verified."
    return result["reason"]


def overall(results):
    statuses = {status(r) for r in results}
    if "Fail" in statuses:
        return "Fail"
    return "Blocked" if "Blocked" in statuses or not statuses else "Pass"
