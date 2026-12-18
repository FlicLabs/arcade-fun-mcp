# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in Arcade.fun (`https://arcade.fun/mcp`) or this repository's plugin/skill manifests, please report it responsibly instead of opening a public issue:

- **Email:** [hello@arcade.fun](mailto:hello@arcade.fun) (subject line: `[SECURITY] arcade-fun-mcp`)
- **GitHub Security Advisories:** Use the private vulnerability reporting flow in this repository's Security tab (`https://github.com/FlicLabs/arcade-fun-mcp/security/advisories`).

Please include reproduction steps, affected endpoint or file path, and potential impact. We acknowledge reports within 48 hours and coordinate disclosure once a fix is verified.

## Security Architecture

- **Declarative remote MCP manifests:** This repository publishes declarative manifests (`server.json`, `.mcp.json`, `mcp.json`, plugin manifests, and Markdown Agent Skills) pointing to `https://arcade.fun/mcp`, plus automated validation tests (`tests/`, `scripts/audit_arcade_mcp.py`).
- **Separate sandbox origin for uploaded games:** Playable builds run on isolated game origins (`https://games.rcade.fun` / `*.games.rcade.fun`) — never on `arcade.fun` — with strict `Content-Security-Policy` (`default-src 'self' data: blob:`, `connect-src 'self' data: blob:`, `frame-src 'none'`, `form-action 'none'`, `frame-ancestors https://arcade.fun`), locked `Permissions-Policy`, and `X-Robots-Tag: noindex`.
- **Upload & archive hardening:** `check_build` and `upload_build` enforce archive limits, reject symlinks, path-traversal entries (`../`), password-protected ZIPs, and native executables (`.exe`, `.sh`, `.dll`, etc.), and flag external hosts before publishing.
- **Scoped per-resource tokens & bounded admission:** Connecting requires no account or API key; resource-creating tools issue scoped per-resource manage keys that must be stored privately and never committed to source control. The MCP endpoint enforces strict `Origin` checks (`403`), request-size bounds (`413`), and per-minute rate limits (`180` req/min, `40` tool calls/min, `12` heavy checks/min -> `429 Retry-After: 60`).
- **Privacy Policy:** [https://arcade.fun/privacy](https://arcade.fun/privacy)
