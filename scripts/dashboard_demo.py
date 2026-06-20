from __future__ import annotations

import argparse
import csv
import html
import json
import mimetypes
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


DEMO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = DEMO_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from policy_workflow_demo.csv_io import read_csv_rows
from policy_workflow_demo.step_runner import StepRunner


DEFAULT_CONFIG = DEMO_ROOT / "configs" / "workflow_demo.json"

STEP_META = {
    "generate_search_tasks": {
        "stage": "base3",
        "label": "Generate search tasks",
        "description": "Expand input school targets and topic templates into search tasks.",
        "inputs": ["examples/input/schools.csv"],
        "outputs": ["examples/output/search_tasks.csv"],
    },
    "mock_search_candidates": {
        "stage": "base4",
        "label": "Mock search candidates",
        "description": "Create deterministic candidate links for every search task.",
        "inputs": ["examples/output/search_tasks.csv"],
        "outputs": ["examples/output/link_candidates.csv"],
    },
    "filter_candidates": {
        "stage": "base4",
        "label": "Filter candidates",
        "description": "Apply public-safe quality flags, official-domain checks, and deduplication.",
        "inputs": ["examples/output/link_candidates.csv"],
        "outputs": ["examples/output/link_candidates_clean.csv"],
    },
    "build_evidence": {
        "stage": "base5",
        "label": "Build evidence",
        "description": "Promote kept candidate links into policy evidence rows.",
        "inputs": ["examples/output/link_candidates_clean.csv"],
        "outputs": ["examples/output/evidence.csv"],
    },
    "make_extraction_tasks": {
        "stage": "base8",
        "label": "Make metadata tasks",
        "description": "Create compact tasks for policy-year and timeline metadata extraction.",
        "inputs": ["examples/output/evidence.csv"],
        "outputs": ["examples/output/extraction_tasks.csv"],
    },
    "mock_extract_policies": {
        "stage": "base9",
        "label": "Extract policy metadata",
        "description": "Extract policy-year metadata from each evidence text excerpt.",
        "inputs": ["examples/output/extraction_tasks.csv"],
        "outputs": ["examples/output/policy_extractions.csv"],
    },
    "make_final_view": {
        "stage": "base10",
        "label": "Build final view",
        "description": "Create a reviewable CSV view from metadata extraction outputs.",
        "inputs": ["examples/output/policy_extractions.csv"],
        "outputs": ["examples/output/final_policy_view.csv"],
    },
}


class DashboardState:
    def __init__(self, config_path: Path, overwrite: bool) -> None:
        self.config_path = config_path
        self.overwrite = overwrite
        self.runner = StepRunner(root=DEMO_ROOT, config_path=config_path, overwrite=overwrite)
        self.last_log = "Dashboard ready."

    def reload_runner(self) -> None:
        self.runner = StepRunner(root=DEMO_ROOT, config_path=self.config_path, overwrite=self.overwrite)


def make_handler(state: DashboardState):
    class Handler(BaseHTTPRequestHandler):
        server_version = "CollegePolicyWorkflowDemo/1.0"

        def log_message(self, fmt: str, *args: object) -> None:
            return

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                return self.send_html()
            if parsed.path == "/api/state":
                return self.send_json(build_state(state))
            if parsed.path == "/api/preview":
                query = parse_qs(parsed.query)
                rel_path = (query.get("path") or [""])[0]
                return self.send_json(preview_csv(rel_path))
            if parsed.path.startswith("/assets/"):
                return self.send_static(parsed.path.lstrip("/"))
            self.send_error(404, "Not found")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/run-all":
                try:
                    state.reload_runner()
                    state.runner.run()
                    state.last_log = "Full workflow completed."
                    return self.send_json({"ok": True, "message": state.last_log})
                except Exception as exc:
                    state.last_log = f"Run failed: {exc}"
                    return self.send_json({"ok": False, "message": state.last_log}, status=500)
            if parsed.path == "/api/run-step":
                length = int(self.headers.get("Content-Length", "0") or "0")
                body = self.rfile.read(length).decode("utf-8") if length else "{}"
                payload = json.loads(body or "{}")
                step_id = str(payload.get("step_id") or "")
                try:
                    state.reload_runner()
                    summary = state.runner.run_step(step_id)
                    state.runner.write_summary()
                    state.last_log = f"Step completed: {step_id}"
                    return self.send_json({"ok": True, "message": state.last_log, "summary": summary})
                except Exception as exc:
                    state.last_log = f"Step failed: {step_id}: {exc}"
                    return self.send_json({"ok": False, "message": state.last_log}, status=500)
            self.send_error(404, "Not found")

        def send_html(self) -> None:
            body = render_html()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(body.encode("utf-8"))

        def send_static(self, rel_path: str) -> None:
            path = safe_path(rel_path)
            if not path.exists() or not path.is_file():
                self.send_error(404, "Not found")
                return
            data = path.read_bytes()
            content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def send_json(self, payload: dict[str, object], status: int = 200) -> None:
            data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return Handler


