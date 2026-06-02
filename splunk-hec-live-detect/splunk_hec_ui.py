#!/usr/bin/env python3
"""
splunk_hec_ui.py — Web UI for ingesting ddn0:match JSON files into Splunk HEC

Usage:
    python3 splunk_hec_ui.py
    # Opens browser automatically at http://localhost:5000

Press Ctrl+C to stop the server.
"""

import json
import os
import socketserver
import ssl
import threading
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

# ─── Defaults (edit these once if your Splunk config changes) ───────────────
DEFAULTS = {
    "splunk_host": "splunk.example.com",
    "splunk_port": 8088,
    "splunk_ssl":  True,
    "token":       "REPLACE_WITH_HEC_TOKEN",  # set in the UI Config tab before sending
    "index":       "ddn_demo_json",
    "source":      "SWARM",
    "sourcetype":  "_json",
    "batch_size":  50,
}
# ─────────────────────────────────────────────────────────────────────────────


# ══════════════════════════════════════════════════════════════════════════════
#  Core ingest logic
# ══════════════════════════════════════════════════════════════════════════════

def parse_ndjson(text: str) -> list:
    decoder = json.JSONDecoder()
    events, pos = [], 0
    text = text.strip()
    while pos < len(text):
        while pos < len(text) and text[pos] in ' \t\n\r':
            pos += 1
        if pos >= len(text):
            break
        try:
            obj, end = decoder.raw_decode(text, pos)
            events.append(obj)
            pos = end
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON parse error at position {pos}: {e}") from e
    return events


def extract_node(event: dict) -> str:
    try:
        fields = event.get("ddn0:match", {}).get("matched_fields", {})
        for key in fields:
            node = fields[key].get("node_name") or fields[key].get("host")
            if node:
                return node
    except Exception:
        pass
    return "unknown"


def ingest_events(events: list, config: dict, log_cb):
    """
    Send events to Splunk HEC in batches.
    log_cb(type, text) is called for each status message.
    Returns (sent, errors).
    """
    use_ssl = config.get("ssl")
    scheme  = "https" if use_ssl else "http"
    hec_url = f"{scheme}://{config['splunk_host']}:{config['splunk_port']}/services/collector/event"
    batch_size = int(config.get("batch_size", 50))
    batches    = [events[i:i+batch_size] for i in range(0, len(events), batch_size)]

    ssl_ctx = None
    if use_ssl:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE

    sent = errors = 0
    for i, batch in enumerate(batches, 1):
        parts = []
        for ev in batch:
            envelope = {
                "host":       extract_node(ev),
                "source":     config["source"],
                "sourcetype": config["sourcetype"],
                "index":      config["index"],
                "event":      ev,
            }
            parts.append(json.dumps(envelope))
        payload = ('\n'.join(parts)).encode('utf-8')

        req = urllib.request.Request(
            hec_url, data=payload,
            headers={
                "Authorization": f"Splunk {config['token']}",
                "Content-Type":  "application/json",
            })
        try:
            with urllib.request.urlopen(req, context=ssl_ctx) as resp:
                result = json.loads(resp.read())
            if result.get("text") == "Success":
                sent += len(batch)
                log_cb("ok", f"Batch {i}/{len(batches)}: {len(batch)} events sent")
            else:
                errors += len(batch)
                log_cb("warn", f"Batch {i}/{len(batches)}: unexpected response — {result}")
        except urllib.error.HTTPError as e:
            errors += len(batch)
            body = e.read().decode('utf-8', errors='replace')
            log_cb("error", f"Batch {i}/{len(batches)}: HTTP {e.code} — {body[:200]}")
        except Exception as e:
            errors += len(batch)
            log_cb("error", f"Batch {i}/{len(batches)}: {e}")

    return sent, errors


