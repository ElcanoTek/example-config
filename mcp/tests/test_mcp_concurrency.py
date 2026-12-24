"""Every stdio server states how many calls it answers at once (fleet docs/MCP-CONCURRENCY.md).

Above 1, calls to a server overlap. Before adding a server here with 4, check that it
keeps no per-call state in globals, gives each call its own output files, locks its login
and token refresh, and never blocks the event loop. Set 1 (with the reason) when it cannot.
"""

from pathlib import Path

import yaml

MANIFEST = yaml.safe_load((Path(__file__).resolve().parents[2] / "manifest.yaml").read_text(encoding="utf-8"))


def test_every_stdio_server_declares_its_concurrency():
    stdio = {s["name"]: s for s in MANIFEST["mcp_servers"] if s.get("type", "stdio") == "stdio"}
    assert stdio
    assert {name: s.get("max_concurrent_calls") for name, s in stdio.items()} == dict.fromkeys(stdio, 4)


def test_no_approval_gated_tool_is_parallel_safe():
    policy = MANIFEST["agent_policy"]
    gated = tuple(policy["critical_tools"])
    assert [tool for tool in policy["parallel_safe_tools"] if tool.endswith(gated)] == []