def build_state(state: DashboardState) -> dict[str, object]:
    config = state.runner.config
    steps = []
    for step_id in config["steps"]:
        meta = STEP_META[step_id]
        inputs = [file_info(path) for path in meta["inputs"]]
        outputs = [file_info(path) for path in meta["outputs"]]
        blocked = any(not item["exists"] for item in inputs)
        done = all(item["exists"] for item in outputs)
        status = "done" if done else "blocked" if blocked else "ready"
        steps.append(
            {
                "id": step_id,
                "stage": meta["stage"],
                "label": meta["label"],
                "description": meta["description"],
                "inputs": inputs,
                "outputs": outputs,
                "status": status,
                "command": f"python scripts/run_demo.py --config configs/workflow_demo.json --overwrite  # includes {step_id}",
            }
        )
    review_files = sorted(
        [file_info(str(path.relative_to(DEMO_ROOT))) for path in (DEMO_ROOT / "examples" / "output").glob("*.csv")],
        key=lambda item: item["path"],
    )
    return {
        "root": str(DEMO_ROOT),
        "project_name": config.get("project_name", "ai-data-collection-workflow"),
        "steps": steps,
        "review_files": review_files,
        "last_log": state.last_log,
    }


def file_info(rel_path: str) -> dict[str, object]:
    path = safe_path(rel_path)
    exists = path.exists()
    rows = count_csv_rows(path) if exists and path.suffix.lower() == ".csv" else None
    return {
        "path": rel_path.replace("\\", "/"),
        "exists": exists,
        "rows": rows,
        "mtime": path.stat().st_mtime if exists else None,
    }


def safe_path(rel_path: str) -> Path:
    candidate = (DEMO_ROOT / rel_path).resolve()
    if not str(candidate).startswith(str(DEMO_ROOT.resolve())):
        raise ValueError("Path escapes demo root.")
    return candidate


def count_csv_rows(path: Path) -> int:
    try:
        return len(read_csv_rows(path))
    except Exception:
        return 0


def preview_csv(rel_path: str, limit: int = 50) -> dict[str, object]:
    path = safe_path(rel_path)
    if not path.exists() or path.suffix.lower() != ".csv":
        return {"ok": False, "message": "CSV file not found."}
    rows = read_csv_rows(path)
    fields = list(rows[0].keys()) if rows else []
    return {
        "ok": True,
        "path": rel_path.replace("\\", "/"),
        "fields": fields,
        "rows": rows[:limit],
        "total_rows": len(rows),
    }


