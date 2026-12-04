"""Kyoto Desk: each Herdr terminal runs one role with private model context."""
import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
TOOLS = {"coordinator": "codex", "planner": "claude", "editor": "codex", "reviewer": "claude"}


def atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + "." + uuid4().hex)
    temp.write_text(value, encoding="utf-8")
    temp.replace(path)


def ask(tool, prompt):
    # The model receives only the supplied text. The runner owns file writes.
    with tempfile.TemporaryDirectory() as folder:
        if tool == "codex":
            out = Path(folder) / "reply"
            args = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "-s",
                    "read-only", "-o", str(out), "-"]
        elif tool in ("gemini", "agy"):
            args = [tool, "-p", prompt, "--output-format", "text"]
        else:
            args = ["claude", "-p", "--tools", "", "--output-format", "text",
                    "--no-session-persistence"]
        result = subprocess.run(args, cwd=folder, input="" if tool in ("gemini", "agy") else prompt, text=True,
                                stdout=subprocess.PIPE, timeout=600, check=True)
        reply = out.read_text() if tool == "codex" else result.stdout
        if not reply.strip():
            raise ValueError("The AI tool returned an empty reply.")
        return reply


def stage(run, role, label, sources, outputs, direction, marker):
    if (run / "done" / marker).exists():
        return
    prompt = (ROOT / "roles" / (role + ".md")).read_text()
    prompt += "\n" + (ROOT / "workflow.md").read_text()
    prompt += "\nCLIENT REQUEST\n" + (ROOT / "inputs/request.txt").read_text()
    for name in sources:
        prompt += "\nINPUT FILE " + name + "\n" + (run / name).read_text()
    prompt += ("\nCURRENT STAGE ONLY: " + direction + "\nReturn a JSON object with exactly these keys: "
               + json.dumps(outputs) + ". Values are complete Markdown file contents as strings. "
               "The runner writes these files and sets markers. No outer commentary.")
    print(f"{role} | {TOOLS[role]} | {label}", flush=True)
    for attempt in range(2):
        raw = ask(TOOLS[role], prompt).strip()
        atomic(run / "logs" / f"{label}-{attempt+1}.txt", raw)
        if raw.startswith("```") and raw.endswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        try:
            obj = json.loads(raw)
            if not isinstance(obj, dict) or set(obj) != set(outputs) or not all(
                    isinstance(v, str) and v.strip() for v in obj.values()):
                raise ValueError("Missing output or unexpected key")
            break
        except ValueError:
            if attempt:
                raise
            prompt += "\nYour last response failed schema validation. Return valid JSON only."
    for name in outputs:
        atomic(run / name, obj[name].rstrip() + "\n")
    atomic(run / "done" / marker, "")
    print(f"{role} | saved {', '.join(outputs)}", flush=True)


def wait(run, *markers):
    limit = time.monotonic() + 3600
    while not all((run / "done" / m).exists() for m in markers):
        failures = list(run.glob("error-*.txt"))
        if failures or time.monotonic() > limit:
            raise RuntimeError("Blocked waiting for " + ", ".join(markers))
        time.sleep(1)


def work(run, role):
    ticket = "tasks/" + role + ".md"
    if role == "coordinator":
        stage(run, role, "dispatch", [], ["tasks/" + r + ".md" for r in TOOLS],
              "Write one scoped task per role. Assign work through these tickets.", "dispatch")
        wait(run, "reviewer")
        stage(run, role, "release", [ticket, "output/final.md", "output/approval.md"],
              ["output/release.md"], "Record the release and point to the unchanged final.md.", "coordinator")
        return
    wait(run, "dispatch")
    if role == "planner":
        stage(run, role, "analysis", [ticket], ["output/analysis.md"], "Analyze feasibility.", "planner")
        return
    wait(run, "planner")
    source = [ticket, "output/analysis.md"]
    if role == "editor":
        stage(run, role, "draft", source, ["output/draft.md"], "Write the initial traveler handout.", "draft")
    wait(run, "draft")
    source += ["output/draft.md"]
    if role == "reviewer":
        stage(run, role, "review", source, ["output/review.md"], "Audit the first draft and request a concrete revision.", "review")
    wait(run, "review")
    source += ["output/review.md"]
    for n in range(1, 5):
        final, changes, decision = [f"output/{key}-{n}.md" for key in ("final", "changes", "decision")]
        if role == "editor":
            stage(run, role, f"revision-{n}", source, [final, changes],
                  "Apply the outstanding feedback. Deliver the complete updated handout and change log.", f"revision-{n}")
        wait(run, f"revision-{n}")
        if role == "reviewer":
            stage(run, role, f"decision-{n}", source + [final, changes], [decision],
                  "Begin with APPROVED or REVISE on its own line. Verify exact figures and requested changes. Explain.", f"decision-{n}")
        wait(run, f"decision-{n}")
        verdict = (run / decision).read_text().splitlines()[0].strip()
        if verdict == "APPROVED":
            if role == "editor":
                for src, dest in [(final, "final"), (changes, "changes")]:
                    atomic(run / "output" / (dest + ".md"), (run / src).read_text())
                atomic(run / "done/editor", "")
            else:
                wait(run, "editor")
                atomic(run / "output/approval.md", (run / decision).read_text())
                atomic(run / "done/reviewer", "")
            return
        if verdict != "REVISE":
            raise ValueError("Invalid review decision: " + verdict)
        source += [final, decision]
    raise RuntimeError("Review limit reached without approval. See versioned feedback.")


def launch(partner):
    if not os.environ.get("HERDR_WORKSPACE_ID"):
        raise SystemExit("Open herdr in the project folder, then run this command in its first terminal.")
    for tool in ["herdr", "codex", partner]:
        if not shutil.which(tool):
            raise SystemExit("Install and sign in where applicable: " + tool)
    run = ROOT / "runs" / ("session-" + uuid4().hex[:10])
    run.mkdir(parents=True)
    print("Run directory:", run, flush=True)
    for role in ("planner", "editor", "reviewer"):
        response = subprocess.check_output(["herdr", "tab", "create", "--workspace",
                    os.environ["HERDR_WORKSPACE_ID"], "--cwd", str(ROOT), "--label", role, "--no-focus"], text=True)
        pane = json.loads(response)["result"]["root_pane"]["pane_id"]
        cmd = shlex.join([sys.executable, str(ROOT / "desk.py"), "worker", role, str(run), "--partner", partner])
        subprocess.run(["herdr", "pane", "run", pane, cmd], check=True)
    run_worker(run, "coordinator")


def run_worker(run, role):
    try:
        work(run, role)
    except Exception as exc:
        atomic(run / ("error-" + role + ".txt"), str(exc))
        raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    launch_parser = sub.add_parser("launch", help="Start four roles inside the current Herdr workspace")
    sub.add_parser("baseline", help="Send the unchanged request to a fresh single Codex session")
    w = sub.add_parser("worker")
    w.add_argument("role", choices=TOOLS)
    w.add_argument("run", type=Path)
    for parser in (launch_parser, w):
        parser.add_argument("--partner", choices=("claude", "gemini", "agy"), default="claude")
    args = cli.parse_args()
    if args.mode in ("launch", "worker"):
        TOOLS.update(planner=args.partner, reviewer=args.partner)
    if args.mode == "launch":
        launch(args.partner)
    elif args.mode == "worker":
        run_worker(args.run.resolve(), args.role)
    else:
        destination = ROOT / "runs" / ("baseline-" + uuid4().hex[:10] + ".md")
        atomic(destination, ask("codex", (ROOT / "inputs/request.txt").read_text()))
        print(destination)
