# Changelog

All notable changes to `FlicLabs/arcade-fun-mcp` are documented in this file.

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
