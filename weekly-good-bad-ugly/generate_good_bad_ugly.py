#!/usr/bin/env python3
"""Weekly Good/Bad/Ugly report generator.

Reads OneNote-exported notes from weekly_report_input.md, filters to the
current week (Mon-Fri), sends to Anthropic Claude for synthesis into the
Good / Bad / Ugly format, and emails the result via SMTP.

All credentials come from environment variables. Nothing is hardcoded.

Required env vars:
  ANTHROPIC_API_KEY
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
  SMTP_FROM (optional, defaults to SMTP_USER)

Optional env vars:
  GBU_INPUT_FILE   (default: weekly_report_input.md in script dir)
  GBU_TO_EMAIL     (default: user@example.com)
  GBU_MODEL        (default: claude-sonnet-4-5)
  GBU_ARCHIVE_DIR  (default: script dir; archived markdown copy of output)
"""
from __future__ import annotations

import json
import os
import smtplib
import ssl
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
try:
    import onenote_fetch
except Exception as _e:  # pragma: no cover - optional dependency on auth state
    onenote_fetch = None  # type: ignore[assignment]
    _onenote_import_error = _e
else:
    _onenote_import_error = None

DEFAULT_INPUT = SCRIPT_DIR / "weekly_report_input.md"
DEFAULT_TO = "user@example.com"
DEFAULT_MODEL = "claude-sonnet-4-5"

EXAMPLE = """The Good — Product webinar delivered with view stats; dashboard rebuilt; background-process noise fix inbound from upstream engineering; lab investigation unblocked by rebuilding the test device; quick integration win for partner team; two design reviews picked up.
The Bad — Template still won't deploy on target platform; virtual install in shared lab still stuck pending upstream owner; deck due next week but you're on PTO; workload concentration into conference week.
The Ugly — <CUSTOMER>: bearer-token-style URL pattern escalated as a multi-million-dollar deal risk, with the security rationale spelled out (recommend managed identity / RBAC instead)."""


def week_bounds(today: date | None = None) -> tuple[date, date]:
    """Return (Monday, Friday) of the current week."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    friday = monday + timedelta(days=4)
    return monday, friday


def filter_to_current_week(text: str, monday: date, friday: date) -> str:
    """Heuristic filter: keep lines whose nearest preceding date header falls
    within [monday, friday]. If no date headers are found, return the full
    text and let the LLM handle date filtering.
    """
    import re

    date_patterns = [
        re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"),
        re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b"),
        re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{1,2}),?\s+(\d{4})\b", re.I),
    ]
    months = {m: i for i, m in enumerate(
        ["jan", "feb", "mar", "apr", "may", "jun",
         "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}

    def parse_date(line: str) -> date | None:
        for pat in date_patterns:
            m = pat.search(line)
            if not m:
                continue
            try:
                g = m.groups()
                if pat is date_patterns[0]:
                    return date(int(g[0]), int(g[1]), int(g[2]))
                if pat is date_patterns[1]:
                    mo, da, yr = int(g[0]), int(g[1]), int(g[2])
                    if yr < 100:
                        yr += 2000
                    return date(yr, mo, da)
                if pat is date_patterns[2]:
                    return date(int(g[2]), months[g[0][:3].lower()], int(g[1]))
            except (ValueError, KeyError):
                continue
        return None

    lines = text.splitlines()
    kept: list[str] = []
    current_in_range: bool | None = None
    found_any_date = False

    for line in lines:
        d = parse_date(line)
        if d is not None:
            found_any_date = True
            current_in_range = monday <= d <= friday
        if current_in_range:
            kept.append(line)

    if not found_any_date:
        return text
    return "\n".join(kept).strip() or text


def call_claude(notes: str, monday: date, friday: date, api_key: str, model: str) -> str:
    prompt = f"""You are summarizing a Cisco TME engineer's weekly check-in notes into a "Good / Bad / Ugly" weekly report.

Date range for this report: {monday.isoformat()} (Monday) through {friday.isoformat()} (Friday). Only summarize items from this week.

