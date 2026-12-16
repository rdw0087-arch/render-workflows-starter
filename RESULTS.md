# Render Workflows Onboarding — Step 1 (Local Only) Results

Run: 2026-12-15 night ET (2026-12-16 ~04:14–04:17 UTC). **Nothing was deployed, no Render sign-in was performed, and no Render API key was used.** Step 2 (deploy) is a separate, user-confirmed step.

Skill followed: `render-oss/skills` → `skills/render-workflows/SKILL.md` (v2.5.0) + `references/onboarding-quickstart.md` Fast Path, default starter `researchAgent`.

## Versions (all verified in this run)

| Item | Version | Source |
|---|---|---|
| System python3 | Python 3.12.3 | `python3 --version` |
| ai-test-venv python | Python 3.12.3 | `~/workspace/venvs/ai-test-venv/bin/python3 --version` |
| Project venv python | Python 3.12.3 (`.venv`, created from system python3) | `.venv/bin/python --version` |
| Render Python SDK | **render 1.15.0** (latest 1.x; ≥1.14.0, so `ctx.sleep`/`ctx.invoke`/async flows supported) | `.venv/bin/python -m pip show render` |
| Render CLI | **v2.44.0** (≥2.42.0, so local `ctx.sleep`/`ctx.invoke` supported) | `render --version` → "render v2.44.0 / You are using the latest version" |

API signatures were verified against the installed 1.15.0 package before writing code:
`FlowContext.step(name, fn, /, *args, retry=None)`, `FlowContext.sleep(timedelta | str)`,
`FlowContext.invoke(task, *args, **kwargs) -> Awaitable[R]`, `Retry(max_retries, wait_duration_ms, backoff_scaling)`,
`Workflows.task(func=None, *, name, retry, timeout_seconds, plan)`, `Workflows.flow(...)`,
client `WorkflowsService.run_task(task_slug, input_data)` / `run_flow(flow_slug, input_data)`.
The `@app.task` + `await ctx.invoke(task_fn, ...)` pattern was confirmed against the SDK's own bundled test `render/workflows/tests/test_flow_invoke.py`.

## CLI install — failure and workaround (recorded plainly)

- `~/workspace/.tools/render-install.sh` FAILED: `Error: Failed to get latest release version`.
- The skill's Linux install (`curl -fsSL https://raw.githubusercontent.com/render-oss/cli/main/bin/install.sh | sh`) failed the same way.
- Root cause, verified: the install script queries `api.github.com`, and the unauthenticated GitHub API rate limit for this VM's egress IP is exhausted — `curl https://api.github.com/repos/render-oss/cli/releases/latest` returned **HTTP 403 "API rate limit exceeded for 104.29.196.211"**.
- Workaround used: the already-authenticated `gh` CLI resolved the latest release (tag `v2.44.0`) and downloaded `cli_2.44.0_linux_amd64.zip` + `cli_2.44.0_SHA256SUMS`; the zip's SHA-256 verified OK against the sums file, and the binary was installed to `~/.local/bin/render` (mode 755). `render --version` then reported v2.44.0.

## Project files (`~/workspace/render-workflows-starter-2026-12-15/`)

- `main.py` — the starter: `research_agent` durable async flow + `summarize_sources` registered task.
- `client.py` — companion SDK client (quickstart shape; local branch uses `run_task` with `RENDER_USE_LOCAL_DEV=true`).
- `requirements.txt` — `render>=1.14.0`
- `.gitignore` — `.venv/`, `__pycache__/`, `.env`
- `.venv/` — project virtualenv (Python 3.12.3, render 1.15.0)
- `dev-server.log` — dev server output from the verification run
- `run-cli.json`, `run-show.json`, `run-client.json` — captured run outputs
- `RESULTS.md` — this file

### Starter shape (exactly the skill's Fast Path default)

`research_agent` is a **Flow** (each `ctx.step` checkpoints/retries independently; the run pauses via `ctx.sleep`), while the analysis stage is a **Task** called via `ctx.invoke` so it runs as its own isolated run:

