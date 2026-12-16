# Render Workflows Starter — research_agent

A zero-key starter for [Render Workflows](https://render.com/docs/workflows),
built with the Python SDK (`render` 1.15.0) following the official
`render-workflows` onboarding skill.

## What's in it

- `main.py` — the workflow service:
  - **`research_agent`** — a durable **Flow**: a checkpointed `ctx.step`
    (stub search over local data) → a durable `ctx.sleep` (5s) →
    `ctx.invoke` of the child task → a final synthesis `ctx.step`.
    The invoke is wrapped in a catchable `StepError` fallback, and steps
    carry a retry policy.
  - **`summarize_sources`** — a **Task** invoked by the flow, so it runs
    as its own isolated run.
  - No external API keys are needed: the "research" data is a
    deterministic local stub, and the result reports
    `mode: "zero-key-demo"` (it switches to `"model-ready"` if
    `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is ever set).
- `client.py` — a companion SDK client that triggers the flow
  (locally against `render workflows dev`, or against the deployed
  workflow when `RENDER_API_KEY` is set).
- `render.yaml` — a Render Blueprint defining the workflow service
  (`type: workflow`, name `research-agent-starter`).
- `RESULTS.md` — the Step 1 local verification record (versions,
  commands, and the verified end-to-end local run).

## Run it locally

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export PATH="$HOME/.local/bin:$PATH"   # for the Render CLI

render workflows dev -- .venv/bin/python main.py        # terminal 1
render workflows flows list --local -o text             # terminal 2
render workflows tasks list --local -o text
render workflows start research_agent --local --input='["render workflows"]' -o json

# …or via the SDK client:
RENDER_USE_LOCAL_DEV=true .venv/bin/python client.py "render workflows"
```

## Deploy from the Render Dashboard (Blueprint)

1. Push this repo to GitHub (already done:
   `rdw0087-arch/render-workflows-starter`, branch `main`).
2. In the [Render Dashboard](https://dashboard.render.com), click
   **New → Blueprint**.
3. Connect/select the `render-workflows-starter` repository and confirm
   the branch is `main`. Render reads `render.yaml` from the repo root.
4. Review the plan: it should show **one new workflow service** named
   **`research-agent-starter`** (Python, Oregon). Workflow services have
   no service-level plan — you should not be asked to pick one.
5. `RENDER_API_KEY` is declared `sync: false`, so no value lives in this
   repo. If the apply screen asks for it, you can paste a Render API key
   there (Dashboard → Account Settings → API Keys), or leave it for
   later and set it on the service's **Environment** page. It is only
   needed to trigger runs from code (e.g. `client.py`); triggering from
   the Dashboard does not need it.
6. Click **Apply**. Render builds the project, registers the flow and
   task, and the workflow reaches the **ready** state.

## Trigger a run from the Dashboard

1. Open the workflow in the Dashboard (its URL looks like
   `https://dashboard.render.com/wf/<workflow-id>`).
2. On the workflow's **Definitions** page, select the **`research_agent`**
   flow to open its **Runs** page.
3. Click **Run Flow** (top-right).
4. Enter the input as a JSON array with one string — the topic:
   `["render workflows"]` — then click **Run flow**.
5. The run appears at the top of the Runs table. Open it to watch the
   checkpointed steps and the invoked `summarize_sources` child task run.
   A successful deployed run ends with status **`succeeded`** and a
   result like:

   ```json
   [{
     "topic": "render workflows",
     "mode": "zero-key-demo",
     "summary": "Brief for \"render workflows\":\n- [docs] Core concepts for render workflows (render workflows)\n- [benchmarks] Latency and replay profile for render workflows (render workflows)"
   }]
   ```
