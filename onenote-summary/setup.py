"""
Run this once to find your OneNote page ID.
It will print all notebooks → sections → pages so you can copy the right page ID into main.py.
"""

import msal
import requests
import os

TENANT_ID  = "cisco.com"
CLIENT_ID  = "14d82eec-204b-4c2f-b7e8-296a70dab67e"
SCOPES     = ["Notes.Read", "Mail.Send", "User.Read"]
TOKEN_CACHE_FILE = os.path.expanduser("~/.onenote-summary-token-cache.json")


def get_token() -> str:
    cache = msal.SerializableTokenCache()
    if os.path.exists(TOKEN_CACHE_FILE):
        cache.deserialize(open(TOKEN_CACHE_FILE).read())

    app = msal.PublicClientApplication(
        client_id=CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{TENANT_ID}",
        token_cache=cache,
    )

    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result and "access_token" in result:
            return result["access_token"]

    flow = app.initiate_device_flow(scopes=SCOPES)
    print("\n" + "=" * 60)
    print(flow["message"])
    print("=" * 60 + "\n")
    result = app.acquire_token_by_device_flow(flow)

    if cache.has_state_changed:
        with open(TOKEN_CACHE_FILE, "w") as f:
            f.write(cache.serialize())

    return result["access_token"]


def list_all(token: str):
    headers = {"Authorization": f"Bearer {token}"}

    # Notebooks
    nb_resp = requests.get(
        "https://graph.microsoft.com/v1.0/me/onenote/notebooks",
        headers=headers
    ).json()

    for nb in nb_resp.get("value", []):
        print(f"\nNotebook: {nb['displayName']}")

        # Sections
        sec_resp = requests.get(
            f"https://graph.microsoft.com/v1.0/me/onenote/notebooks/{nb['id']}/sections",
            headers=headers
        ).json()

        for sec in sec_resp.get("value", []):
            print(f"  Section: {sec['displayName']}")

            # Pages
            pg_resp = requests.get(
                f"https://graph.microsoft.com/v1.0/me/onenote/sections/{sec['id']}/pages",
                headers=headers
            ).json()

            for pg in pg_resp.get("value", []):
                print(f"    Page: {pg['title']:<40}  ID: {pg['id']}")


if __name__ == "__main__":
    print("Authenticating...")
    token = get_token()
    print("Listing your OneNote notebooks, sections, and pages...\n")
    list_all(token)
    print("\nCopy the page ID you want and set it as ONENOTE_PAGE_ID in main.py")
