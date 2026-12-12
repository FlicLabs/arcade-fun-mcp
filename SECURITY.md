# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in Arcade.fun (`https://arcade.fun/mcp`) or this repository's plugin/skill manifests, please report it responsibly instead of opening a public issue:

- **Email:** [hello@arcade.fun](mailto:hello@arcade.fun) (subject line: `[SECURITY] arcade-fun-mcp`)
- **GitHub Security Advisories:** Use the private vulnerability reporting flow in this repository's Security tab (`https://github.com/FlicLabs/arcade-fun-mcp/security/advisories`).

Please include reproduction steps, affected endpoint or file path, and potential impact. We acknowledge reports within 48 hours and coordinate disclosure once a fix is verified.

## Security Architecture

- **Declarative remote MCP manifests:** This repository publishes declarative manifests (`server.json`, `.mcp.json`, `mcp.json`, plugin manifests, and Markdown Agent Skills) pointing to `https://arcade.fun/mcp`.
- **Scoped per-resource tokens:** Connecting requires no account or API key; resource-creating tools issue scoped per-resource tokens/keys that should be stored privately and never committed to source control.
- **Privacy Policy:** [https://arcade.fun/privacy](https://arcade.fun/privacy)
