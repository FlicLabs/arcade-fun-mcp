"""Live end-to-end tests for Arcade.fun MCP tools, 17 templates, 12 handbooks, sandbox CSP/XSS, and WIN-002 Play & Remix links.

Run with:
    ARCADE_LIVE_TESTS=1 python3 -m unittest discover -s tests -p "test_templates_and_mcp_live.py" -v
Set ARCADE_ALL_TEMPLATES=1 to run heavy MCP validate_game + check_build across all 17 templates
(honors the 12/min heavy-check rate limit via Retry-After backoff).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import audit_arcade_mcp as audit  # noqa: E402


@unittest.skipUnless(
    os.environ.get("ARCADE_LIVE_TESTS") == "1",
    "Set ARCADE_LIVE_TESTS=1 to execute live Arcade.fun MCP & template audits.",
)
class LiveArcadeMcpAndTemplateTests(unittest.TestCase):
    def test_live_templates_handbooks_sandbox_and_remix_links(self) -> None:
        all_templates = os.environ.get("ARCADE_ALL_TEMPLATES") == "1"
        result = audit.audit_live(validate_all_templates=all_templates)
        self.assertTrue(
            result["ok"],
            "Live Arcade.fun audit failed:\n" + "\n".join(result.get("errors", [])),
        )
        self.assertEqual(result["tools_count"], 34)
        self.assertEqual(result["handbooks_count"], 12)
        self.assertGreaterEqual(result["templates_count"], 17)
        self.assertEqual(result["templates_audited"], result["templates_count"])


if __name__ == "__main__":
    unittest.main()
