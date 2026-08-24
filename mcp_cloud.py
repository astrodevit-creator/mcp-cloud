"""mcp-cloud.

"MCP Cloud" — connect many business tools (GitHub, Shopify, Supabase, Meta Ads,
Slack, Notion, …) behind one managed MCP endpoint with authentication,
permissions and monitoring. This module is the connector registry + dispatch:
register connectors, enforce per-connector permissions, and route tool calls.

> Original project, aligned with the #2 trend "Agent Skills / MCP → MCP Cloud".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional


class Permission(Enum):
    ALLOW = "allow"
    DENY = "deny"


@dataclass
class Connector:
    name: str
    handler: Callable[[str, dict], str]  # (action, args) -> result
    allowed: List[str] = field(default_factory=list)  # permitted action names


class MCPCloud:
    def __init__(self):
        self.connectors: Dict[str, Connector] = {}

    def register(self, name: str, handler: Callable[[str, dict], str],
                 allowed: Optional[List[str]] = None) -> None:
        self.connectors[name] = Connector(name, handler, allowed or ["*"])

    def call(self, connector: str, action: str, args: dict, *, user: str = "agent") -> dict:
        conn = self.connectors.get(connector)
        if not conn:
            return self._err(f"unknown connector {connector}")
        if "*" not in conn.allowed and action not in conn.allowed:
            return {
                "ok": False, "connector": connector, "action": action,
                "error": "permission denied", "user": user,
            }
        try:
            result = conn.handler(action, args)
        except Exception as e:
            return {"ok": False, "connector": connector, "action": action,
                    "error": str(e), "user": user}
        return {"ok": True, "connector": connector, "action": action,
                "result": result, "user": user}

    def _err(self, msg: str) -> dict:
        return {"ok": False, "error": msg}

    def audit(self, connector: str, action: str, user: str, ok: bool) -> dict:
        # Lightweight monitoring record (extend with a real store).
        return {"event": "mcp_call", "connector": connector, "action": action,
                "user": user, "ok": ok}
