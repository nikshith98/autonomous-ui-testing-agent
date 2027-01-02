# Autonomous UI testing agent

Move a GitHub issue to **Ready for QA (RFQA)** by applying the label. The agent reads its acceptance criteria, generates a test plan, drives Chromium against [SauceDemo](https://www.saucedemo.com/), and posts a verdict on the issue.

## Review an existing run

Open the [committed submission evidence](evidence/README.md) to review the successful hosted run (7/7), per-criterion verdicts, and screenshots from the local runs directly on GitHub. No local setup or artifact download is required.

1. Open [issue #4](https://github.com/nikshith98/autonomous-ui-testing-agent/issues/4). Its seven criteria cover login validation, inventory, adding and removing products, checkout validation, the order subtotal, and confirmation.
2. Follow the run link in a QA verdict comment, or select **RFQA issue 4** in [GitHub Actions](https://github.com/nikshith98/autonomous-ui-testing-agent/actions/workflows/rfqa.yml).
3. In the run summary, download the evidence artifact and extract the ZIP. Open the run folder's `report.json` for criterion results and `screenshots.md` for clickable before/after images and passing-step evidence. Screenshot indexes are available for runs made after screenshot capture was added.

For example, review **AC4** by comparing the cart immediately before and after removing the Bike Light. The after image should show the Backpack remaining and a badge of **1**. Compare that image with the agent's cited snapshot text and verdict. See the [scenario mapping](SCENARIOS.md) and [test strategy](TEST_PLAN.md).

## Trigger a hosted run

Set the repository Actions secret `GOOGLE_API_KEY` under **Settings → Secrets and variables → Actions**. Create an issue using the [sample user story and acceptance criteria](issue.md), then add the **RFQA** or **Ready for QA** label. The label event selects the issue automatically. To trigger it again, remove and reapply the label.

GitHub Actions runs Chromium headlessly, uploads evidence and comments on the issue. A completed report lists each criterion as pass, fail or blocked. If execution stops before a report exists, the comment says **Blocked** and links to the logs.

## Watch the browser locally

From the cloned repository, use Python 3.12, Node.js 22. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npx -y @playwright/mcp install-browser chrome-for-testing
Copy-Item .env.example .env
```

Set `GOOGLE_API_KEY` in `.env`. Optionally set `QA_MODEL` to a Gemini model available to your key. To run the bundled SauceDemo criteria in a visible browser without GitHub CLI, use:

```powershell
python agent.py run --issue-file issue.md --headed
```

To read the live issue instead, install GitHub CLI, run `gh auth login`, then `python agent.py run 4 --headed`. The file-based run reads the checked-out criteria directly and skips the GitHub label check.

For a new local demonstration, the following commands create an issue, mark it ready in its body and start execution. They require issue write access.

```powershell
$issue = python agent.py create --title "Verify SauceDemo login, cart and checkout" --body-file issue.md
python agent.py ready $issue --headed
```

## Follow actions and inspect evidence

In a second terminal with the same virtual environment active, run:

```powershell
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

Open the [local dashboard](http://127.0.0.1:8501), click **Refresh run list**, and select the run. **Agent activity** shows browser actions. **Traceability** pairs each decision snapshot with its screenshots. **Overview**, **Performance**, and **Logs** show verdicts, elapsed time, retries and event history. To review a hosted artifact here, extract its run folder under `evidence/`.

| File inside `evidence/<run-id>/` | What to inspect |
| --- | --- |
| `screenshots.md` | Links to screenshots for each attempted click, text entry or key press, plus the observed frame for each passing criterion. |
| `<criterion>-<turn>-before.png` and `-after.png` | The browser immediately before and after an attempted action. |
| `<criterion>-<turn>.txt` and `.png` | The accessibility tree the agent used and the matching observed page. |
| `report.json` | Per-criterion verdict, reason, evidence quote and action history. |
| `events.jsonl` | Timestamped planning, actions, retries and verdicts. |

LangGraph coordinates issue ingestion, planning and execution. Gemini chooses actions using the current accessibility tree. Playwright MCP clicks or types using the element's current reference. A separate verification call checks the expected result against numbered snapshot lines. Each criterion allows 14 decision iterations and up to two recovery attempts.

When reviewing a failure, check the reason before attributing it to SauceDemo. A Gemini quota error (`429 RESOURCE_EXHAUSTED`) blocks the current criterion and skips remaining criteria with a Blocked verdict. Earlier results are preserved. Wait for available quota and rerun the issue.

## Windows startup errors

For `FileNotFoundError: [WinError 2]`, activate the project virtual environment and run `python agent.py doctor` from the repository root. It prints the paths Python can use for Node.js and npx, plus the optional GitHub CLI status, or names the first missing command. Follow its install hint, reopen PowerShell (or restart the IDE), reactivate the environment and run doctor again. On Windows the agent launches `npx.cmd`.

If doctor finds Node.js and npx and Playwright reports a missing browser executable, run `npx.cmd -y @playwright/mcp install-browser chrome-for-testing` from the same account. For other missing files, the filename and last lines of the traceback identify which component needs attention.
