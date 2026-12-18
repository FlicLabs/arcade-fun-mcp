"""Offline manifest, registry schema, asset, and Skill/README parity tests."""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import audit_arcade_mcp as audit  # noqa: E402


class ManifestAndDocsTests(unittest.TestCase):
    def test_offline_manifest_and_docs_audit_passes(self) -> None:
        result = audit.validate_offline(ROOT)
        self.assertTrue(
            result["ok"],
            f"Offline manifest/docs audit failed:\n" + "\n".join(result["errors"]),
        )
        self.assertEqual(result["manifests_checked"], 10)
        self.assertEqual(result["tools_documented"], 34)

    def test_server_json_registry_limits(self) -> None:
        srv = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(srv["name"], "io.github.FlicLabs/arcade-fun")
        self.assertLessEqual(len(srv["title"]), 100)
        self.assertLessEqual(len(srv["description"]), 100)
        self.assertEqual(srv["remotes"][0]["url"], audit.MCP_URL)
        self.assertEqual(srv["remotes"][0]["type"], "streamable-http")

    def test_readme_and_skill_document_all_34_tools_and_17_templates(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "skills/arcade-fun/SKILL.md").read_text(encoding="utf-8")
        for label, text in (("README.md", readme), ("SKILL.md", skill)):
            found = set(audit.TOOL_ROW_RE.findall(text))
            self.assertEqual(found, set(audit.EXPECTED_LIVE_TOOLS), f"Tool table drift in {label}")
            self.assertIn("17", text, f"Expected 17 verified templates mentioned in {label}")
            self.assertIn("https://arcade.fun/create?template=", text, f"Missing Play & Remix link in {label}")

    def test_no_stale_16_template_count_in_manifests(self) -> None:
        for rel in audit.REQUIRED_MANIFESTS:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("16 open templates", text, f"Stale '16 open templates' in {rel}")
            self.assertNotIn("16 playable", text, f"Stale '16 playable' in {rel}")


if __name__ == "__main__":
    unittest.main()
