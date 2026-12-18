# Changelog

All notable changes to `FlicLabs/arcade-fun-mcp` are documented in this file.

## [1.1.1] - 2026-12-18

### Added
- Automated offline manifest, registry schema, icon, and Skill/README parity test suite (`tests/test_manifests.py`, `scripts/audit_arcade_mcp.py --offline`).
- Automated live MCP contract, 17-template audit, 12-handbook parity, adversarial sandbox/XSS/CSP regression, and viral Play & Remix share-link test suite (`tests/test_templates_and_mcp_live.py`, `scripts/audit_arcade_mcp.py --live`).
- Full 17-template Play & Remix deep-link catalog (`/create?template=<id>`, `/create?remix=<id>`, `/create?starter=<id>`, `/play/<slug>`) in `README.md` and `skills/arcade-fun/SKILL.md`.

### Changed
- Updated all manifest and documentation references from 16 to 17 verified Apache-2.0 open templates to match live `list_templates`.
- Completed all 34 live MCP tool parameter signatures (`*` required fields) and full un-truncated descriptions in `README.md` and `skills/arcade-fun/SKILL.md`.
- Expanded `SECURITY.md` with sandbox origin isolation (`games.rcade.fun`), `SDK_GAME_CSP`, archive upload checks, and MCP rate-limit documentation.

## [1.1.0] - 2026-12-18

Arcade.fun 2.2.1 · 34 tools

Browse game elements with `list_elements`. Use `make_game` for editable files and a Studio link without publishing or spending credits.

MCP uploads use server-generated logos or your artwork. Free listings need no wallet or coin.

## [1.0.0] - 2026-12-12

### Added
- Official MCP Registry `server.json` (`2025-12-11` schema) with `io.github.FlicLabs/arcade-fun`, `<=100`-char description, PNG/SVG icons, and Streamable HTTP remote `https://arcade.fun/mcp`.
- Multi-client plugin manifests for Claude Code (`.claude-plugin/`), Cursor (`.cursor-plugin/`), OpenAI Codex (`.codex-plugin/`), and Open Agent Plugins 1.0.0 (`plugin.json`, `mcp.json`, `.mcp.json`).
- `glama.json` ownership manifest, `skills/arcade-fun/SKILL.md` documenting all 32 live verified tools, `assets/icon.png` + `assets/icon.svg`, and `SECURITY.md`.
- GitHub Actions CI (`validate.yml`) and Official MCP Registry OIDC publishing workflow (`publish-mcp-registry.yml`).