1. `docs = await ctx.step("search_docs", search_docs, topic, retry=RETRY)` — deterministic local stub data, zero external calls/keys. `RETRY = Retry(max_retries=2, wait_duration_ms=500, backoff_scaling=2.0)`.
2. `await ctx.sleep("5s")` — short durable sleep so the local run finishes quickly (skill default is 10s; shortened per instructions).
3. `points = await ctx.invoke(summarize_sources, topic, docs)` — registered child task (itself declared with `retry=RETRY`), wrapped in `try/except StepError` with a `fallback_points` step as the catchable fallback.
4. `return await ctx.step("synthesize", synthesize, topic, points)` — final step assembles `{topic, mode, summary}`; `mode` is `"zero-key-demo"` when no model key is set.

## Local verification — commands run and observed results

Dev server (background, then stopped after verification):

```bash
render workflows dev -- .venv/bin/python main.py
# → "Workflow server listening on port 8120" / "2 tasks found in main.py"
```

Registration (both confirmed):

```bash
render workflows flows list --local -o text
# research_agent    flw-dch10ts2e8hn0ghqgkag
render workflows tasks list --local -o text
# summarize_sources tsk-dch10ts2e8hn0ghqgk9g
```

Real run via CLI:

```bash
render workflows start research_agent --local --input='["render workflows"]' -o json
# → run id trn-dch113c2e8hn0ghqgkb0, status "running"
render workflows tasks runs show trn-dch113c2e8hn0ghqgkb0 --local -o json
# → status "completed"
```

**Sleep/wake evidence (from run timestamps):** parent flow run started `2026-12-16T04:16:13.378Z`; the invoked child task run started `2026-12-16T04:16:19.196Z` — a ~5.8s gap consistent with the recorded 5s `ctx.sleep` (plus the first step) elapsing before invocation; the parent completed at `04:16:19.710Z`, immediately after the child.

**Child invocation evidence:** run list shows child run `trn-dch114s2e8hn0ghqgkbg` with `taskId = tsk-dch10ts2e8hn0ghqgk9g` (summarize_sources) and `parentTaskRunId = trn-dch113c2e8hn0ghqgkb0`, status `completed`, results:

```json
[["[docs] Core concepts for render workflows (render workflows)",
  "[benchmarks] Latency and replay profile for render workflows (render workflows)"]]
```

Those exact child-produced strings appear in the parent's final output — the invoked child's result reached the resumed parent and the final step.

**Final run output (parent flow, `results`):**

```json
[{
  "mode": "zero-key-demo",
  "topic": "render workflows",
  "summary": "Brief for \"render workflows\":\n- [docs] Core concepts for render workflows (render workflows)\n- [benchmarks] Latency and replay profile for render workflows (render workflows)"
}]
```

Companion SDK client check (no `RENDER_API_KEY` needed locally):

```bash
RENDER_USE_LOCAL_DEV=true .venv/bin/python client.py "render workflows"
# → printed the identical results payload above (run completed end-to-end, ~7.6s incl. the 5s sleep)
```

Dev server stopped afterward and confirmed stopped: no `render workflows dev` / `main.py` processes remain and port 8120 no longer answers. (One operational note: the first `pkill -f "render workflows dev"` matched its own invoking shell's command line and terminated that shell too; the server was confirmed down by process list + port check afterward.)

## Notes / minor gates

- `render workflows flows runs list --local` is not supported by CLI 2.44.0 (`Error: unknown flag: --local`); local flow-run evidence is carried by the `tasks runs` views, exactly as the quickstart's Step 3 prescribes (`tasks runs show <run-id> --local`, terminal status `"completed"`).
- The StepError fallback path was compiled in and import-verified but not force-triggered — the child task succeeded on its first attempt, so the fallback step did not execute in this run. Reported as untested, per the durability reference's evidence tiers.
- No crash-replay / node-loss recovery test was run; local end-to-end execution only (tier 3 deployed recovery is out of scope for Step 1).

## Re-test locally after edits

```bash
cd ~/workspace/render-workflows-starter-2026-12-15
export PATH="$HOME/.local/bin:$PATH"
render workflows dev -- .venv/bin/python main.py        # terminal 1
render workflows start research_agent --local --input='["render workflows"]' -o json   # terminal 2
RENDER_USE_LOCAL_DEV=true .venv/bin/python client.py "render workflows"                # terminal 2
```
