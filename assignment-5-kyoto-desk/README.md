# Kyoto Desk
A one-person travel agency for a closed-timetable classroom exercise. A client wants two adults to visit Lake Kawaguchiko and reach Kyoto by 18:00, even if they miss their planned bus. One tempting train arrives earlier but gives passengers too little time to change. All services and prices in this repository are fictional.

## Inspect the completed case
1. Read the exact client prompt in [inputs/request.txt](inputs/request.txt).
2. Inspect the [four coordinator tickets](evidence/run/tasks), the [planner analysis](evidence/run/output/analysis.md), the [first draft](evidence/run/output/draft.md), the [review](evidence/run/output/review.md), and the [editor's changes](evidence/run/output/changes.md).
3. Read the [approved traveler handout](evidence/run/output/final.md) and [release record](evidence/run/output/release.md).
4. Compare the [one-prompt response](evidence/baseline.md) against the [team result](comparison.md). Run `python3 verify.py` to independently enumerate every feasible combination.

## Run a new Herdr session
Use Python 3.9+, Herdr 0.9.5 (POSIX shell), Codex CLI, and Claude Code. Sign in to both AI CLIs and confirm that each can answer a prompt on this machine. For Windows, use a Linux environment with support for local Unix sockets and pseudoterminals, such as WSL2. See the [Herdr quick start](https://herdr.dev/tui/docs/quick-start/).

From the extracted project folder, run `herdr`. In its first terminal run:
```sh
python3 desk.py launch
```
This original terminal becomes the coordinator. The launcher opens planner, editor and reviewer tabs inside that same Herdr workspace. The boss's only assignment is the text in `inputs/request.txt`, delivered to the coordinator. The workers receive the same source data alongside their individual tickets. Each role uses file markers to pick up work automatically. Switch tabs to watch each stage. The launcher prints the new run directory. Open its `output/final.md`, `output/approval.md` and `output/release.md` after completion. Runtime errors are kept in `error-<role>.txt`; restarting the launcher creates a fresh independent run. If a provider command reports an authentication error, sign in to that CLI and launch again.

Run `python3 desk.py baseline` separately for a new one-prompt comparison. It starts a fresh Codex process in a temporary directory and sends only the unchanged brief. Its output is saved under `runs/`. Model outputs can vary. The shipped comparison refers specifically to the included run. The verifier's thresholds and expected outputs are specific to the supplied exercise.

## Run with a personal Google account and Codex
Use Google's Antigravity CLI (`agy`) for the planner and reviewer. Install it in Ubuntu with `curl -fsSL https://antigravity.google/cli/install.sh | bash`, launch `agy` and complete Google sign-in. In a shell, check `agy -p "Reply only OK"` and `codex exec "Reply only OK"`. Start Herdr in this folder and run `python3 desk.py launch --partner agy` in its first terminal. Codex coordinates and edits. Each worker receives the selected tool explicitly. The older `--partner gemini` option is retained for accounts with supported legacy access.

## Team and prompt design
| Role | Tool in Herdr launcher | Decision | Handoff |
| --- | --- | --- | --- |
| Coordinator | Codex | Define scoped tickets and release approved copy | Four Markdown tickets, release record |
| Planner | Claude Code | Eliminate infeasible routes and calculate costs | Feasibility analysis |
| Editor | Codex | Turn a route analysis into an actionable handout | Draft, revision and change log |
| Reviewer | Claude Code | Independently recalculate and decide approval | Review, corrective request and final decision |

Each [role card](roles) specifies inputs, outputs and acceptance criteria. The shared [workflow contract](workflow.md) makes stage ownership explicit. The model returns filenames and Markdown as structured JSON. The driver validates keys, writes complete files, then creates the corresponding marker. The reviewer must return a concrete change request before the editor issues the second version. Subsequent approval gates can send that version back again. A limit of four revisions surfaces unresolved disputes. Each model call starts fresh with the role card, request, task and relevant prior-stage outputs.

## Run provenance
The included evidence was produced by four separate ChatGPT Work agents acting in the coordinator, planner, editor and reviewer roles. Each read and wrote its assigned shared files. An additional isolated agent answered the exact client request once for the baseline. The video demonstrates the resulting case artifacts and an independent route check. This host blocks Unix-domain sockets; Herdr 0.9.5 could not start its server here. The included run therefore does not establish the Herdr or two-CLI requirement. The launcher implements that configuration for a compatible machine. Its handoff, rejection/revision and release paths were exercised using simulated provider responses; those test outputs are excluded from the case evidence.

## Demo and submission
The [silent walkthrough](demo/KyotoDesk_Demo.mp4) and its [optional English narration script](demo/narration.md) cover the included run. For the Herdr live-demo criterion, capture your own four tabs after starting the launcher and show at least one real Claude and one Codex output, the review feedback and the resulting change. Use the remaining time for the baseline comparison. Upload the resulting 1–2 minute video to a location your instructor can open. Submit its link and the accessible GitHub repository link using the [course Google Form](https://forms.gle/nMHp5owwYidszwt58). The deadline is listed in Canvas.
