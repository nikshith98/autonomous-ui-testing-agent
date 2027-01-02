"""Local QA dashboard. Launch with: python -m streamlit run dashboard.py"""
import json
from datetime import datetime
from pathlib import Path

import streamlit as st
from scripts import verdict_status as verdict

ROOT = Path(__file__).resolve().parent / "evidence"
st.set_page_config(page_title="QA Observatory", page_icon="◎", layout="wide")


def read_events(folder):
    path = folder / "events.jsonl"
    events = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # A running agent may still be appending the final line.
    return events


def read_report(folder):
    try:
        return json.loads((folder / "report.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


st.sidebar.title("◎ QA Observatory")
tab = st.sidebar.radio("Workspace", ["Overview", "Agent activity", "Traceability", "Performance", "Logs"])
folders = sorted((f for f in ROOT.glob("*") if f.is_dir()),
                 key=lambda f: f.stat().st_mtime, reverse=True)
if not folders:
    st.info("Run an issue to start collecting evidence.")
    st.stop()
folder = st.sidebar.selectbox("Run", folders, format_func=lambda f: f.name[:12])
st.sidebar.caption("LangGraph · Gemini · Playwright MCP")
st.sidebar.button("Refresh run list")


@st.fragment(run_every="3s")
def panel():
    events = read_events(folder)
    report = read_report(folder)
    start = next((e for e in events if e["event"] == "Started"), {})
    plan = next((e["steps"] for e in events if e["event"] == "Plan ready"), [])
    last = events[-1] if events else {}
    live_results = [e for e in events if e["event"] == "Verdict"]
    completed = sum(verdict.status(r) != "Blocked" for r in (report or live_results))
    passed = sum(bool(r["passed"]) for r in (report or live_results))
    status = verdict.overall(report) if report else last.get("event", "Awaiting evidence")
    st.caption("QA OBSERVATORY  /  RUN " + folder.name[:12].upper())
    st.title(tab)
    if (folder / "blocked.txt").is_file():
        status = "Blocked"
        st.warning((folder / "blocked.txt").read_text(encoding="utf-8"))
    st.caption(f"Issue {start.get('issue', 'unrecorded')}  ·  {status}  ·  {start.get('target', 'Target unrecorded')}")
    rows = [dict(criterion=r["criterion"], verdict=verdict.status(r),
                 reason=verdict.reason(r)) for r in report]
    if tab in ("Overview", "Performance"):
        elapsed = None
        if start and last:
            end = datetime.fromisoformat(last["time"])
            elapsed = (end - datetime.fromisoformat(start["time"])).total_seconds()
        columns = st.columns(4)
        columns[0].metric("Criteria scored", completed)
        columns[1].metric("Pass rate", f"{passed/completed:.0%}" if completed else "—")
        columns[2].metric("Elapsed to last event", f"{elapsed:.1f} s" if elapsed is not None else "—")
        columns[3].metric("Retries", sum(e["event"] == "Retry" for e in events) if events else "—")
        if tab == "Overview":
            st.subheader("Acceptance results")
            if rows:
                st.dataframe(rows, hide_index=True, use_container_width=True)
            else:
                st.info(last.get("event", "Waiting for the agent"))
                if live_results:
                    st.dataframe(live_results, hide_index=True)
        else:
            st.subheader("Browser actions per criterion")
            counts = {f"AC{i}": sum(1 for a in r.get("actions", []) if "action" in a)
                      for i, r in enumerate(report, 1)}
            if counts:
                st.bar_chart({"Criterion": list(counts), "Attempts": list(counts.values())},
                             x="Criterion", y="Attempts", horizontal=True, color="#147d79")
            times = {}
            for entry in events:
                if entry.get("criterion"):
                    times.setdefault(entry["criterion"], []).append(entry)
            if times:
                st.subheader("Criterion timing")
                timing = []
                for index, entries in sorted(times.items()):
                    start_time = datetime.fromisoformat(entries[0]["time"])
                    boundary = next((e for e in events if e["event"] == "Testing"
                                     and e["criterion"] == index + 1), entries[-1])
                    end_time = datetime.fromisoformat(boundary["time"])
                    timing.append({"Criterion": f"AC{index}", "Elapsed seconds": round((end_time-start_time).total_seconds(), 1),
                                   "Snapshots": sum(e["event"] == "Snapshot" for e in entries),
                                   "Retries": sum(e["event"] == "Retry" for e in entries)})
                st.dataframe(timing, hide_index=True)
            st.caption("Attempts include failed browser calls. Timing and retry metrics require an instrumented run.")
    elif tab == "Agent activity":
        config = next((e for e in events if e["event"] == "Agent configured"), {})
        st.subheader(last.get("event", "Historical run"))
        st.caption(f"Model: {config.get('model', 'unrecorded')} · Decision budget: 14 per criterion · Recovery budget: 2")

        if events:
            st.dataframe([{"UTC": e["time"], "Stage": e["event"], "Criterion": str(e.get("criterion", "")),
                           "Activity": e.get("action", e.get("error", "")), "Element": e.get("element", "")}
                          for e in reversed(events)], hide_index=True, use_container_width=True)
        else:
            st.info("This run predates live activity tracking. Its recorded actions are in Logs.")
    elif tab == "Traceability":
        for i in range(max(len(plan), len(report))):
            step = plan[i] if i < len(plan) else {}
            result = report[i] if i < len(report) else {}
            with st.expander(f"AC{i+1} · {step.get('criterion') or result.get('criterion')}", expanded=i == 0):
                if step:
                    st.text("Procedure: " + step["procedure"])
                    st.text("Expected: " + step["expected"])
                if result:
                    st.text(verdict.status(result).upper() + " · " + verdict.reason(result))
                    if result.get("quote"):
                        st.code(result["quote"], language=None)
                paths = sorted(folder.glob(f"{i+1}-*.txt"), key=lambda p: int(p.stem.split("-")[-1]))
                if paths:
                    chosen = st.selectbox("Snapshot", paths, index=len(paths)-1,
                                          format_func=lambda p:p.name, key=f"{folder.name}-{i}")
                    frame = chosen.with_suffix(".png")
                    if frame.is_file():
                        st.image(str(frame), caption=f"Browser capture · {frame.stem}")
                    for stage in ("before", "after"):
                        image = chosen.with_name(f"{chosen.stem}-{stage}.png")
                        if image.is_file():
                            st.image(str(image), caption=f"{stage.capitalize()} action: {image.name}")
                    st.code(chosen.read_text(encoding="utf-8"), language=None)
    else:
        records = events or [dict(criterion=i, **a) for i,r in enumerate(report,1) for a in r.get("actions",[])]
        if not records:
            records = rows
        logs = "\n".join(json.dumps(e, ensure_ascii=False) for e in records)
        query = st.text_input("Filter log lines")
        st.code("\n".join(line for line in logs.splitlines() if query.lower() in line.lower()) or "No matching entries", language=None)
        st.download_button("Download logs", logs, file_name=f"{folder.name}.jsonl")


panel()
