#!/usr/bin/env python3
"""
splunk_hec_ingest.py — Send ddn0:match NDJSON files to Splunk via HEC

Usage:
    python3 splunk_hec_ingest.py <file.json> [options]

Examples:
    # Basic (uses defaults from config at top of script)
    python3 splunk_hec_ingest.py matches.json

    # Override index/source
    python3 splunk_hec_ingest.py matches.json --index ddn_demo_json --source SWARM

    # Override Splunk host and token
    python3 splunk_hec_ingest.py matches.json --splunk-host splunk.example.com --token YOUR_TOKEN

    # Send a directory of JSON files
    python3 splunk_hec_ingest.py /path/to/folder/ --index ddn_demo_json
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

# ─── Default Configuration ─────────────────────────────────────────────────
# Edit these defaults so you don't need to pass flags every time.
DEFAULTS = {
    "splunk_host": "splunk.example.com",
    "splunk_port": 8088,
    "splunk_ssl":  False,                               # HEC on port 8088 with no SSL
    "token":       "REPLACE_WITH_HEC_TOKEN",  # set via --token or environment before running
    "index":       "ddn_demo_json",
    "source":      "SWARM",
    "sourcetype":  "_json",
    "batch_size":  50,                                  # events per HEC POST
    "my_team":     "Cisco",                             # team tag injected into each event
}
# ───────────────────────────────────────────────────────────────────────────


def parse_ndjson(text: str) -> list:
    """Parse a file containing one or more concatenated JSON objects (NDJSON)."""
    decoder = json.JSONDecoder()
    events = []
    pos = 0
    text = text.strip()
    while pos < len(text):
        # Skip whitespace between objects
        while pos < len(text) and text[pos] in ' \t\n\r':
            pos += 1
        if pos >= len(text):
            break
        try:
            obj, end = decoder.raw_decode(text, pos)
            events.append(obj)
            pos = end
        except json.JSONDecodeError as e:
            print(f"  [warn] JSON parse error at position {pos}: {e}")
            break
    return events


def extract_node(event: dict) -> str:
    """Best-effort extraction of a host/node name from a ddn0:match event."""
    try:
        fields = event.get("ddn0:match", {}).get("matched_fields", {})
        for key in fields:
            node = fields[key].get("node_name") or fields[key].get("host")
            if node:
                return node
    except Exception:
        pass
    return "unknown"


def build_hec_batch(events: list, index: str, source: str, sourcetype: str, my_team: str = "") -> bytes:
    """Build a HEC batch payload — concatenated JSON objects (no commas)."""
    parts = []
    for event in events:
        node = extract_node(event)
        if my_team:
            event = dict(event)
            event["MyTeam"] = my_team
        envelope = {
            "host":       node,
            "source":     source,
            "sourcetype": sourcetype,
            "index":      index,
            "event":      event,
        }
        parts.append(json.dumps(envelope))
    return ('\n'.join(parts)).encode('utf-8')


def send_to_splunk(payload: bytes, hec_url: str, token: str) -> dict:
    """POST a HEC batch payload. Returns the parsed JSON response."""
    req = urllib.request.Request(
        hec_url,
        data=payload,
        headers={
            "Authorization": f"Splunk {token}",
            "Content-Type":  "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', errors='replace')
        return {"error": str(e), "body": body}


def ingest_file(filepath: Path, args) -> tuple[int, int]:
    """Ingest a single JSON file. Returns (sent_count, error_count)."""
    print(f"\n{'─'*60}")
    print(f"File   : {filepath.name}")

    text = filepath.read_text(encoding='utf-8')
    events = parse_ndjson(text)
    if not events:
        print("  [skip] No events parsed.")
        return 0, 0

    print(f"Parsed : {len(events)} events")

    scheme = "https" if args.ssl else "http"
    hec_url = f"{scheme}://{args.splunk_host}:{args.port}/services/collector/event"

    sent = 0
    errors = 0
    batches = [events[i:i+args.batch_size] for i in range(0, len(events), args.batch_size)]

    for i, batch in enumerate(batches, 1):
        payload = build_hec_batch(batch, args.index, args.source, args.sourcetype, args.my_team)
        result = send_to_splunk(payload, hec_url, args.token)

        if result.get("text") == "Success":
            sent += len(batch)
            print(f"  Batch {i}/{len(batches)}: {len(batch)} events sent  [OK]")
        else:
            errors += len(batch)
            print(f"  Batch {i}/{len(batches)}: FAILED — {result}")

    print(f"Result : {sent} sent, {errors} errors")
    return sent, errors


def collect_files(path: Path) -> list[Path]:
    """Return list of .json files from a file or directory path."""
    if path.is_file():
        return [path]
    elif path.is_dir():
        files = sorted(path.glob("*.json"))
        if not files:
            print(f"[warn] No .json files found in {path}")
        return files
    else:
        print(f"[error] Path not found: {path}")
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(
        description="Send ddn0:match NDJSON files to Splunk HEC",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("path",          help="JSON file or directory of JSON files to ingest")
    p.add_argument("--splunk-host", default=DEFAULTS["splunk_host"],  help="Splunk hostname")
    p.add_argument("--port",        default=DEFAULTS["splunk_port"],  type=int, help="HEC port (default: 8088)")
    p.add_argument("--ssl",         action="store_true",              default=DEFAULTS["splunk_ssl"], help="Use HTTPS for HEC")
    p.add_argument("--token",       default=DEFAULTS["token"],        help="HEC token")
    p.add_argument("--index",       default=DEFAULTS["index"],        help="Splunk index (default: ddn_demo_json)")
    p.add_argument("--source",      default=DEFAULTS["source"],       help="event source (default: SWARM)")
    p.add_argument("--sourcetype",  default=DEFAULTS["sourcetype"],   help="sourcetype (default: _json)")
    p.add_argument("--batch-size",  default=DEFAULTS["batch_size"],   type=int, help="events per HEC POST (default: 50)")
    p.add_argument("--my-team",     default=DEFAULTS["my_team"],                help="team name to tag events with MyTeam field (default: Cisco)")
    p.add_argument("--dry-run",     action="store_true",              help="parse files but do not send to Splunk")
    p.add_argument("--stage",       action="store_true",              help="preview event counts and confirm before sending")

    args = p.parse_args()
    files = collect_files(Path(args.path))

    scheme = "https" if args.ssl else "http"
    print(f"Splunk : {scheme}://{args.splunk_host}:{args.port}")
    print(f"Index  : {args.index}  |  Source: {args.source}  |  Sourcetype: {args.sourcetype}")
    print(f"Files  : {len(files)} to process")

    if args.dry_run:
        print("\n[DRY RUN] Parsing only — nothing will be sent.\n")
        for f in files:
            events = parse_ndjson(f.read_text(encoding='utf-8'))
            print(f"  {f.name}: {len(events)} events")
        return

    if args.stage:
        print("\n[STAGE] Analyzing files — nothing sent yet.\n")
        staged = {}  # filepath -> list of parsed events
        col = max(len(f.name) for f in files) + 2
        for f in files:
            events = parse_ndjson(f.read_text(encoding='utf-8'))
            staged[f] = events
            print(f"  {f.name:<{col}} {len(events):>6} event(s)")
        total_staged = sum(len(v) for v in staged.values())
        print(f"\n  {'─'*50}")
        print(f"  Total staged: {total_staged} event(s) across {len(files)} file(s)\n")
        print("  [S] Send to Splunk")
        print("  [D] Discard\n")
        choice = input("  Choice [S/D]: ").strip().upper()
        if choice != 'S':
            print("\nDiscarded — nothing sent.")
            return
        print()
        # Send the already-parsed events so we don't re-read files
        total_sent = total_errors = 0
        scheme = "https" if args.ssl else "http"
        hec_url = f"{scheme}://{args.splunk_host}:{args.port}/services/collector/event"
        for f, events in staged.items():
            print(f"\n{'─'*60}")
            print(f"File   : {f.name}  ({len(events)} events)")
            batches = [events[i:i+args.batch_size] for i in range(0, len(events), args.batch_size)]
            sent = errors = 0
            for i, batch in enumerate(batches, 1):
                payload = build_hec_batch(batch, args.index, args.source, args.sourcetype, args.my_team)
                result = send_to_splunk(payload, hec_url, args.token)
                if result.get("text") == "Success":
                    sent += len(batch)
                    print(f"  Batch {i}/{len(batches)}: {len(batch)} events sent  [OK]")
                else:
                    errors += len(batch)
                    print(f"  Batch {i}/{len(batches)}: FAILED — {result}")
            print(f"Result : {sent} sent, {errors} errors")
            total_sent += sent
            total_errors += errors
        print(f"\n{'='*60}")
        print(f"TOTAL: {total_sent} events sent across {len(files)} file(s), {total_errors} errors")
        if total_errors:
            sys.exit(1)
        return

    total_sent = total_errors = 0
    for f in files:
        sent, errors = ingest_file(f, args)
        total_sent   += sent
        total_errors += errors

    print(f"\n{'='*60}")
    print(f"TOTAL: {total_sent} events sent across {len(files)} file(s), {total_errors} errors")
    if total_errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
