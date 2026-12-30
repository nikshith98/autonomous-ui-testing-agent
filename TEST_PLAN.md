# Test plan

## Scope and trigger

Exercise login, cart changes and checkout on SauceDemo in one isolated Chromium session. See [scenario coverage](SCENARIOS.md).

## Execution

1. Create an issue with a user story and observable acceptance criteria. The ready command adds the simulated Ready for QA marker to its body.
2. The local ready transition starts execution. In GitHub, applying the RFQA label starts the hosted workflow. Use `python agent.py run ISSUE` for a manual rerun. LangGraph reads the issue through GitHub CLI and checks for the ready marker or label.
3. Gemini generates a structured plan with one procedure and expected result per criterion. Compare the generated plan to the coverage table when reviewing a run.
4. Playwright MCP opens the target. At each decision Gemini receives the procedure, latest accessibility snapshot and action history. It selects a visible element by its role or name and uses its current reference to click or type. Keyboard actions operate on the focused control.

## Bounds and recovery

The prompt treats page and issue content as data and asks the agent to use visible controls to resolve unexpected filters, focus and overlays. Each criterion has a budget of 14 decision iterations including at most two recovery attempts. After a tool error or unchanged snapshot the agent observes the page again. Browser calls time out after 45 seconds.

## Verdict and review

When the executor proposes a verdict, a separate Gemini call checks the current snapshot and action history. A pass requires a positive verdict and a supporting quote found verbatim in the snapshot. For an absence check, confirm both the selected filter and the contents of the visible list.

Review the snapshots and report.json under evidence/<run-id>/. Inspect the action history and last observed state for failed criteria. A browser startup, quota or navigation error blocks product validation even when the CLI records a failure. The command exits nonzero if any criterion fails.

## Dashboard

Use the dashboard to follow the plan and browser actions, inspect each verdict alongside its saved accessibility snapshot, and compare elapsed time, retry count and action count. Instrumented runs append UTC events to events.jsonl. Older reports remain readable; missing timings are displayed as unavailable.
