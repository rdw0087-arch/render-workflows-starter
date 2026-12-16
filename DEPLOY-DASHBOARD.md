# Deploy the Render Workflows Starter — Dashboard Steps for Dean

Prepared Dec 15, 2026 (late evening ET). This is the **dashboard Blueprint
route** — no API key needs to pass through Muse or the secure-entry page.
You do everything below inside Render's own Dashboard, signed in as
yourself.

## The repo

- **https://github.com/rdw0087-arch/render-workflows-starter** (public,
  branch `main`)
- It contains the verified Step 1 starter (`main.py`, `client.py`,
  `requirements.txt`), the local verification record (`RESULTS.md`), a
  `README.md`, and the Blueprint file **`render.yaml`** at the repo root.
- The Blueprint defines exactly one service:
  **`research-agent-starter`**, `type: workflow`, Python, region Oregon,
  build `pip install -r requirements.txt`, start `python main.py`.
  Workflow services have **no plan to pick** — task compute is set in
  code, not on the service.

## Steps

1. Go to the [Render Dashboard](https://dashboard.render.com) and sign in
   (you're already signed in on your phone browser from the forgeproof-mcp
   setup — same account).
2. Click **New → Blueprint**.
3. Connect/select the repository **`render-workflows-starter`**
   (under `rdw0087-arch`). If Render asks which branch, it's **`main`**.
   Render reads `render.yaml` from the repo root automatically.
4. Review what it proposes to create. You should see **one new workflow
   service named `research-agent-starter`**. Nothing else — no changes to
   forgeproof-gateway, loudnessproof-tool, or forgeproof-mcp.
5. **The one field you may be asked about:** `RENDER_API_KEY`
   (declared `sync: false`, meaning no value is stored in the repo).
   - You can leave it for later — **triggering runs from the Dashboard
     does not need it.** It's only needed if you later want to trigger
     runs from code (the `client.py` script).
   - If the apply screen insists on a value: create one in the Dashboard
     under **Account Settings → API Keys → New API Key** (minimum
     permissions: *Workflows > Read* and *Run workflow tasks > Run*),
     copy it, and paste it into that field. Render shows the full key
     only once, at creation.
6. Click **Apply** and let it build. A workflow deploy builds the image
   and registers the definitions — it does not run anything yet. Wait
   until the workflow shows as **ready**.

## What you should see

- A new workflow service **`research-agent-starter`** in your workspace.
- Its **Definitions** page lists:
  - **`research_agent`** — a **Flow**
  - **`summarize_sources`** — a **Task**

## Trigger the first run (from the Dashboard)

1. Open the workflow's page. Its address looks like
   **`https://dashboard.render.com/wf/<workflow-id>`** — copy that link
   and send it back to Muse so the run can be inspected and recorded.
2. On the **Definitions** page, click **`research_agent`** to open its
   **Runs** page.
3. Click **Run Flow** (top-right corner).
4. In the input dialog, enter this JSON array (one string — the topic):

   ```json
   ["render workflows"]
   ```

   You can use the dialog's **Format** / **Validate** buttons to check it.
5. Click **Run flow**. The run appears at the top of the Runs table.
6. Open the run: you should see the checkpointed steps
   (`search_docs` → the ~5-second sleep → the invoked
   `summarize_sources` child task run → `synthesize`), and a finished
   run ends with status **`succeeded`** and a result whose `mode` is
   `"zero-key-demo"` and whose summary quotes the two stub sources
   (`[docs] …`, `[benchmarks] …`).

## Copy back to Muse

- The workflow's Dashboard URL (`https://dashboard.render.com/wf/…`) —
  that's the one link needed to inspect the runs together.
- If anything errors during Apply or the first run, a screenshot of the
  error is enough — don't retry repeatedly; the first failed stage is
  what gets diagnosed.

## Notes

- Nothing in this deploy touches the MCP service. `forgeproof-mcp` is a
  separate lane (its custom domain step is still open there).
- The starter is zero-key by design: the "research" data is a local stub.
  Adding a real model key later (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY`
  on the service's Environment page) flips its output mode to
  `"model-ready"` — a separate decision, not part of this deploy.
