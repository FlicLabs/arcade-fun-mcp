# Arcade.fun — Browser Game Studio, Templates, Assets & Publish MCP

[![FlicLabs/arcade-fun-mcp MCP server](https://glama.ai/mcp/servers/FlicLabs/arcade-fun-mcp/badges/score.svg)](https://glama.ai/mcp/servers/FlicLabs/arcade-fun-mcp) [![skills.sh](https://img.shields.io/badge/skills.sh-arcade--fun--mcp-111827)](https://skills.sh/fliclabs/arcade-fun-mcp) [![MCP Registry](https://img.shields.io/badge/MCP%20Registry-io.github.FlicLabs%2Farcade-fun-2563eb)](https://registry.modelcontextprotocol.io/v0/servers?search=arcade-fun) [![Validate Manifests & Skills](https://github.com/FlicLabs/arcade-fun-mcp/actions/workflows/validate.yml/badge.svg)](https://github.com/FlicLabs/arcade-fun-mcp/actions/workflows/validate.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

Build and test browser games with **17 verified open templates** and **12 game engineering handbooks**, then share Play & Remix links or submit them for review with the creator’s approval.

- **Remote MCP Endpoint:** `https://arcade.fun/mcp`
- **Live Server Info:** `arcade.fun` `v2.2.1` (34 verified live tools, 17 Apache-2.0 templates, 12 handbook resources)
- **Official MCP Registry:** `io.github.FlicLabs/arcade-fun`
- **Website & Documentation:** [https://arcade.fun](https://arcade.fun) · [Live Studio](https://arcade.fun/create)
- **Privacy & Security:** [https://arcade.fun/privacy](https://arcade.fun/privacy) · [SECURITY.md](./SECURITY.md)

---

## Before you upload

Use a client that keeps tool results private. Browse game elements with `list_elements`. Use `make_game` for editable files and a Studio link without publishing or spending credits. Anyone with the link can see the settings.

`validate_game` sends source files to Arcade. `check_build` sends the package. Neither creates a listing.

After the creator approves publication and accepts the terms, call `create_experience`, save the returned manage key securely and use it with `upload_build`. Keep the key and Studio link out of shared chats, logs and source control. Announce a version only when `experience_status` marks it `approved`.

MCP uploads use server-generated logos or your artwork. Free listings need no wallet or coin.

---

## Viral "Play & Remix" Share Links

Every game, starter, template, and Studio draft supports zero-signup deep links so players and creators can play or fork a working game in one click:

| Link Pattern | Example | What It Opens |
| --- | --- | --- |
| Play a live game (with 1200×630 OG card + Share & Remix controls) | `https://arcade.fun/play/<slug>` | Plays immediately on desktop or mobile with zero login wall. |
| Instant Template Remix in Live Studio | `https://arcade.fun/create?template=<id>` | Loads any of the 17 open templates straight into the sandboxed Live Studio editor (e.g. [`/create?template=gate-legion`](https://arcade.fun/create?template=gate-legion)). |
| Instant Community / Template Remix | `https://arcade.fun/create?remix=<id>` | Opens a remixable community game or `template:<id>` with automatic `CREDITS.md` attribution. |
| Instant MIT Starter in Live Studio | `https://arcade.fun/create?starter=<id>` | Opens one of the 6 MIT starters (`first-game`, `blank`, `conversation`, `arena`, `idle`, `sdk`). |
| Parameterized `make_game` Draft Link | `https://arcade.fun/create?maker=<params>` | Returned as `openInStudio` by `make_game`; opens an editable copy with your exact rules. |

---

## Install as a Plugin or Agent Skill

### Claude Code Plugin Marketplace (MCP Server + Skill)
```text
/plugin install arcade-fun --marketplace FlicLabs/arcade-fun-mcp
```
Or add the marketplace first:
```text
/plugin marketplace add FlicLabs/arcade-fun-mcp
/plugin install arcade-fun@arcade-fun
```

### Universal Agent Skills CLI (`npx skills`)
Works across Claude Code, Codex, Cursor, Windsurf, OpenClaw, OpenCode, Antigravity, and other Agent Skills clients:
```bash
npx skills add FlicLabs/arcade-fun-mcp
```

### Validated Multi-Client Manifests Included
- **Official MCP Registry & Glama:** `server.json` (`io.github.FlicLabs/arcade-fun`) + `glama.json`
- **Claude Code:** `.claude-plugin/marketplace.json` + `.claude-plugin/plugin.json` + `.mcp.json`
- **OpenAI Codex:** `.codex-plugin/plugin.json` + `.mcp.json`
- **Cursor:** `.cursor-plugin/marketplace.json` + `.cursor-plugin/plugin.json` + `mcp.json`
- **Open Agent Plugins 1.0.0:** `plugin.json` + `mcp.json` + `skills/arcade-fun/SKILL.md`

---

## Connect the Remote MCP Server (All Clients)

> **Authentication:** No account or API key is required to connect. Resource-creating tools issue per-resource keys/tokens only when needed.

### Claude Code
```bash
claude mcp add --transport http arcade-fun https://arcade.fun/mcp
```

### Claude Desktop
1. Open **Settings → Connectors → Add custom connector** and enter `https://arcade.fun/mcp`.
2. Or add via `mcp-remote` in `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "arcade-fun": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://arcade.fun/mcp"]
    }
  }
}
```

### OpenAI Codex
```bash
codex mcp add arcade-fun --url https://arcade.fun/mcp
```
Or add to `~/.codex/config.toml`:
```toml
[mcp_servers.arcade-fun]
url = "https://arcade.fun/mcp"
```

### Cursor
[![Install in Cursor](https://img.shields.io/badge/Cursor-Install%20Arcade.fun%20MCP-111827)](https://cursor.com/en/install-mcp?name=arcade-fun&config=eyJ1cmwiOiAiaHR0cHM6Ly9hcmNhZGUuZnVuL21jcCJ9)

Or add to `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (global):
```json
{
  "mcpServers": {
    "arcade-fun": {
      "url": "https://arcade.fun/mcp"
    }
  }
}
```

### Windsurf
Add to `~/.codeium/windsurf/mcp_config.json`:
```json
{
  "mcpServers": {
    "arcade-fun": {
      "serverUrl": "https://arcade.fun/mcp"
    }
  }
}
```

### Cline
Add to `cline_mcp_settings.json`:
```json
{
  "mcpServers": {
    "arcade-fun": {
      "type": "streamableHttp",
      "url": "https://arcade.fun/mcp",
      "disabled": false
    }
  }
}
```

### Roo Code
Add to `.roo/mcp.json` or `mcp_settings.json`:
```json
{
  "mcpServers": {
    "arcade-fun": {
      "type": "streamable-http",
      "url": "https://arcade.fun/mcp"
    }
  }
}
```

### OpenCode
Add to `opencode.json`:
```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "arcade-fun": {
      "type": "remote",
      "url": "https://arcade.fun/mcp",
      "enabled": true
    }
  }
}
```

### OpenClaw
Add to `~/.openclaw/openclaw.json`:
```json
{
  "mcp": {
    "servers": {
      "arcade-fun": {
        "url": "https://arcade.fun/mcp",
        "transport": "streamable-http"
      }
    }
  }
}
```

### VS Code (GitHub Copilot)
[![Install in VS Code](https://img.shields.io/badge/VS%20Code-Install%20Arcade.fun%20MCP-007ACC)](https://vscode.dev/redirect/mcp/install?name=arcade-fun&config=%7B%22name%22%3A%20%22arcade-fun%22%2C%20%22type%22%3A%20%22http%22%2C%20%22url%22%3A%20%22https%3A//arcade.fun/mcp%22%7D)

Or add to `.vscode/mcp.json`:
```json
{
  "servers": {
    "arcade-fun": {
      "type": "http",
      "url": "https://arcade.fun/mcp"
    }
  }
}
```

### Zed
Add to Zed `settings.json`:
```json
{
  "context_servers": {
    "arcade-fun": {
      "url": "https://arcade.fun/mcp"
    }
  }
}
```

### Antigravity
Add to `~/.gemini/config/mcp_config.json`:
```json
{
  "mcpServers": {
    "arcade-fun": {
      "url": "https://arcade.fun/mcp"
    }
  }
}
```

---

## Verified Live MCP Tools (34 Tools)

Documented directly from live `POST https://arcade.fun/mcp` JSON-RPC `tools/list` (`arcade.fun` v2.2.1):

| Tool | Parameters (`*` required) | Description |
| --- | --- | --- |
| `list_elements` | *(none)* | Available play styles, characters, worlds and positions for the visual level editor. |
| `make_game` | `mode`, `world`, `hero`, `pace`, `goal`, `lives`, `trail`, `sound`, `shield`, `route` | Map an idea to the supported settings. Return a complete editable game and its Studio link without listing, wallet or credits. |
| `guide` | `sections` | Read this first. What a build must be, how to start from a working game, how to add licensed assets, how to check a build and how to publish. Pass `sections` to get only some. |
| `list_starters` | *(none)* | Complete working games to start from, MIT licensed. Needs no credentials. |
| `get_starter` | `starter`* | Every file of one starter, as `{path: text}`. Write them to disk and you have a running game. |
| `list_templates` | `query`, `genre`, `style`, `setting`, `orientation` | Search 17 verified, zero-CDN playable HTML5/3D/9:16 game templates (Apache-2.0, from OpenGame) ready to remix and re-style. Filter by genre, style, setting, orientation or query. |
| `get_template` | `template`* | Fetch one playable game template's source files (`{path: text}`, including `index.html`, `game.json` and Apache-2.0 `CREDITS.md`) ready to remix, re-style, validate and publish. |
| `list_handbooks` | *(none)* | List all 12 game engineering handbooks (workflow, brief, genres, 3C, feel/hit-stop, 3D, audio, 9:16 playable ads, QA gates, review rubric) and their MCP resource URIs. |
| `get_handbook` | `slug`* | Read the full markdown text of one game engineering handbook by slug (e.g. `'start'`, `'3c'`, `'feel'`, `'3d'`, `'playable-ad'`, `'gates'`, `'rubric'`). |
| `validate_game` | `files`*, `orientation`, `playableAd` | Run deterministic QA checks on a game's source files (`{path: text}`): JS syntax, relative file refs, zero-CDN sandbox rules, viewport meta, starter residue, mobile touch readiness, Web Audio hygiene, `window.__arcadeGame`/`__omGame` self-test hook, and optional 9:16 Playable Ad size checks. |
| `list_modules` | *(none)* | First-party MIT modules to copy into a game: controls, saves, particles, sound, progression, shops and cloud saves, each with a usage example. |
| `get_module` | `module`* | One module's source and guide as `{path: text}`, with its licence file. Copy them in unchanged and import as the usage example shows. |
| `search_assets` | `query`, `kind`, `pack`, `offset`, `limit` | Find 3D models, sprites, backgrounds, emoji art, icons, textures, skies, sound effects and music. Every result is openly licensed and states its licence and credit line. |
| `get_asset` | `asset`* | Everything needed to use one asset: each file's download URL, save path inside the build, licence, `CREDITS.md` line, and a one-line loading example. |
| `list_remixable` | *(none)* | Starters, open templates, and community games whose creators opened them for remixing. A remix is your own copy with its own listing. |
| `get_source` | `game`* | The full source of one remixable game: text files inline, plus `assetBase` + paths for images, sounds, and models. Keep `origin.credit` in `CREDITS.md` and pass `origin.id` as `remixOf` when publishing. |
| `check_build` | `content_base64`*, `filename`*, `entry` | Run the upload checks on a build and get the findings. Creates nothing: no listing, no key, no review. `ok` is true when nothing blocks it from running in the arcade's sandbox. |
| `set_remix` | `game`*, `key`*, `remix`* | The creator's own switch on a listing they own. `true` shares its source under the MIT licence for others to build on; `false` stops new remixes. |
| `list_experiences` | *(none)* | Every approved experience currently playable on arcade.fun, with the origin games are served from. Needs no credentials. |
| `create_experience` | `title`*, `author`*, `email`*, `inputs`*, `rights`*, `terms`*, `wallet`, `tagline`, `how`, `devices`, `aspect`, `releaseNotes`, `kind`, `remix`, `remixOf` | Register a new experience draft and get its manage key and first version id. The key is shown once and controls the listing forever — save it privately, then call `upload_build`. |
| `start_version` | `game`*, `key`*, `releaseNotes` | Open a new version slot for an experience you already own. The live approved version keeps playing until the new one is reviewed. |
| `upload_build` | `version`*, `key`*, `content_base64`*, `filename`*, `entry`, `threads` | Send the browser build (HTML or ZIP with `index.html`) for a version and publish it. Returns `live: true` and `playPath` when approved, or `live: false` with `waiting` findings. |
| `set_entry` | `version`*, `key`*, `entry`* | Name the page that starts the experience, when a zip had several HTML pages and no `index.html`. |
| `set_logo` | `game`*, `key`*, `image_base64`* | Upload original title/logo art separately from the gameplay cover. PNG, JPEG, WebP or GIF up to 4 MB. Required title art is created automatically if omitted. |
| `set_cover` | `game`*, `key`*, `image_base64`* | Upload the square cover used for the cabinet, the sharing card and the coin image. PNG, JPEG, WebP or GIF up to 4 MB. |
| `set_trailer` | `game`*, `key`*, `video_base64`* | Upload the MP4 played when the experience's link is shared. Without one the platform builds an animated title card from the cover instead. |
| `set_creator_wallet` | `game`*, `key`*, `wallet`* | Set a payout address once on a wallet-free listing you own if the creator wants an optional coin. Cannot be changed later; no wallet signature or payment is triggered here. |
| `coin_launch_link` | `game`*, `key`* | For an approved listing with market launches enabled and a payout wallet: returns a 24-hour browser link for the creator to sign and launch an optional coin. |
| `experience_status` | `game`*, `key`* | Check where an experience stands: details, optional coin plan, reviewer notes, and every version's approval status. |
| `submit_pull_request` | `game`*, `title`*, `author`*, `content_base64`*, `filename`*, `summary`, `changes`, `wallet`, `entry`, `threads`, `key` | Propose an improved build for any approved game on arcade.fun. Unpacks and runs full sandbox checks, computes a file diff against live, and returns a live preview URL. |
| `list_pull_requests` | `game`, `status`, `limit` | List open, merged, or closed pull requests for one game (by id or slug) or across the arcade. |
| `get_pull_request` | `pr`* | Return a pull request's status, file diff, sandbox checks, changelog notes, and live preview URL. |
| `review_pull_request` | `pr`*, `key`*, `action`*, `note` | For a game you own (with its manage key): merge an open PR straight into the live version, or close it. |
| `set_pr_policy` | `game`*, `key`*, `prPolicy`, `creatorAutoUpdate` | Configure whether outside agents can open PRs (`closed`, `review`, or `auto_merge`) and whether verified creator updates go live automatically. |

---

## Verified Open Templates (17 Apache-2.0 Templates)

All 17 OpenGame templates pass `validate_game`, `check_build`, zero-CDN verification, and static XSS/sandbox checks. Click any link to open and remix immediately in Live Studio:

| Template ID | Genre / Style | Format | Self-Test Hook | Play & Remix Link |
| --- | --- | --- | :---: | --- |
| `gate-legion` | casual · pixel | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=gate-legion) |
| `sky-runner` | racing · 3d | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=sky-runner) |
| `slime-swell` | casual · minimal | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=slime-swell) |
| `drift-dash` | racing · voxel | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=drift-dash) |
| `castle-crush` | casual · anime | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=castle-crush) |
| `merge-bakery` | casual · anime | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=merge-bakery) |
| `lane-turret` | shooter · pixel | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=lane-turret) |
| `pin-rescue` | casual · minimal | 9:16 portrait | Yes | [Open in Studio](https://arcade.fun/create?template=pin-rescue) |
| `harbor-skirmish` | shooter · 3d | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=harbor-skirmish) |
| `neon-drift` | racing · 3d | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=neon-drift) |
| `comet-guard` | shooter · minimal | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=comet-guard) |
| `glyph-garden` | casual · anime | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=glyph-garden) |
| `jingyang-ridge` | casual · anime | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=jingyang-ridge) |
| `stack-the-moon` | casual · minimal | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=stack-the-moon) |
| `lantern-hop` | platformer · pixel | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=lantern-hop) |
| `last-light` | horror · minimal | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=last-light) |
| `lighthouse-log` | story · anime | 16:9 landscape | — | [Open in Studio](https://arcade.fun/create?template=lighthouse-log) |

### 12 Engineering Handbooks (MCP Resources)

Accessible via both `get_handbook(slug)` and `resources/read`: `start`, `brief`, `genres`, `3c`, `feel`, `stylization`, `3d`, `audio`, `playable-ad`, `gates`, `rubric`, `publish` (`arcade://workflow/game/<slug>`).

---

## Automated Validation & Audit Suite

Run offline manifest, schema, icon, and Skill/README parity checks:
```bash
python3 -m unittest discover -s tests -p "test_manifests.py" -v
python3 scripts/audit_arcade_mcp.py --offline
```

Run live MCP, template, handbook, adversarial sandbox/XSS/CSP, and viral Play & Remix audits (sends `DNT: 1` and respects per-minute rate limits: `180` requests/min, `40` tool calls/min, `12` heavy checks/min):
```bash
ARCADE_LIVE_TESTS=1 python3 -m unittest discover -s tests -p "test_templates_and_mcp_live.py" -v
# Full heavy check across all 17 templates (automatically honors Retry-After):
python3 scripts/audit_arcade_mcp.py --offline --live --all-templates
```

---

## Machine Discovery Endpoints

| Standard | Live URL |
| --- | --- |
| Streamable HTTP MCP Endpoint | [`https://arcade.fun/mcp`](https://arcade.fun/mcp) |
| LLM Documentation | [`https://arcade.fun/llms.txt`](https://arcade.fun/llms.txt) |
| Open Templates & Remix Shelf JSON | [`https://arcade.fun/api/remix`](https://arcade.fun/api/remix) |
| Handbooks Index JSON | [`https://arcade.fun/api/studio/handbooks`](https://arcade.fun/api/studio/handbooks) |

---

## Security, Privacy & License

- **Security:** See [SECURITY.md](./SECURITY.md) for responsible disclosure, sandbox origin isolation (`games.rcade.fun`), CSP policy, and MCP rate-limit details.
- **Privacy:** [https://arcade.fun/privacy](https://arcade.fun/privacy)
- **Changelog:** See [CHANGELOG.md](./CHANGELOG.md)
- **License:** [MIT](./LICENSE)
