"""SNA (Secure Network Analytics / Stealthwatch) REST API client.

Wraps token-based auth against the SMC (Stealthwatch Management Console).
Tested target: SMC 7.4+ / SNA 7.5+ REST API.
"""
from __future__ import annotations

import os
import ssl
from contextlib import asynccontextmanager
from typing import Any

import httpx


class SNAError(RuntimeError):
    pass


class SNAClient:
    """Async client for the SNA / Stealthwatch SMC REST API.

    Auth flow (SMC 7.4+):
      POST /token/v2/authenticate  {username, password}  -> XSRF token + cookie
      Subsequent requests include the XSRF header and the session cookie.
    """

    def __init__(
        self,
        smc_host: str,
        username: str,
        password: str,
        *,
        verify_tls: bool = True,
        timeout: float = 30.0,
    ) -> None:
        if not smc_host:
            raise SNAError("SMC host is required (env SNA_SMC_HOST).")
        if not username or not password:
            raise SNAError("SNA credentials missing (SNA_USERNAME / SNA_PASSWORD).")
        self._base = f"https://{smc_host.rstrip('/').removeprefix('https://')}"
        self._username = username
        self._password = password
        self._verify = verify_tls
        self._timeout = timeout
        self._client: httpx.AsyncClient | None = None
        self._xsrf: str | None = None

    async def _login(self) -> None:
        ctx: ssl.SSLContext | bool = True if self._verify else False
        self._client = httpx.AsyncClient(
            base_url=self._base, verify=ctx, timeout=self._timeout, follow_redirects=True
        )
        resp = await self._client.post(
            "/token/v2/authenticate",
            data={"username": self._username, "password": self._password},
        )
        if resp.status_code != 200:
            raise SNAError(f"SMC auth failed: {resp.status_code} {resp.text[:200]}")
        # XSRF token is returned via cookie XSRF-TOKEN on SMC 7.4+
        xsrf = resp.cookies.get("XSRF-TOKEN") or self._client.cookies.get("XSRF-TOKEN")
        if not xsrf:
            raise SNAError("SMC auth succeeded but no XSRF-TOKEN cookie returned.")
        self._xsrf = xsrf
        self._client.headers["X-XSRF-TOKEN"] = xsrf
        self._client.headers["Accept"] = "application/json"

    @asynccontextmanager
    async def session(self):
        await self._login()
        try:
            yield self
        finally:
            if self._client is not None:
                try:
                    await self._client.delete("/token")  # logout (best-effort)
                except Exception:
                    pass
                await self._client.aclose()
                self._client = None

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        if self._client is None:
            raise SNAError("Client not initialised. Use `async with client.session():`.")
        resp = await self._client.request(method, path, **kwargs)
        if resp.status_code >= 400:
            raise SNAError(f"{method} {path} -> {resp.status_code}: {resp.text[:300]}")
        if not resp.content:
            return None
        try:
            return resp.json()
        except ValueError:
            return resp.text

    # -------- High-level operations --------
    # NOTE: Endpoint paths below match SNA REST API 7.4+. Verify against your SMC version.

    async def list_tenants(self) -> list[dict[str, Any]]:
        data = await self._request("GET", "/sw-reporting/v1/tenants/")
        return (data or {}).get("data", [])

    async def list_flows(
        self,
        tenant_id: int,
        start_time: str,
        end_time: str,
        *,
        limit: int = 100,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Create + poll a flow query.

        SNA flow queries are async: POST creates a search id, then you poll status,
        then GET results. This helper handles the full lifecycle.
        """
        body = {
            "startDateTime": start_time,
            "endDateTime": end_time,
            "recordLimit": limit,
            **(filters or {}),
        }
        created = await self._request(
            "POST", f"/sw-reporting/v2/tenants/{tenant_id}/flows/queries", json=body
        )
        query_id = (created or {}).get("data", {}).get("query", {}).get("id")
        if not query_id:
            raise SNAError(f"Flow query create returned unexpected payload: {created}")

        # poll
        for _ in range(60):
            status = await self._request(
                "GET", f"/sw-reporting/v2/tenants/{tenant_id}/flows/queries/{query_id}"
            )
            state = (status or {}).get("data", {}).get("query", {}).get("status")
            if state == "COMPLETED":
                break
            if state == "FAILED":
                raise SNAError(f"Flow query {query_id} failed: {status}")
            import asyncio
            await asyncio.sleep(2)
        else:
            raise SNAError(f"Flow query {query_id} timed out")

        results = await self._request(
            "GET", f"/sw-reporting/v2/tenants/{tenant_id}/flows/queries/{query_id}/results"
        )
        return (results or {}).get("data", {}).get("flows", [])

    async def get_host(self, tenant_id: int, ip_address: str) -> dict[str, Any]:
        data = await self._request(
            "GET", f"/sw-reporting/v1/tenants/{tenant_id}/hosts/{ip_address}"
        )
        return (data or {}).get("data", {})

    async def list_alarms(
        self,
        tenant_id: int,
        *,
        active_only: bool = True,
        severity: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if active_only:
            params["status"] = "ACTIVE"
        if severity:
            params["severity"] = severity.upper()
        data = await self._request(
            "GET", f"/smc-alarms/rest/v1/tenants/{tenant_id}/alarms", params=params
        )
        return (data or {}).get("data", [])

    async def list_detections(
        self, tenant_id: int, *, limit: int = 50
    ) -> list[dict[str, Any]]:
        data = await self._request(
            "GET",
            f"/sw-reporting/v1/tenants/{tenant_id}/security-events",
            params={"limit": limit},
        )
        return (data or {}).get("data", [])


def client_from_env() -> SNAClient:
    return SNAClient(
        smc_host=os.environ.get("SNA_SMC_HOST", ""),
        username=os.environ.get("SNA_USERNAME", ""),
        password=os.environ.get("SNA_PASSWORD", ""),
        verify_tls=os.environ.get("SNA_VERIFY_TLS", "true").lower() != "false",
    )