# ══════════════════════════════════════════════════════════════════════════════
#  HTML / CSS / JS (embedded)
# ══════════════════════════════════════════════════════════════════════════════

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Splunk HEC Ingest</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: #0d1117;
    color: #c9d1d9;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  header {
    background: #161b22;
    border-bottom: 1px solid #30363d;
    padding: 14px 28px;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  header .logo {
    width: 32px; height: 32px;
    background: #1f6feb;
    border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 16px; color: #fff;
  }
  header h1 { font-size: 18px; font-weight: 600; color: #e6edf3; }
  header .badge {
    margin-left: auto;
    font-size: 12px; color: #8b949e;
    background: #21262d;
    padding: 3px 10px;
    border-radius: 20px;
    border: 1px solid #30363d;
  }

  main {
    flex: 1;
    display: grid;
    grid-template-columns: 380px 1fr;
    gap: 20px;
    padding: 24px 28px;
    max-width: 1400px;
    width: 100%;
    margin: 0 auto;
  }

  .panel {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    overflow: hidden;
  }
  .panel-header {
    padding: 14px 18px;
    border-bottom: 1px solid #30363d;
    font-size: 13px;
    font-weight: 600;
    color: #e6edf3;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .panel-header .icon { font-size: 15px; }
  .panel-body { padding: 18px; }

  /* Drop zone */
  #drop-zone {
    border: 2px dashed #30363d;
    border-radius: 8px;
    padding: 36px 20px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s;
    background: #0d1117;
  }
  #drop-zone:hover, #drop-zone.drag-over {
    border-color: #1f6feb;
    background: #1c2230;
  }
  #drop-zone .dz-icon { font-size: 36px; margin-bottom: 8px; }
  #drop-zone .dz-text { font-size: 14px; color: #8b949e; }
  #drop-zone .dz-sub  { font-size: 12px; color: #484f58; margin-top: 4px; }
  #file-input { display: none; }

  /* File queue */
  #file-queue { margin-top: 14px; }
  .file-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    background: #0d1117;
    border: 1px solid #21262d;
    border-radius: 6px;
    margin-bottom: 6px;
    font-size: 13px;
  }
  .file-item .fi-name { flex: 1; color: #c9d1d9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .file-item .fi-size { color: #484f58; font-size: 11px; white-space: nowrap; }
  .file-item .fi-remove { cursor: pointer; color: #484f58; font-size: 16px; padding: 0 2px; }
  .file-item .fi-remove:hover { color: #f85149; }
  .file-item .fi-status { font-size: 11px; }
  .file-item.status-ok     .fi-status { color: #3fb950; }
  .file-item.status-error  .fi-status { color: #f85149; }
  .file-item.status-active .fi-status { color: #58a6ff; }

  /* Spinner */
  @keyframes spin { to { transform: rotate(360deg); } }
  .spinner {
    display: inline-block;
    width: 12px; height: 12px;
    border: 2px solid #30363d;
    border-top-color: #58a6ff;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: middle;
    margin-right: 4px;
  }

  /* Config */
  .config-section { margin-top: 20px; border-top: 1px solid #21262d; padding-top: 16px; }
  .config-toggle {
    display: flex; align-items: center; gap: 6px; cursor: pointer;
    font-size: 13px; color: #8b949e; user-select: none; margin-bottom: 12px;
  }
  .config-toggle:hover { color: #c9d1d9; }
  #config-fields { display: none; }
  #config-fields.open { display: block; }

  .field-row { margin-bottom: 12px; }
  .field-row label { display: block; font-size: 12px; color: #8b949e; margin-bottom: 4px; font-weight: 500; }
  .field-row input {
    width: 100%; background: #0d1117; border: 1px solid #30363d;
    border-radius: 6px; padding: 7px 10px; font-size: 13px; color: #c9d1d9; outline: none;
  }
  .field-row input:focus { border-color: #1f6feb; }
  .field-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }

  /* SSL toggle */
  .toggle-row { display: flex; align-items: center; gap: 10px; }
  .toggle-switch { position: relative; display: inline-flex; cursor: pointer; flex-shrink: 0; }
  .toggle-switch input[type=checkbox] { position: absolute; opacity: 0; width: 0; height: 0; }
  .toggle-track {
    width: 36px; height: 20px; background: #30363d; border-radius: 10px;
    transition: background 0.2s; position: relative; display: block;
  }
  .toggle-switch input:checked + .toggle-track { background: #1f6feb; }
  .toggle-thumb {
    position: absolute; top: 2px; left: 2px;
    width: 16px; height: 16px; border-radius: 50%; background: #fff;
    transition: transform 0.2s;
  }
  .toggle-switch input:checked + .toggle-track .toggle-thumb { transform: translateX(16px); }
  .toggle-label { font-size: 13px; color: #c9d1d9; }

  /* Action buttons */
  .btn-row { display: flex; gap: 10px; margin-top: 18px; }

  #analyse-btn {
    flex: 1; padding: 11px;
    background: transparent; color: #3fb950;
    border: 1px solid #3fb950; border-radius: 8px;
    font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.2s;
  }
  #analyse-btn:hover:not(:disabled) { background: #1b3a27; }
  #analyse-btn:disabled { color: #484f58; border-color: #30363d; cursor: not-allowed; }

  #ingest-btn {
    flex: 1; padding: 11px;
    background: #1f6feb; color: #fff; border: none; border-radius: 8px;
    font-size: 14px; font-weight: 600; cursor: pointer; transition: background 0.2s;
  }
  #ingest-btn:hover:not(:disabled) { background: #388bfd; }
  #ingest-btn:disabled { background: #21262d; color: #484f58; cursor: not-allowed; }

  .file-item.status-analysed .fi-status { color: #3fb950; }

  /* Right column */
  .right-col { display: flex; flex-direction: column; gap: 16px; }

  /* Log */
  #log {
    background: #0d1117; border: 1px solid #21262d; border-radius: 6px;
    font-family: "SF Mono", "Consolas", monospace; font-size: 12px; line-height: 1.6;
    padding: 14px; height: 380px; overflow-y: auto;
  }
  #log .line { padding: 1px 0; }
  #log .line.ok    { color: #3fb950; }
  #log .line.warn  { color: #d29922; }
  #log .line.error { color: #f85149; }
  #log .line.info  { color: #58a6ff; }
  #log .line.dim   { color: #484f58; }

  /* Summary cards */
  .summary-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
  .stat-card {
    background: #161b22; border: 1px solid #30363d; border-radius: 8px;
    padding: 14px 16px; text-align: center;
  }
  .stat-card .stat-val { font-size: 28px; font-weight: 700; color: #e6edf3; line-height: 1; }
  .stat-card .stat-lbl { font-size: 12px; color: #8b949e; margin-top: 4px; }
  .stat-card.green .stat-val { color: #3fb950; }
  .stat-card.red   .stat-val { color: #f85149; }
  .stat-card.blue  .stat-val { color: #58a6ff; }

  /* Results table */
  #results-wrap { overflow-x: auto; }
  #results-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  #results-table th {
    text-align: left; padding: 8px 12px; border-bottom: 1px solid #30363d;
    color: #8b949e; font-weight: 600; font-size: 12px;
  }
  #results-table td { padding: 8px 12px; border-bottom: 1px solid #21262d; color: #c9d1d9; }
  #results-table tr:last-child td { border-bottom: none; }
  .pill { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; }
  .pill.ok    { background: #1b3a27; color: #3fb950; }
  .pill.error { background: #3d1a1a; color: #f85149; }
  .pill.warn     { background: #2d2005; color: #d29922; }
  .pill.analysed { background: #1b3a27; color: #3fb950; }

  .clear-btn {
    font-size: 12px; color: #484f58; background: none;
    border: none; cursor: pointer; padding: 2px 6px; margin-left: auto;
  }
  .clear-btn:hover { color: #8b949e; }

  /* Preview icon in file list */
  .fi-preview { cursor: pointer; color: #484f58; font-size: 14px; padding: 0 3px; }
  .fi-preview:hover { color: #58a6ff; }

  /* Preview modal */
  .modal-overlay {
    position: fixed; inset: 0; background: rgba(0,0,0,0.75);
    display: flex; align-items: center; justify-content: center;
    z-index: 1000; padding: 20px;
  }
  .modal-box {
    background: #161b22; border: 1px solid #30363d; border-radius: 12px;
    width: 100%; max-width: 900px; max-height: 88vh;
    display: flex; flex-direction: column; overflow: hidden;
  }
  .modal-head {
    display: flex; align-items: center; gap: 8px;
    padding: 13px 18px; border-bottom: 1px solid #30363d;
    font-size: 14px; font-weight: 600; color: #e6edf3;
  }
  .modal-head .modal-close {
    margin-left: auto; background: none; border: none;
    color: #484f58; font-size: 22px; cursor: pointer; line-height: 1; padding: 0 2px;
  }
  .modal-head .modal-close:hover { color: #f85149; }
  .modal-meta {
    padding: 8px 18px; background: #0d1117;
    border-bottom: 1px solid #21262d; font-size: 12px; color: #8b949e;
  }
  .modal-pre {
    flex: 1; overflow-y: auto; margin: 0; padding: 14px 18px;
    font-family: "SF Mono","Consolas",monospace; font-size: 12px;
    line-height: 1.6; color: #c9d1d9; background: #0d1117;
    white-space: pre-wrap; word-break: break-all;
  }
  .modal-filter {
    display: flex; align-items: center; gap: 10px;
    padding: 8px 18px; background: #0d1117; border-bottom: 1px solid #21262d;
  }
  .modal-filter input {
    flex: 1; background: #161b22; border: 1px solid #30363d;
    border-radius: 6px; padding: 6px 10px; font-size: 12px; color: #c9d1d9; outline: none;
  }
  .modal-filter input:focus { border-color: #1f6feb; }
  .modal-filter input::placeholder { color: #484f58; }
  .filter-count { font-size: 12px; white-space: nowrap; }
  .modal-trunc {
    display: flex; align-items: center; justify-content: center;
    padding: 6px 18px; background: #0d1117; border-top: 1px solid #21262d;
    font-size: 11px; color: #484f58;
  }
  .modal-show-all {
    background: none; border: none; color: #58a6ff;
    font-size: 11px; cursor: pointer; padding: 0;
  }
  .modal-show-all:hover { text-decoration: underline; }
  .modal-foot {
    display: flex; justify-content: flex-end; gap: 10px;
    padding: 12px 18px; border-top: 1px solid #30363d;
  }
  .modal-foot button {
    padding: 8px 20px; border-radius: 6px; font-size: 13px;
    font-weight: 600; cursor: pointer;
  }
  .mbtn-close   { background: transparent; border: 1px solid #484f58; color: #8b949e; }
  .mbtn-close:hover { border-color: #8b949e; color: #c9d1d9; }
  .mbtn-ingest  { background: #1f6feb; border: 1px solid #1f6feb; color: #fff; }
  .mbtn-ingest:hover { background: #388bfd; }
</style>
</head>
<body>

<header>
  <div class="logo">S</div>
  <h1>Splunk HEC Ingest</h1>
  <span class="badge">ddn0:match · JSON</span>
</header>

<main>
  <!-- LEFT: file picker + config -->
  <div>
    <div class="panel">
      <div class="panel-header"><span class="icon">📂</span> Files</div>
      <div class="panel-body">

        <div id="drop-zone" onclick="document.getElementById('file-input').click()">
          <div class="dz-icon">⬆️</div>
          <div class="dz-text">Drop JSON files here or click to browse</div>
          <div class="dz-sub">Supports single files, multiple files, or NDJSON</div>
        </div>
        <input type="file" id="file-input" accept=".json" multiple>

        <div id="file-queue"></div>

        <div class="config-section">
          <div class="config-toggle" onclick="toggleConfig()">
            <span id="config-arrow">▶</span>
            <span>Splunk Configuration</span>
          </div>
          <div id="config-fields">
            <div class="field-row">
              <label>Splunk Host</label>
              <input id="cfg-host" type="text">
            </div>
            <div class="field-grid">
              <div class="field-row">
                <label>HEC Port</label>
                <input id="cfg-port" type="number">
              </div>
              <div class="field-row">
                <label>Index</label>
                <input id="cfg-index" type="text">
              </div>
            </div>
            <div class="field-row">
              <label>HEC Token</label>
              <input id="cfg-token" type="text">
            </div>
            <div class="field-grid">
              <div class="field-row">
                <label>Source</label>
                <input id="cfg-source" type="text">
              </div>
              <div class="field-row">
                <label>Sourcetype</label>
                <input id="cfg-sourcetype" type="text">
              </div>
            </div>
            <div class="field-row">
              <label>Batch Size</label>
              <input id="cfg-batch" type="number">
            </div>
            <div class="field-row">
              <label>HEC SSL / Protocol</label>
              <div class="toggle-row">
                <label class="toggle-switch">
                  <input type="checkbox" id="cfg-ssl" onchange="updateSslLabel()">
                  <span class="toggle-track"><span class="toggle-thumb"></span></span>
                </label>
                <span class="toggle-label" id="ssl-label">HTTP (SSL off)</span>
              </div>
            </div>
          </div>
        </div>

        <div class="btn-row">
          <button id="analyse-btn" disabled onclick="startAnalyse()">Analyse File</button>
          <button id="ingest-btn"  disabled onclick="startIngest()">Ingest to Splunk</button>
        </div>
      </div>
    </div>
  </div>

  <!-- RIGHT: stats + log + results -->
  <div class="right-col">
    <div class="summary-row">
      <div class="stat-card blue">
        <div class="stat-val" id="stat-files">0</div>
        <div class="stat-lbl">Files</div>
      </div>
      <div class="stat-card blue">
        <div class="stat-val" id="stat-parsed">0</div>
        <div class="stat-lbl">Events Parsed</div>
      </div>
      <div class="stat-card green">
        <div class="stat-val" id="stat-sent">0</div>
        <div class="stat-lbl">Sent</div>
      </div>
      <div class="stat-card red">
        <div class="stat-val" id="stat-errors">0</div>
        <div class="stat-lbl">Errors</div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <span class="icon">📋</span> Live Log
        <button class="clear-btn" onclick="clearLog()">clear</button>
      </div>
      <div class="panel-body" style="padding:0">
        <div id="log"><div class="line dim">Ready — add files and click Ingest.</div></div>
      </div>
    </div>

    <div class="panel" id="results-wrap">
      <div class="panel-header"><span class="icon">✅</span> Results</div>
      <div class="panel-body" style="padding:0">
        <table id="results-table">
          <thead>
            <tr>
              <th>#</th><th>File</th><th>Parsed</th><th>Sent</th><th>Errors</th><th>Status</th>
            </tr>
          </thead>
          <tbody id="results-body">
            <tr><td colspan="6" style="text-align:center;color:#484f58;padding:20px">No results yet</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</main>

<script>
// ─── State ────────────────────────────────────────────────────────────────
const DEFAULTS = __DEFAULTS__;
let fileQueue = [];
let running   = false;
let totFiles  = 0, totParsed = 0, totSent = 0, totErrors = 0;
let rowCount  = 0;

// ─── Init config fields ──────────────────────────────────────────────────
document.getElementById('cfg-host').value       = DEFAULTS.splunk_host;
document.getElementById('cfg-port').value       = DEFAULTS.splunk_port;
document.getElementById('cfg-token').value      = DEFAULTS.token;
document.getElementById('cfg-index').value      = DEFAULTS.index;
document.getElementById('cfg-source').value     = DEFAULTS.source;
document.getElementById('cfg-sourcetype').value = DEFAULTS.sourcetype;
document.getElementById('cfg-batch').value      = DEFAULTS.batch_size;
document.getElementById('cfg-ssl').checked      = DEFAULTS.splunk_ssl;
updateSslLabel();

function updateSslLabel() {
  const on = document.getElementById('cfg-ssl').checked;
  document.getElementById('ssl-label').textContent = on ? 'HTTPS (SSL on)' : 'HTTP (SSL off)';
}

// ─── Drag & drop ─────────────────────────────────────────────────────────
const dropZone = document.getElementById('drop-zone');
dropZone.addEventListener('dragover',  e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => { e.preventDefault(); dropZone.classList.remove('drag-over'); addFiles([...e.dataTransfer.files]); });
document.getElementById('file-input').addEventListener('change', e => { addFiles([...e.target.files]); e.target.value = ''; });

function addFiles(files) {
  files.filter(f => f.name.endsWith('.json')).forEach(f => {
    if (!fileQueue.find(q => q.name === f.name))
      fileQueue.push({ file: f, name: f.name, size: f.size, status: 'pending', statusText: '' });
  });
  renderQueue();
}

function removeFile(name) {
  fileQueue = fileQueue.filter(f => f.name !== name);
  renderQueue();
}

function renderQueue() {
  const el = document.getElementById('file-queue');
  el.innerHTML = '';
  fileQueue.forEach(f => {
    const icon = { ok: '✅', error: '❌', active: '<span class="spinner"></span>', pending: '📄' }[f.status] || '📄';
    const div = document.createElement('div');
    div.className = `file-item${f.status !== 'pending' ? ' status-' + f.status : ''}`;
    div.innerHTML =
      `<span style="font-size:16px;display:flex;align-items:center">${icon}</span>` +
      `<span class="fi-name" title="${f.name}">${f.name}</span>` +
      `<span class="fi-size">${fmtBytes(f.size)}</span>` +
      `<span class="fi-status">${f.statusText}</span>` +
      `<span class="fi-preview" onclick="previewFile('${f.name}')" title="Preview file contents">👁</span>` +
      (f.status === 'pending' ? `<span class="fi-remove" onclick="removeFile('${f.name}')" title="Remove">×</span>` : '');
    el.appendChild(div);
  });

  const pending  = fileQueue.filter(f => f.status === 'pending');
  const analysed = fileQueue.filter(f => f.status === 'analysed');
  const aBtn = document.getElementById('analyse-btn');
  const iBtn = document.getElementById('ingest-btn');
  if (running) {
    aBtn.disabled = true; aBtn.textContent = 'Analyse File';
    iBtn.disabled = true; iBtn.innerHTML = '<span class="spinner"></span> Working…';
  } else {
    aBtn.disabled = !pending.length;
    aBtn.textContent = pending.length
      ? `Analyse ${pending.length} file${pending.length > 1 ? 's' : ''}`
      : 'Analyse File';
    const sendable = pending.length + analysed.length;
    iBtn.disabled = !sendable;
    iBtn.textContent = sendable
      ? `Ingest to Splunk (${sendable} file${sendable > 1 ? 's' : ''})`
      : 'Ingest to Splunk';
  }

  document.getElementById('stat-files').textContent = fileQueue.length;
}

// ─── Config toggle ────────────────────────────────────────────────────────
function toggleConfig() {
  const el = document.getElementById('config-fields');
  el.classList.toggle('open');
  document.getElementById('config-arrow').textContent = el.classList.contains('open') ? '▼' : '▶';
}

// ─── Analyse ──────────────────────────────────────────────────────────────
async function startAnalyse() {
  const pending = fileQueue.filter(f => f.status === 'pending');
  if (!pending.length || running) return;
  running = true;
  renderQueue();

  for (const entry of pending) {
    entry.status = 'active';
    entry.statusText = 'analysing…';
    renderQueue();
    log('info', `── Analysing ${entry.name}`);

    let text;
    try { text = await entry.file.text(); }
    catch(e) {
      entry.status = 'error'; entry.statusText = 'read error';
      log('error', `  Could not read file: ${e}`);
      renderQueue(); continue;
    }

    let result;
    try {
      const resp = await fetch('/api/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: entry.name, content: text }),
      });
      result = await resp.json();
    } catch(e) {
      entry.status = 'error'; entry.statusText = 'failed';
      log('error', `  ${e}`); renderQueue(); continue;
    }

    const n = result.parsed || 0;
    entry.status      = 'analysed';
    entry.statusText  = `${n} event${n !== 1 ? 's' : ''}`;
    entry.analysedCount = n;
    totParsed += n;
    document.getElementById('stat-parsed').textContent = totParsed;
    log('ok', `  ${entry.name}: ${n} event${n !== 1 ? 's' : ''} — click 👁 to view, then Ingest to Splunk to send`);

    // Add analysed row to results table
    const tbody = document.getElementById('results-body');
    if (tbody.querySelector('td[colspan]')) tbody.innerHTML = '';
    rowCount++;
    const tr = document.createElement('tr');
    tr.id = `row-${entry.name.replace(/\W/g,'_')}`;
    tr.innerHTML =
      `<td>${rowCount}</td>` +
      `<td style="font-family:monospace;font-size:12px">${entry.name}</td>` +
      `<td>${n}</td><td>—</td><td>—</td>` +
      `<td><span class="pill analysed">Analysed</span></td>`;
    tbody.appendChild(tr);

    renderQueue();
  }

  running = false;
  renderQueue();
  log('dim', '── Analysis complete. Review above, then click "Ingest to Splunk" to send.');
}

// ─── Ingest ───────────────────────────────────────────────────────────────
async function startIngest() {
  const pending = fileQueue.filter(f => f.status === 'pending' || f.status === 'analysed');
  if (!pending.length || running) return;
  running = true;
  renderQueue();

  const config = {
    splunk_host: document.getElementById('cfg-host').value.trim(),
    splunk_port: parseInt(document.getElementById('cfg-port').value),
    token:       document.getElementById('cfg-token').value.trim(),
    index:       document.getElementById('cfg-index').value.trim(),
    source:      document.getElementById('cfg-source').value.trim(),
    sourcetype:  document.getElementById('cfg-sourcetype').value.trim(),
    batch_size:  parseInt(document.getElementById('cfg-batch').value),
    ssl:         document.getElementById('cfg-ssl').checked,
  };

  for (const entry of pending) {
    entry.status = 'active';
    entry.statusText = 'reading…';
    renderQueue();
    log('info', `── ${entry.name}`);

    let text;
    try {
      text = await entry.file.text();
    } catch(e) {
      entry.status = 'error';
      entry.statusText = 'read error';
      log('error', `  Could not read file: ${e}`);
      addRow(entry.name, 0, 0, 1);
      renderQueue();
      continue;
    }

    entry.statusText = 'sending…';
    renderQueue();

    let result;
    try {
      const resp = await fetch('/api/ingest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: entry.name, content: text, config }),
      });
      if (!resp.ok) {
        throw new Error(`Server returned HTTP ${resp.status}`);
      }
      result = await resp.json();
    } catch(e) {
      entry.status = 'error';
      entry.statusText = 'request failed';
      log('error', `  ${e}`);
      addRow(entry.name, 0, 0, 1);
      renderQueue();
      continue;
    }

    // Replay server-side log lines
    for (const line of (result.logs || [])) {
      log(line.type, '  ' + line.text);
    }

    entry.status     = result.errors > 0 && result.sent === 0 ? 'error' : 'ok';
    entry.statusText = entry.status === 'ok'
      ? `${result.sent} sent`
      : `${result.errors} error${result.errors !== 1 ? 's' : ''}`;

    // If file was already analysed, parsed count was already reflected in stats
    addRow(entry.name, result.parsed, result.sent, result.errors, !!entry.analysedCount);
    renderQueue();
  }

  running = false;
  renderQueue();
  log('dim', '── Done.');
}

// ─── Log ─────────────────────────────────────────────────────────────────
function log(type, text) {
  const el   = document.getElementById('log');
  const div  = document.createElement('div');
  div.className = 'line ' + type;
  const ts = new Date().toTimeString().slice(0, 8);
  div.textContent = `[${ts}] ${text}`;
  el.appendChild(div);
  el.scrollTop = el.scrollHeight;
}
function clearLog() {
  document.getElementById('log').innerHTML = '<div class="line dim">Log cleared.</div>';
}

// ─── Results table ────────────────────────────────────────────────────────
function addRow(filename, parsed, sent, errors, alreadyCounted) {
  if (!alreadyCounted) totParsed += parsed;
  totSent += sent; totErrors += errors;
  document.getElementById('stat-parsed').textContent = totParsed;
  document.getElementById('stat-sent').textContent   = totSent;
  document.getElementById('stat-errors').textContent = totErrors;

  const tbody = document.getElementById('results-body');
  if (tbody.querySelector('td[colspan]')) tbody.innerHTML = '';

  const pillClass = errors > 0 && sent === 0 ? 'error' : errors > 0 ? 'warn' : 'ok';
  const pillText  = errors > 0 && sent === 0 ? 'Failed' : errors > 0 ? 'Partial' : 'Success';

  // If a row for this file already exists (from Analyse), update it in place
  const existingId = `row-${filename.replace(/\W/g,'_')}`;
  const existing = document.getElementById(existingId);
  if (existing) {
    existing.innerHTML =
      existing.cells[0].outerHTML +
      `<td style="font-family:monospace;font-size:12px">${filename}</td>` +
      `<td>${parsed}</td>` +
      `<td>${sent}</td>` +
      `<td>${errors > 0 ? `<span style="color:#f85149">${errors}</span>` : '0'}</td>` +
      `<td><span class="pill ${pillClass}">${pillText}</span></td>`;
    return;
  }

  rowCount++;
  const tr = document.createElement('tr');
  tr.innerHTML =
    `<td>${rowCount}</td>` +
    `<td style="font-family:monospace;font-size:12px">${filename}</td>` +
    `<td>${parsed}</td>` +
    `<td>${sent}</td>` +
    `<td>${errors > 0 ? `<span style="color:#f85149">${errors}</span>` : '0'}</td>` +
    `<td><span class="pill ${pillClass}">${pillText}</span></td>`;
  tbody.appendChild(tr);
}

// ─── Util ─────────────────────────────────────────────────────────────────
function fmtBytes(b) {
  if (b < 1024)    return b + ' B';
  if (b < 1048576) return (b/1024).toFixed(1) + ' KB';
  return (b/1048576).toFixed(1) + ' MB';
}

// ─── Preview modal ────────────────────────────────────────────────────────
let previewFileName  = null;
let allPreviewEvents = [];
let previewShowAll   = false;
const PREVIEW_LIMIT  = 20;

async function previewFile(name) {
  const entry = fileQueue.find(f => f.name === name);
  if (!entry) return;
  previewFileName  = name;
  previewShowAll   = false;
  allPreviewEvents = [];

  document.getElementById('modal-title').textContent      = name;
  document.getElementById('modal-meta').textContent       = 'Loading…';
  document.getElementById('modal-filter').value           = '';
  document.getElementById('modal-filter-count').textContent = '';
  document.getElementById('modal-pre').textContent        = '';
  document.getElementById('modal-trunc').style.display    = 'none';
  document.getElementById('modal-ingest-btn').style.display =
    (entry.status === 'ok' || entry.status === 'error') ? 'none' : '';
  document.getElementById('preview-modal').style.display  = 'flex';

  let text;
  try { text = await entry.file.text(); }
  catch(e) { document.getElementById('modal-meta').textContent = 'Error reading file: ' + e; return; }

  let result;
  try {
    const resp = await fetch('/api/preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filename: name, content: text }),
    });
    result = await resp.json();
  } catch(e) { document.getElementById('modal-meta').textContent = 'Preview error: ' + e; return; }

  if (result.error) {
    document.getElementById('modal-meta').textContent = `Parse error: ${result.error}`;
    document.getElementById('modal-pre').textContent  = '(no events found)';
    return;
  }

  allPreviewEvents = result.events || [];
  const total = allPreviewEvents.length;
  document.getElementById('modal-meta').textContent =
    `${total} event${total !== 1 ? 's' : ''}  ·  ${fmtBytes(entry.size)}`;

  renderModalEvents();
}

function renderModalEvents() {
  const filter   = document.getElementById('modal-filter').value.trim().toLowerCase();
  const filtered = filter
    ? allPreviewEvents.filter(ev => JSON.stringify(ev).toLowerCase().includes(filter))
    : allPreviewEvents;

  const limit = previewShowAll ? filtered.length : PREVIEW_LIMIT;
  const shown = filtered.slice(0, limit);

  // Filter count badge
  const countEl = document.getElementById('modal-filter-count');
  if (filter) {
    countEl.textContent = `${filtered.length} match${filtered.length !== 1 ? 'es' : ''}`;
    countEl.style.color = filtered.length > 0 ? '#3fb950' : '#f85149';
  } else {
    countEl.textContent = '';
  }

  // Render events
  document.getElementById('modal-pre').textContent = shown.length > 0
    ? shown.map((ev, i) => `// ── event ${i + 1} ──\n${JSON.stringify(ev, null, 2)}`).join('\n\n')
    : (filter ? `No events match "${filter}"` : '(no events found)');

  // Trunc / show-all bar
  const trunc      = document.getElementById('modal-trunc');
  const showAllBtn = document.getElementById('modal-show-all-btn');
  if (filtered.length > PREVIEW_LIMIT) {
    trunc.style.display = 'block';
    showAllBtn.textContent = previewShowAll
      ? `Showing all ${filtered.length} event${filtered.length !== 1 ? 's' : ''} — collapse to ${PREVIEW_LIMIT}`
      : `Showing ${shown.length} of ${filtered.length}${filter ? ' matching' : ''} event${filtered.length !== 1 ? 's' : ''} — Show all`;
  } else if (filter && filtered.length > 0) {
    trunc.style.display = 'block';
    showAllBtn.textContent = `${filtered.length} of ${allPreviewEvents.length} event${allPreviewEvents.length !== 1 ? 's' : ''} match`;
  } else {
    trunc.style.display = 'none';
  }
}

function filterModalEvents() {
  previewShowAll = false;
  renderModalEvents();
}

function toggleShowAll() {
  previewShowAll = !previewShowAll;
  renderModalEvents();
}

function closePreview() {
  document.getElementById('preview-modal').style.display = 'none';
  document.getElementById('modal-filter').value = '';
  previewFileName  = null;
  allPreviewEvents = [];
  previewShowAll   = false;
}

function closePreviewOverlay(e) {
  if (e.target === document.getElementById('preview-modal')) closePreview();
}

function ingestPreviewFile() {
  const name = previewFileName;
  closePreview();
  if (!name) return;
  const idx = fileQueue.findIndex(f => f.name === name);
  if (idx > 0) { const [entry] = fileQueue.splice(idx, 1); fileQueue.unshift(entry); }
  startIngest();
}
</script>

<div id="preview-modal" class="modal-overlay" style="display:none" onclick="closePreviewOverlay(event)">
  <div class="modal-box">
    <div class="modal-head">
      <span>👁</span>
      <span id="modal-title">Preview</span>
      <button class="modal-close" onclick="closePreview()">×</button>
    </div>
    <div class="modal-meta" id="modal-meta"></div>
    <div class="modal-filter">
      <input id="modal-filter" type="text" placeholder="🔍  Filter events — search any field or value…" oninput="filterModalEvents()">
      <span class="filter-count" id="modal-filter-count"></span>
    </div>
    <pre id="modal-pre" class="modal-pre"></pre>
    <div id="modal-trunc" class="modal-trunc" style="display:none">
      <button class="modal-show-all" id="modal-show-all-btn" onclick="toggleShowAll()"></button>
    </div>
    <div class="modal-foot">
      <button class="mbtn-close"  onclick="closePreview()">Close</button>
      <button class="mbtn-ingest" id="modal-ingest-btn" onclick="ingestPreviewFile()">Ingest This File</button>
    </div>
  </div>
</div>
</body>
</html>
"""


# ══════════════════════════════════════════════════════════════════════════════
#  HTTP Server
# ══════════════════════════════════════════════════════════════════════════════

HTML = HTML_TEMPLATE.replace('__DEFAULTS__', json.dumps(DEFAULTS))


class ThreadingHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
    daemon_threads = True


class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass  # suppress per-request access logging

    def do_GET(self):
        if self.path in ('/', '/index.html'):
            body = HTML.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/api/preview':
            length  = int(self.headers.get('Content-Length', 0))
            body    = json.loads(self.rfile.read(length))
            content = body.get('content', '')
            try:
                events = parse_ndjson(content)
                self._json_response({"parsed": len(events), "events": events})
            except ValueError as e:
                self._json_response({"parsed": 0, "events": [], "error": str(e)})
            return

        if self.path != '/api/ingest':
            self.send_error(404)
            return

        length = int(self.headers.get('Content-Length', 0))
        body   = json.loads(self.rfile.read(length))

        filename = body.get('filename', 'unknown')
        content  = body.get('content', '')
        config   = body.get('config', {})

        # Fill missing config keys from server-side DEFAULTS
        config.setdefault('splunk_host', DEFAULTS['splunk_host'])
        config.setdefault('splunk_port', DEFAULTS['splunk_port'])
        config.setdefault('token',       DEFAULTS['token'])
        config.setdefault('index',       DEFAULTS['index'])
        config.setdefault('source',      DEFAULTS['source'])
        config.setdefault('sourcetype',  DEFAULTS['sourcetype'])
        config.setdefault('batch_size',  DEFAULTS['batch_size'])

        logs   = []
        parsed = 0
        sent   = 0
        errors = 0

        def log_cb(msg_type, text):
            logs.append({"type": msg_type, "text": text})

        try:
            events = parse_ndjson(content)
            parsed = len(events)
            log_cb('info', f'Parsed {parsed} events from {filename}')
        except ValueError as e:
            log_cb('error', str(e))
            errors = 1
            self._json_response({"logs": logs, "parsed": 0, "sent": 0, "errors": errors})
            return

        sent, errors = ingest_events(events, config, log_cb)
        status_type = 'ok' if errors == 0 else ('warn' if sent > 0 else 'error')
        log_cb(status_type, f'Complete: {sent} sent, {errors} errors')

        self._json_response({"logs": logs, "parsed": parsed, "sent": sent, "errors": errors})

    def _json_response(self, data: dict):
        body = json.dumps(data).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port   = 8765
    server = ThreadingHTTPServer(('localhost', port), Handler)
    url    = f'http://localhost:{port}'

    print(f'\nSplunk HEC Ingest UI')
    print(f'  URL    : {url}')
    print(f'  Splunk : {DEFAULTS["splunk_host"]}:{DEFAULTS["splunk_port"]}')
    print(f'  Index  : {DEFAULTS["index"]}')
    print(f'\nPress Ctrl+C to stop.\n')

    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')


if __name__ == '__main__':
    main()
