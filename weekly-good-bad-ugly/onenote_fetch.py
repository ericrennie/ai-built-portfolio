"""Microsoft Graph OneNote fetcher for the weekly Good/Bad/Ugly report.

- Device code auth (delegated) using the public Microsoft Graph PowerShell
  client ID (multi-tenant public client, no registration required).
- Refresh token cached to ~/.config/weekly_gbu_token.json (chmod 600).
- Resolves a OneNote section by displayName, caches the section ID.
- Pulls pages created within [monday, friday], returns concatenated plain text.

No external dependencies — uses urllib only.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# Microsoft Graph PowerShell — well-known multi-tenant public client.
# https://learn.microsoft.com/graph/powershell/app-only?tabs=azure-portal#delegated-access
DEFAULT_CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"
DEFAULT_TENANT = "organizations"
DEFAULT_SCOPES = "Notes.Read offline_access"
DEFAULT_SECTION_NAME = "TME Team Space Check In"

TOKEN_CACHE_PATH = Path(
    os.environ.get("GBU_TOKEN_CACHE", str(Path.home() / ".config" / "weekly_gbu_token.json"))
)
SECTION_CACHE_PATH = Path(
    os.environ.get("GBU_SECTION_CACHE", str(Path.home() / ".config" / "weekly_gbu_section.json"))
)

GRAPH = "https://graph.microsoft.com/v1.0"


# ---------- low-level HTTP ----------

def _http(method: str, url: str, *, headers: dict | None = None,
          data: bytes | None = None, timeout: int = 60) -> tuple[int, dict, str]:
    req = urllib.request.Request(url, method=method, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return e.code, dict(e.headers or {}), body


def _form(payload: dict) -> bytes:
    return urllib.parse.urlencode(payload).encode("utf-8")


# ---------- token cache ----------

def _load_token_cache() -> dict:
    if TOKEN_CACHE_PATH.exists():
        try:
            return json.loads(TOKEN_CACHE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _save_token_cache(cache: dict) -> None:
    TOKEN_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    try:
        TOKEN_CACHE_PATH.chmod(0o600)
    except OSError:
        pass


# ---------- auth ----------

class AuthError(RuntimeError):
    pass


def _token_endpoint(tenant: str) -> str:
    return f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"


def _devicecode_endpoint(tenant: str) -> str:
    return f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/devicecode"


def _refresh_access_token(refresh_token: str, client_id: str, tenant: str, scopes: str) -> dict:
    code, _, body = _http(
        "POST",
        _token_endpoint(tenant),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data=_form({
            "client_id": client_id,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "scope": scopes,
        }),
    )
    if code != 200:
        raise AuthError(f"Refresh failed ({code}): {body}")
    return json.loads(body)


def _device_code_flow(client_id: str, tenant: str, scopes: str) -> dict:
    code, _, body = _http(
        "POST",
        _devicecode_endpoint(tenant),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data=_form({"client_id": client_id, "scope": scopes}),
    )
    if code != 200:
        raise AuthError(f"Device code init failed ({code}): {body}")
    dc = json.loads(body)
    print("\n" + "=" * 60, file=sys.stderr)
    print(dc.get("message", "Complete sign-in in your browser."), file=sys.stderr)
    print("=" * 60 + "\n", file=sys.stderr)

    interval = int(dc.get("interval", 5))
    expires_in = int(dc.get("expires_in", 900))
    deadline = time.time() + expires_in

    while time.time() < deadline:
        time.sleep(interval)
        code, _, body = _http(
            "POST",
            _token_endpoint(tenant),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data=_form({
                "client_id": client_id,
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                "device_code": dc["device_code"],
            }),
        )
        if code == 200:
            return json.loads(body)
        try:
            err = json.loads(body).get("error")
        except json.JSONDecodeError:
            err = None
        if err in ("authorization_pending", "slow_down"):
            if err == "slow_down":
                interval += 5
            continue
        raise AuthError(f"Device code auth failed ({code}): {body}")

    raise AuthError("Device code expired before user completed sign-in.")


def get_access_token(*, interactive_ok: bool = True) -> str:
    client_id = os.environ.get("GRAPH_CLIENT_ID", DEFAULT_CLIENT_ID)
    tenant = os.environ.get("GRAPH_TENANT", DEFAULT_TENANT)
    scopes = os.environ.get("GRAPH_SCOPES", DEFAULT_SCOPES)

    cache = _load_token_cache()
    now = int(time.time())

    if cache.get("access_token") and cache.get("expires_at", 0) - 60 > now:
        return cache["access_token"]

    if cache.get("refresh_token"):
        try:
            tok = _refresh_access_token(cache["refresh_token"], client_id, tenant, scopes)
            cache["access_token"] = tok["access_token"]
            cache["refresh_token"] = tok.get("refresh_token", cache["refresh_token"])
            cache["expires_at"] = now + int(tok.get("expires_in", 3600))
            _save_token_cache(cache)
            return cache["access_token"]
        except AuthError as e:
            print(f"Refresh failed, falling through to device code: {e}", file=sys.stderr)

    if not interactive_ok:
        raise AuthError("No valid token and interactive auth disabled.")

    tok = _device_code_flow(client_id, tenant, scopes)
    cache = {
        "access_token": tok["access_token"],
        "refresh_token": tok.get("refresh_token", ""),
        "expires_at": now + int(tok.get("expires_in", 3600)),
        "client_id": client_id,
        "tenant": tenant,
    }
    _save_token_cache(cache)
    return cache["access_token"]


# ---------- Graph calls ----------

def _graph_get(path_or_url: str, token: str) -> dict:
    url = path_or_url if path_or_url.startswith("http") else f"{GRAPH}{path_or_url}"
    code, _, body = _http("GET", url, headers={"Authorization": f"Bearer {token}"})
    if code != 200:
        raise RuntimeError(f"GET {url} -> {code}: {body[:500]}")
    return json.loads(body)


def _graph_get_text(path_or_url: str, token: str) -> str:
    url = path_or_url if path_or_url.startswith("http") else f"{GRAPH}{path_or_url}"
    code, _, body = _http("GET", url, headers={"Authorization": f"Bearer {token}"})
    if code != 200:
        raise RuntimeError(f"GET {url} -> {code}: {body[:500]}")
    return body


def resolve_section_id(token: str, section_name: str) -> str:
    cache: dict = {}
    if SECTION_CACHE_PATH.exists():
        try:
            cache = json.loads(SECTION_CACHE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            cache = {}
    if cache.get("name") == section_name and cache.get("id"):
        return cache["id"]

    filt = urllib.parse.quote(f"displayName eq '{section_name}'")
    data = _graph_get(f"/me/onenote/sections?$filter={filt}&$top=10", token)
    values = data.get("value", [])
    if not values:
        # Fallback: list all and substring match (handles odd whitespace).
        all_sections = _graph_get("/me/onenote/sections?$top=200", token).get("value", [])
        values = [s for s in all_sections if section_name.lower() in (s.get("displayName") or "").lower()]
    if not values:
        raise RuntimeError(f"OneNote section '{section_name}' not found.")
    section_id = values[0]["id"]
    SECTION_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    SECTION_CACHE_PATH.write_text(json.dumps({"name": section_name, "id": section_id}, indent=2), encoding="utf-8")
    return section_id


def list_pages_in_range(token: str, section_id: str, start: date, end: date) -> list[dict]:
    """Return pages whose lastModifiedDateTime falls in [start, end] inclusive (UTC date)."""
    start_dt = datetime(start.year, start.month, start.day, tzinfo=timezone.utc)
    end_dt = datetime(end.year, end.month, end.day, 23, 59, 59, tzinfo=timezone.utc)
    start_iso = start_dt.isoformat().replace("+00:00", "Z")
    end_iso = end_dt.isoformat().replace("+00:00", "Z")

    filt = urllib.parse.quote(
        f"lastModifiedDateTime ge {start_iso} and lastModifiedDateTime le {end_iso}"
    )
    url = f"/me/onenote/sections/{section_id}/pages?$filter={filt}&$top=50&$orderby=lastModifiedDateTime asc"
    pages: list[dict] = []
    while url:
        data = _graph_get(url, token)
        pages.extend(data.get("value", []))
        url = data.get("@odata.nextLink")
    return pages


_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"[ \t]+")
_BLANK_RE = re.compile(r"\n{3,}")


def html_to_text(content: str) -> str:
    # Drop script/style blocks entirely.
    content = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", content,
                     flags=re.IGNORECASE | re.DOTALL)
    # Insert newlines at block boundaries before stripping tags.
    content = re.sub(r"</(p|div|li|h[1-6]|tr|br|hr)\s*>", "\n", content, flags=re.IGNORECASE)
    content = re.sub(r"<br\s*/?>", "\n", content, flags=re.IGNORECASE)
    content = re.sub(r"<li[^>]*>", "- ", content, flags=re.IGNORECASE)
    text = _TAG_RE.sub("", content)
    text = html.unescape(text)
    text = _WS_RE.sub(" ", text)
    text = _BLANK_RE.sub("\n\n", text)
    return text.strip()


def fetch_week_notes(monday: date, friday: date, *,
                     section_name: str | None = None,
                     interactive_ok: bool = True) -> str:
    section_name = section_name or os.environ.get("GBU_ONENOTE_SECTION", DEFAULT_SECTION_NAME)
    token = get_access_token(interactive_ok=interactive_ok)
    section_id = resolve_section_id(token, section_name)
    pages = list_pages_in_range(token, section_id, monday, friday)
    if not pages:
        return ""

    chunks: list[str] = []
    for p in pages:
        title = p.get("title") or "(untitled)"
        when = p.get("lastModifiedDateTime") or p.get("createdDateTime") or ""
        try:
            content_html = _graph_get_text(f"/me/onenote/pages/{p['id']}/content", token)
        except RuntimeError as e:
            print(f"Skipping page '{title}': {e}", file=sys.stderr)
            continue
        chunks.append(f"## {title}  ({when})\n\n{html_to_text(content_html)}")
    return "\n\n---\n\n".join(chunks).strip()


# ---------- CLI for manual testing / first-time auth ----------

def _main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="OneNote Graph fetcher (test harness)")
    ap.add_argument("--login", action="store_true", help="Run device code flow and cache token")
    ap.add_argument("--section", default=None, help="Override section displayName")
    ap.add_argument("--week-of", default=None,
                    help="ISO date inside the desired week (default: today)")
    args = ap.parse_args()

    if args.login:
        token = get_access_token(interactive_ok=True)
        print(f"OK. Token cached at {TOKEN_CACHE_PATH} (len={len(token)})")
        return 0

    anchor = date.fromisoformat(args.week_of) if args.week_of else date.today()
    monday = anchor - timedelta(days=anchor.weekday())
    friday = monday + timedelta(days=4)
    print(f"# Notes for {monday} to {friday}\n", file=sys.stderr)
    out = fetch_week_notes(monday, friday, section_name=args.section)
    if not out:
        print("(no pages in range)", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(_main())
