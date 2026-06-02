"""MCP server exposing Cisco Secure Network Analytics (Stealthwatch) over MCP.

Tools:
  - sna_list_tenants
  - sna_list_flows
  - sna_get_host
  - sna_list_alarms
  - sna_list_detections

Transport: stdio (Claude Desktop / VS Code / Cline compatible).
"""
from __future__ import annotations

import json
from typing import Any

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from .sna_client import SNAClient, SNAError, client_from_env

load_dotenv()

mcp = FastMCP("sna-mcp-server")


def _fmt(payload: Any) -> str:
    return json.dumps(payload, indent=2, default=str)


async def _with_session(fn):
    client: SNAClient = client_from_env()
    async with client.session():
        return await fn(client)


@mcp.tool()
async def sna_list_tenants() -> str:
    """List tenants (domains) configured on the SMC."""
    try:
        data = await _with_session(lambda c: c.list_tenants())
        return _fmt(data)
    except SNAError as e:
        return f"ERROR: {e}"


@mcp.tool()
async def sna_list_flows(
    tenant_id: int,
    start_time: str,
    end_time: str,
    limit: int = 100,
    source_ip: str | None = None,
    destination_ip: str | None = None,
) -> str:
    """Run a flow query against SNA.

    Args:
        tenant_id: SNA tenant/domain id (use sna_list_tenants to discover).
        start_time: ISO-8601 UTC, e.g. "2026-06-02T00:00:00Z".
        end_time: ISO-8601 UTC.
        limit: Max flow records (default 100, SMC caps apply).
        source_ip: Optional source-IP filter.
        destination_ip: Optional destination-IP filter.
    """
    filters: dict[str, Any] = {}
    if source_ip or destination_ip:
        filters["subject"] = {"ipAddresses": {"includes": [source_ip] if source_ip else []}}
        filters["peer"] = {"ipAddresses": {"includes": [destination_ip] if destination_ip else []}}
    try:
        data = await _with_session(
            lambda c: c.list_flows(tenant_id, start_time, end_time, limit=limit, filters=filters)
        )
        return _fmt(data)
    except SNAError as e:
        return f"ERROR: {e}"


@mcp.tool()
async def sna_get_host(tenant_id: int, ip_address: str) -> str:
    """Get host details (host groups, traffic profile, recent alarms) for an IP."""
    try:
        data = await _with_session(lambda c: c.get_host(tenant_id, ip_address))
        return _fmt(data)
    except SNAError as e:
        return f"ERROR: {e}"


@mcp.tool()
async def sna_list_alarms(
    tenant_id: int,
    active_only: bool = True,
    severity: str | None = None,
    limit: int = 100,
) -> str:
    """List alarms for a tenant. `severity` is one of CRITICAL, MAJOR, MINOR, INFO."""
    try:
        data = await _with_session(
            lambda c: c.list_alarms(tenant_id, active_only=active_only, severity=severity, limit=limit)
        )
        return _fmt(data)
    except SNAError as e:
        return f"ERROR: {e}"


@mcp.tool()
async def sna_list_detections(tenant_id: int, limit: int = 50) -> str:
    """List recent security events / detections for a tenant."""
    try:
        data = await _with_session(lambda c: c.list_detections(tenant_id, limit=limit))
        return _fmt(data)
    except SNAError as e:
        return f"ERROR: {e}"


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
