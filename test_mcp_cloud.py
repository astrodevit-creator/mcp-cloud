from mcp_cloud import MCPCloud
import pytest


def test_register_and_call():
    cloud = MCPCloud()
    cloud.register("shopify", lambda action, args: f"{action}:{args.get('id')}")
    r = cloud.call("shopify", "get_product", {"id": "123"})
    assert r["ok"] is True
    assert r["result"] == "get_product:123"


def test_unknown_connector_errors():
    cloud = MCPCloud()
    r = cloud.call("nope", "x", {})
    assert r["ok"] is False
    assert "unknown connector" in r["error"]


def test_permission_denied_when_not_allowed():
    cloud = MCPCloud()
    cloud.register("github", lambda a, x: "ok", allowed=["list_repos"])
    r = cloud.call("github", "delete_repo", {})
    assert r["ok"] is False
    assert r["error"] == "permission denied"


def test_permission_allowed_explicit():
    cloud = MCPCloud()
    cloud.register("github", lambda a, x: f"did {a}", allowed=["list_repos"])
    r = cloud.call("github", "list_repos", {})
    assert r["ok"] is True


def test_handler_exception_surfaced():
    cloud = MCPCloud()
    cloud.register("x", lambda a, x: 1 / 0)
    r = cloud.call("x", "boom", {})
    assert r["ok"] is False
    assert "division" in r["error"]


def test_audit_record():
    cloud = MCPCloud()
    cloud.register("s", lambda a, x: "ok", allowed=["*"])
    r = cloud.call("s", "act", {}, user="agent-7")
    aud = cloud.audit("s", "act", "agent-7", r["ok"])
    assert aud["event"] == "mcp_call"
    assert aud["ok"] is True
    assert aud["user"] == "agent-7"
