# Autonomous UI testing agent

LangGraph reads a GitHub issue marked **Ready for QA**, asks Gemini to plan tests, then executes them against the public Playwright TodoMVC demo in an isolated Chromium session. Playwright MCP supplies accessibility snapshots and element references.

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
$issue = python agent.py create --title "Track active and completed todos" --body-file issue.md
python agent.py ready $issue
python agent.py run $issue
```

The ready command records the status in the issue body and simulates a board transition. Start the run manually after applying it. Tests share one browser session so later criteria can check earlier actions. The CLI prints the plan and per-criterion results. Each criterion allows 14 decisions and two recovery attempts. Snapshots, action history and verdicts are saved under evidence/<run-id>/. A failing criterion or execution error returns a nonzero exit code.



## Dashboard and storefront

Install requirements, then run `python -m streamlit run dashboard.py --server.address 127.0.0.1`. Open http://127.0.0.1:8501. Select a run in the sidebar. Its activity, acceptance results, metrics and logs refresh every three seconds. Use **Refresh run list** to discover new runs. Older report-only runs have no recorded elapsed time.

Serve the demo shop in another terminal with `python -m http.server 8765 --bind 127.0.0.1 --directory storefront`. Run the shopper journey with `python agent.py run 3 --target http://127.0.0.1:8765`.

### Publish the shop in Google Sites

Create a blank Google Site. Under **Insert → Embed → Embed code**, paste the contents of [storefront/index.html](storefront/index.html). Select **Next → Insert**, size the embed so the cart is visible, then **Publish** and allow access from a signed-out browser. Run the same issue with the published URL as `--target`. Google Sites may load the shop in a separate iframe origin; allow the exact embed origin with `--embed-origin https://your-embed-host` if needed. [Google Sites embed instructions](https://support.google.com/sites/answer/90569)