def render_html() -> str:
    return r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Data Collection Workflow Dashboard</title>
  <style>
    :root { color-scheme: light; --border:#d7e0ea; --text:#0f172a; --muted:#667085; --soft:#f6f8fb; --blue:#145fd7; --green:#17865c; --red:#d92d20; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: Arial, "Microsoft YaHei", sans-serif; color:var(--text); background:#f3f6fa; }
    header { height:50px; display:flex; align-items:center; justify-content:space-between; padding:0 18px; border-bottom:1px solid var(--border); background:#fff; }
    h1 { font-size:18px; margin:0; }
    button, select { border:1px solid #cbd5e1; background:#fff; border-radius:7px; padding:7px 11px; cursor:pointer; font-size:14px; }
    button.primary { background:var(--blue); color:white; border-color:var(--blue); font-weight:700; }
    button:disabled { opacity:.45; cursor:not-allowed; }
    .app { display:grid; grid-template-columns:330px 1fr; gap:14px; padding:14px; height:calc(100vh - 50px); }
    .card { background:#fff; border:1px solid var(--border); border-radius:8px; overflow:hidden; }
    .side { padding:16px; }
    .side h2, .panel h2 { font-size:16px; margin:0 0 12px; }
    .field { margin-bottom:12px; }
    .field label { display:block; font-size:12px; color:#475467; margin-bottom:5px; }
    .field input { width:100%; border:1px solid #cbd5e1; border-radius:6px; padding:8px 9px; font-size:14px; }
    .grid { display:grid; grid-template-rows: 1.35fr .9fr; gap:14px; min-width:0; }
    .panel { min-width:0; }
    .panel-head { display:flex; align-items:center; justify-content:space-between; padding:14px 16px; border-bottom:1px solid var(--border); }
    .workflow { overflow:auto; height:100%; max-height:calc((100vh - 92px) * .58); }
    table { width:100%; border-collapse:collapse; }
    th, td { padding:10px 12px; border-bottom:1px solid var(--border); vertical-align:top; text-align:left; font-size:13px; }
    th { background:#f8fafc; font-size:12px; color:#344054; }
    .badge { display:inline-block; border-radius:999px; padding:3px 9px; font-size:12px; border:1px solid #cbd5e1; }
    .done { color:var(--green); background:#ecfdf3; border-color:#b7e4ca; }
    .ready { color:#175cd3; background:#eff6ff; border-color:#bfdbfe; }
    .blocked { color:var(--red); background:#fff1f3; border-color:#fecdd3; }
    .file { display:grid; grid-template-columns: 1fr auto auto; gap:8px; align-items:center; margin:4px 0; }
    .file-path { word-break:break-all; }
    .exists { color:var(--green); font-weight:700; }
    .missing { color:var(--red); font-weight:700; }
    .command { font-family: Consolas, monospace; background:#f8fafc; border:1px solid #e4e7ec; border-radius:6px; padding:8px; white-space:pre-wrap; max-width:310px; }
    .bottom { display:grid; grid-template-columns: 1fr 1fr; gap:14px; min-height:0; }
    .file-list { overflow:auto; max-height:calc((100vh - 92px) * .36); }
    .preview { overflow:auto; max-height:calc((100vh - 92px) * .36); border-top:1px solid var(--border); }
    .muted { color:var(--muted); }
    .log { padding:12px 16px; border-top:1px solid var(--border); color:#344054; font-size:13px; background:#fbfcfe; }
    @media (max-width: 1000px) { .app { grid-template-columns:1fr; height:auto; } .bottom { grid-template-columns:1fr; } .workflow, .file-list, .preview { max-height:none; } }
  </style>
</head>
<body>
  <header>
    <h1>AI Data Collection Workflow Dashboard</h1>
    <div><span id="root" class="muted"></span> <button onclick="refresh()">Refresh</button> <button class="primary" onclick="runAll()">Run All</button></div>
  </header>
  <main class="app">
    <section class="card side">
      <h2>Run Context</h2>
      <div class="field"><label>Project</label><input id="project" readonly></div>
      <div class="field"><label>Input</label><input value="examples/input/schools.csv" readonly></div>
      <div class="field"><label>Output</label><input value="examples/output" readonly></div>
      <div class="field"><label>Example domain</label><input value="college policy metadata" readonly></div>
      <p class="muted">This dashboard is part of the public demo. It runs locally and does not call search APIs, LLM APIs, or external services.</p>
    </section>
    <section class="grid">
      <section class="card panel">
        <div class="panel-head"><h2>Workflow Steps</h2><span id="step-count" class="muted"></span></div>
        <div class="workflow"><table><thead><tr><th>Stage</th><th>Step</th><th>Input / Output</th><th>Command</th><th>Action</th></tr></thead><tbody id="steps"></tbody></table></div>
      </section>
      <section class="bottom">
        <section class="card panel">
          <div class="panel-head"><h2>Generated CSV Files</h2><span id="file-count" class="muted"></span></div>
          <div class="file-list"><table><thead><tr><th>File</th><th>Rows</th><th>Action</th></tr></thead><tbody id="files"></tbody></table></div>
        </section>
        <section class="card panel">
          <div class="panel-head"><h2>Run Log / CSV Preview</h2><select id="preview-select" onchange="previewSelected()"></select></div>
          <div id="preview" class="preview"><p class="muted" style="padding:16px">Select a CSV file to preview.</p></div>
          <div id="log" class="log">Dashboard ready.</div>
        </section>
      </section>
    </section>
  </main>
  <script>
    let state = null;
    async function refresh() {
      state = await (await fetch('/api/state')).json();
      document.getElementById('root').textContent = state.root;
      document.getElementById('project').value = state.project_name;
      document.getElementById('step-count').textContent = `${state.steps.length} steps`;
      document.getElementById('file-count').textContent = `${state.review_files.length} CSV`;
      document.getElementById('log').textContent = state.last_log;
      renderSteps();
      renderFiles();
    }
    function renderSteps() {
      const tbody = document.getElementById('steps');
      tbody.innerHTML = state.steps.map(step => `
        <tr>
          <td><div>${step.stage}</div><span class="badge ${step.status}">${step.status}</span></td>
          <td><strong>${step.label}</strong><br><span class="muted">${step.description}</span></td>
          <td>${renderFileGroup('Input', step.inputs)}${renderFileGroup('Output', step.outputs)}</td>
          <td><div class="command">${escapeHtml(step.command)}</div></td>
          <td><button class="primary" onclick="runStep('${step.id}')" ${step.status === 'blocked' ? 'disabled' : ''}>Run</button></td>
        </tr>`).join('');
    }
    function renderFileGroup(label, files) {
      return `<div class="muted">${label}</div>` + files.map(file => `
        <div class="file"><span class="file-path">${file.path}</span><span class="${file.exists ? 'exists' : 'missing'}">${file.exists ? 'has' : 'missing'}${file.rows !== null ? ` ${file.rows} rows` : ''}</span>${file.exists ? `<button onclick="preview('${file.path}')">Preview</button>` : ''}</div>`).join('');
    }
    function renderFiles() {
      const tbody = document.getElementById('files');
      tbody.innerHTML = state.review_files.map(file => `
        <tr><td>${file.path}</td><td>${file.rows ?? ''}</td><td><button onclick="preview('${file.path}')">Preview</button></td></tr>`).join('');
      const select = document.getElementById('preview-select');
      select.innerHTML = '<option value="">Select CSV</option>' + state.review_files.map(file => `<option value="${file.path}">${file.path}</option>`).join('');
    }
    async function runAll() {
      setLog('Running full workflow...');
      const res = await fetch('/api/run-all', {method:'POST'});
      const data = await res.json();
      setLog(data.message);
      await refresh();
    }
    async function runStep(stepId) {
      setLog(`Running ${stepId}...`);
      const res = await fetch('/api/run-step', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({step_id: stepId})});
      const data = await res.json();
      setLog(data.message);
      await refresh();
    }
    async function preview(path) {
      document.getElementById('preview-select').value = path;
      const data = await (await fetch('/api/preview?path=' + encodeURIComponent(path))).json();
      if (!data.ok) { document.getElementById('preview').innerHTML = `<p class="muted" style="padding:16px">${data.message}</p>`; return; }
      const head = data.fields.map(f => `<th>${escapeHtml(f)}</th>`).join('');
      const rows = data.rows.map(row => `<tr>${data.fields.map(f => `<td>${escapeHtml(String(row[f] ?? '')).slice(0, 260)}</td>`).join('')}</tr>`).join('');
      document.getElementById('preview').innerHTML = `<table><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table>`;
      setLog(`Previewing ${data.path}: ${data.total_rows} rows.`);
    }
    function previewSelected() { const value = document.getElementById('preview-select').value; if (value) preview(value); }
    function setLog(text) { document.getElementById('log').textContent = text; }
    function escapeHtml(value) { return value.replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch])); }
    refresh();
  </script>
</body>
</html>"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local dashboard for the public demo workflow.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--overwrite", action="store_true", default=True)
    parser.add_argument("--open", action="store_true", help="Open the dashboard in the default browser.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = (DEMO_ROOT / config_path).resolve()
    state = DashboardState(config_path=config_path, overwrite=args.overwrite)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(state))
    url = f"http://{args.host}:{args.port}"
    print(f"Dashboard running at {url}")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")


if __name__ == "__main__":
    main()
