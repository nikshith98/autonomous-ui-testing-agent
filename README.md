# Autonomous UI testing agent

LangGraph reads a GitHub issue marked **Ready for QA**, asks Gemini to plan tests, then executes them against [SauceDemo](https://www.saucedemo.com/) in an isolated Chromium session. Playwright MCP supplies accessibility snapshots and element references.

## Setup (PowerShell)

Install Python 3.11+, Node.js 22+, and GitHub CLI. From this repository run:

```powershell
gh auth login
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
npx -y @playwright/mcp install-browser chrome-for-testing
Copy-Item .env.example .env  # then fill in GOOGLE_API_KEY
```

Set QA_MODEL to override the default Gemini model. The GitHub account needs issue write access.

## Run

Edit issue.md to describe the story and observable acceptance criteria. Use an existing issue number or create one:

```powershell
$issue = python agent.py create --title "Verify SauceDemo login, cart and checkout" --body-file issue.md
python agent.py ready $issue
```

The ready command records the status in the issue body and simulates a board transition. Moving a new issue to ready starts the local agent immediately. Repeating ready on an already-ready issue skips execution. Use `python agent.py run ISSUE` for an explicit rerun. For a different app, pass `--target URL` to ready. Tests share one browser session so later criteria can check earlier actions. The CLI prints the plan and per-criterion results. Each criterion allows 14 decisions and two recovery attempts. Snapshots, action history and verdicts are saved under evidence/<run-id>/. A failing criterion or execution error returns a nonzero exit code.



## Dashboard

Install requirements, then run `python -m streamlit run dashboard.py --server.address 127.0.0.1`. Open http://127.0.0.1:8501. Select a run in the sidebar. Its activity, acceptance results, metrics and logs refresh every three seconds. Use **Refresh run list** to discover new runs. Older report-only runs have no recorded elapsed time.

## Trigger from GitHub

Create an issue with a user story and a list of acceptance criteria. In GitHub, add the **RFQA** or **Ready for QA** label to simulate moving the issue into the QA column. The label event starts the RFQA workflow on the default branch. Reapplying the label after removing it starts another run.

Set the repository Actions secret `GOOGLE_API_KEY`. Each run uses SauceDemo. Each workflow run uploads its evidence, including failed verdicts.

GitHub Actions posts the verdict and per-criterion results directly on the triggering issue. If setup or execution stops before scoring, the issue receives a Blocked verdict with the run logs.

For a visible local browser, run `python agent.py run 4 --headed`. In the dashboard, choose the run and open Traceability to review the screenshot beside each accessibility snapshot.

Each browser run saves a screenshot before and after every attempted click, text entry and key press. Open `evidence/<run-id>/screenshots.md` for links to each action and each passing criterion. Hosted runs include the same index in the evidence artifact.
