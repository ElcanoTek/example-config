"""The sample handbook is fictional: nothing here may present it as an organisation's policy.

A client fork inherits these files. In production bundles the prompts sent policy questions to
this demo, so an answer could have cited invented rules (audit of 2026-12-24).
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_the_connector_is_off_and_says_it_is_a_placeholder():
    manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text(encoding="utf-8"))
    server = next(s for s in manifest["mcp_servers"] if s["name"] == "knowledge_base")
    assert server["optional"] is True and server["enabled_by_default"] is False
    assert "placeholder" in server["description"] and "fictional" in server["description"]


def test_no_prompt_routes_policy_questions_to_it():
    for name in ("chat.md", "default.md"):
        text = (ROOT / "system_prompts" / name).read_text(encoding="utf-8")
        assert "knowledge base" not in text.lower() and "handbook" not in text.lower(), name
        assert "only from material it actually provided" in text and "say so plainly" in text, name


def test_its_protocol_is_marked_as_a_placeholder():
    text = (ROOT / "protocols" / "ask-the-handbook.md").read_text(encoding="utf-8")
    assert "TEMPLATE PLACEHOLDER" in text[:200]