Output format — produce EXACTLY three single-paragraph lines, no preamble, no headers, no bullets:
The Good — <semicolon-separated wins from this week>
The Bad — <semicolon-separated blockers / friction / overload from this week>
The Ugly — <one or two acute escalations or deal-risk items; include $$ impact and technical rationale where present>

Style: terse, dense, name customers and people, keep technical specifics. Match the tone of this example exactly:

{EXAMPLE}

Here are the raw notes for the week:

---
{notes}
---

Produce the report now."""

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        method="POST",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        data=json.dumps({
            "model": model,
            "max_tokens": 1500,
            "messages": [{"role": "user", "content": prompt}],
        }).encode("utf-8"),
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Anthropic API error {e.code}: {body}") from e

    parts = payload.get("content", [])
    text = "".join(p.get("text", "") for p in parts if p.get("type") == "text").strip()
    if not text:
        raise RuntimeError(f"Empty response from Claude: {payload!r}")
    return text


def send_email(subject: str, body: str, to_addr: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ["SMTP_PORT"])
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]
    sender = os.environ.get("SMTP_FROM", user)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_addr
    msg.set_content(body)

    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ctx, timeout=30) as s:
            s.login(user, password)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=30) as s:
            s.ehlo()
            s.starttls(context=ctx)
            s.ehlo()
            s.login(user, password)
            s.send_message(msg)


def iso_week_label(d: date) -> str:
    year, week, _ = d.isocalendar()
    return f"W{week:02d}_{d.strftime('%-d%b%Y')}"


def main() -> int:
    input_file = Path(os.environ.get("GBU_INPUT_FILE", DEFAULT_INPUT))
    to_addr = os.environ.get("GBU_TO_EMAIL", DEFAULT_TO)
    model = os.environ.get("GBU_MODEL", DEFAULT_MODEL)
    archive_dir = Path(os.environ.get("GBU_ARCHIVE_DIR", SCRIPT_DIR))

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY not set", file=sys.stderr)
        return 2

    if not input_file.exists():
        print(f"Input file not found: {input_file} (will rely on OneNote only)", file=sys.stderr)
        raw = ""
    else:
        raw = input_file.read_text(encoding="utf-8")
    monday, friday = week_bounds()

    notes_source = "onenote"
    notes = ""
    if os.environ.get("GBU_DISABLE_ONENOTE") != "1" and onenote_fetch is not None:
        try:
            # Non-interactive in scheduled runs: only succeeds if a cached
            # refresh token exists. Run `python3 onenote_fetch.py --login` once.
            interactive = os.environ.get("GBU_ALLOW_INTERACTIVE") == "1"
            notes = onenote_fetch.fetch_week_notes(
                monday, friday, interactive_ok=interactive
            )
        except Exception as e:
            print(f"OneNote fetch failed, falling back to input file: {e}", file=sys.stderr)
            notes = ""
    elif _onenote_import_error is not None:
        print(f"OneNote module unavailable: {_onenote_import_error}", file=sys.stderr)

    if not notes.strip():
        notes_source = "file"
        if not raw.strip():
            print(f"No OneNote data and input file is empty: {input_file}", file=sys.stderr)
            return 2
        notes = filter_to_current_week(raw, monday, friday)

    print(f"Notes source: {notes_source} ({len(notes)} chars)", file=sys.stderr)

    report = call_claude(notes, monday, friday, api_key, model)

    label = iso_week_label(friday)
    archive_path = archive_dir / f"Good_Bad_Ugly_{label}.md"
    archive_path.write_text(report + "\n", encoding="utf-8")

    subject = f"Good/Bad/Ugly — week of {monday.isoformat()}"
    body = (
        f"Week of {monday.isoformat()} to {friday.isoformat()}\n\n"
        f"{report}\n\n"
        f"(Archived locally to {archive_path})\n"
        f"(Generated {datetime.now().isoformat(timespec='seconds')})\n"
    )
    send_email(subject, body, to_addr)
    print(f"Sent report to {to_addr}; archived to {archive_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
