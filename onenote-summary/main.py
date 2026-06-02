"""
Weekly OneNote Summary Agent
- Reads the currently open OneNote page via AppleScript + clipboard
- Summarizes with Claude (AWS Bedrock)
- Sends email via Outlook (already authenticated on your Mac)

Prerequisites:
  System Settings → Privacy & Security → Accessibility → add Terminal (toggle ON)
"""

import json
import os
import subprocess
import tempfile
import boto3
from datetime import datetime

# ── Configuration ─────────────────────────────────────────────────────────────

RECIPIENT_EMAIL = "user@example.com"
AWS_REGION      = "us-east-1"
CLAUDE_MODEL    = "us.anthropic.claude-opus-4-6-v1"

# ── OneNote reader (AppleScript + clipboard) ───────────────────────────────────

def get_onenote_page() -> tuple[str, str]:
    """
    Brings OneNote to the front, selects all text on the current page,
    copies it, and returns (page_title, page_text).

    Make sure OneNote is open to the page you want before the cron runs.
    """
    read_script = """
        tell application "Microsoft OneNote"
            activate
        end tell

        delay 1.0

        tell application "System Events"
            tell process "Microsoft OneNote"
                keystroke "a" using command down
                delay 0.5
                keystroke "c" using command down
                delay 0.5
            end tell
        end tell

        return (the clipboard as text)
    """

    title_script = """
        tell application "System Events"
            tell process "Microsoft OneNote"
                return name of front window
            end tell
        end tell
    """

    result = subprocess.run(
        ["osascript", "-e", read_script],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"AppleScript failed — did you grant Accessibility access to Terminal?\n{result.stderr}"
        )

    content = result.stdout.strip()
    if not content:
        raise RuntimeError("OneNote page appears to be empty or nothing was copied.")

    title_result = subprocess.run(
        ["osascript", "-e", title_script],
        capture_output=True, text=True
    )
    title = title_result.stdout.strip() if title_result.returncode == 0 else "Weekly Notes"
    # Window title is usually "Page Name - Section - Notebook"
    title = title.split(" - ")[0].strip() if " - " in title else title

    return title, content


# ── Claude summarizer (AWS Bedrock) ───────────────────────────────────────────

def summarize_with_claude(page_text: str, page_title: str) -> str:
    client = boto3.client("bedrock-runtime", region_name=AWS_REGION)

    prompt = f"""You are a sharp executive assistant. Summarize the following weekly notes into exactly three sections.

Use this format:

## The Good
- <bullet points: wins, progress, positive outcomes>

## The Bad
- <bullet points: challenges, blockers, things needing attention>

## The Ugly
- <bullet points: critical issues, failures, things that went wrong>

Be concise, direct, and actionable. If a section has nothing to report, write "Nothing notable this week."

Weekly notes titled "{page_title}":
---
{page_text}
---"""

    response = client.invoke_model(
        modelId=CLAUDE_MODEL,
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }),
    )
    body = json.loads(response["body"].read())
    return body["content"][0]["text"]


# ── Email via Outlook (AppleScript) ───────────────────────────────────────────

def send_via_outlook(subject: str, body_text: str):
    """Send email using the already-authenticated Outlook app on this Mac."""

    # Write body to a temp file to safely handle quotes and newlines
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write(body_text)
        tmp_path = f.name

    # AppleScript reads body from file to avoid escaping issues
    script = f"""
        set bodyPath to "{tmp_path}"
        set bodyFile to open for access POSIX file bodyPath
        set bodyText to read bodyFile
        close access bodyFile

        tell application "Microsoft Outlook"
            activate
            set newMsg to make new outgoing message with properties ¬
                {{subject:"{subject}"}}
            set content of newMsg to bodyText
            make new to recipient at newMsg with properties ¬
                {{email address:{{address:"{RECIPIENT_EMAIL}"}}}}
            send newMsg
        end tell
    """

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True
    )

    os.unlink(tmp_path)

    if result.returncode != 0:
        raise RuntimeError(f"Outlook send failed:\n{result.stderr}")

    print(f"Email sent to {RECIPIENT_EMAIL}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("Reading OneNote page...")
    page_title, page_text = get_onenote_page()
    print(f"Page: '{page_title}' ({len(page_text)} characters)")

    print("Summarizing with Claude...")
    summary = summarize_with_claude(page_text, page_title)

    print("\n--- Summary Preview ---")
    print(summary)
    print("-----------------------\n")

    week_str = datetime.now().strftime("%b %d, %Y")
    subject  = f"Weekly Summary — Good, Bad & Ugly ({week_str})"
    send_via_outlook(subject, summary)


if __name__ == "__main__":
    main()
