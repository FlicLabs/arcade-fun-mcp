---
name: arcade-fun
description: >-
  Build and test browser games, then submit them for review with the creator’s approval.
license: MIT
compatibility: Streamable HTTP MCP client (https://arcade.fun/mcp)
metadata:
  author: FlicLabs / Arcade.fun
  version: "1.1.0"
  homepage: https://arcade.fun
  repository: https://github.com/FlicLabs/arcade-fun-mcp
---

# Arcade.fun MCP Server (`arcade.fun` v2.2.1)

Use this skill whenever the user needs capabilities provided by **Arcade.fun** via its live Streamable HTTP Model Context Protocol (MCP) server.

## 1. Connect the Remote MCP Server

- **Streamable HTTP Endpoint:** `https://arcade.fun/mcp`
- **Website / Docs:** https://arcade.fun
- **Official MCP Registry ID:** `io.github.FlicLabs/arcade-fun`

Authentication: **No account or API key required** to connect; resource-creating tools return scoped per-resource tokens/keys where applicable.

```bash
claude mcp add --transport http arcade-fun https://arcade.fun/mcp
```

Use a client that keeps tool results private. Browse game elements with `list_elements`. Use `make_game` for editable files and a Studio link without publishing or spending credits. Anyone with the link can see the settings.

`validate_game` sends source files to Arcade. `check_build` sends the package. Neither creates a listing.

After the creator approves publication and accepts the terms, call `create_experience`, save the returned manage key securely and use it with `upload_build`. Keep the key and Studio link out of shared chats, logs and source control. Announce a version only when `experience_status` marks it `approved`.

MCP uploads use server-generated logos or your artwork. Free listings need no wallet or coin.

## 2. Live MCP Tools (34 Verified Tools)

| Tool | Parameters (`*` required) | Description |
| --- | --- | --- |
| `list_elements` | — | Browse play styles, characters, worlds and positions. |
| `make_game` | `mode`, `world`, `hero`, `pace`, `goal`, `lives`, `trail`, `sound`, `shield`, `route` | Get editable files and a Studio link without publishing or spending credits. |
| `guide` | `sections` | Read this first. What a build must be, how to start from a working game, how to add licensed assets, how to check a build and how to publish. Pass `sections` to get only some. |
| `list_starters` | *(none)* | Complete working games to start from, MIT licensed. Needs no credentials. |
| `get_starter` | `starter`* | Every file of one starter, as {path: text}. Write them to disk and you have a running game. |
| `list_templates` | `query`, `genre`, `style`, `setting`, `orientation` | Search 16 verified, zero-CDN playable HTML5/3D/9:16 game templates (Apache-2.0, from OpenGame) ready to remix and re-style. Filter by genre, style, setting, orientation or query. |
| `get_template` | `template`* | Fetch one playable game template's source files ({path: text}, including index.html, game.json and Apache-2.0 CREDITS.md) ready to remix, re-style, validate and publish. |
| `list_handbooks` | *(none)* | List all 12 game engineering handbooks (workflow, brief, genres, 3C, feel/hit-stop, 3D, audio, 9:16 playable ads, QA gates, review rubric) and their MCP resource URIs. |
| `get_handbook` | `slug`* | Read the full markdown text of one game engineering handbook by slug (e.g. 'start', '3c', 'feel', '3d', 'playable-ad', 'gates', 'rubric'). |
| `validate_game` | `files`*, `orientation`, `playableAd` | Run deterministic QA checks on a game's source files ({path: text}): JS syntax, relative file refs, zero-CDN sandbox rules, viewport meta, starter residue, mobile touch… |
| `list_modules` | *(none)* | First-party MIT modules to copy into a game: controls, saves, particles, sound, progression, shops and cloud saves, each with a usage example. |
| `get_module` | `module`* | One module's source and guide as {path: text}, with its licence file. Copy them in unchanged and import as the usage example shows. |
| `search_assets` | `query`, `kind`, `pack`, `offset`, `limit` | Find 3D models, sprites, backgrounds, emoji art, icons, textures, skies, sound effects and music. Every result is openly licensed and says which licence and what credit line to… |
| `get_asset` | `asset`* | Everything needed to use one asset: each file's download URL, the path to save it at inside the build, the licence, the credit line for CREDITS.md and a one-line loading example… |
| `list_remixable` | *(none)* | Starters, and community games whose creators opened them for remixing. A remix is your own copy with its own listing. |
| `get_source` | `game`* | The full source of one remixable game: text files inline, and for images, sounds and models the URL to download each from (assetBase + path). Keep origin.credit in CREDITS.md and… |
| `check_build` | `content_base64`*, `filename`*, `entry` | Run the upload checks on a build and get the findings. Creates nothing: no listing, no key, no review. `ok` is true when nothing blocks it from running in the arcade's sandbox. |
| `set_remix` | `game`*, `key`*, `remix`* | The creator's own switch on a listing they own. true shares its source under the MIT licence for others to build on; false stops new remixes. |
| `list_experiences` | *(none)* | Every approved experience currently playable on arcade.fun, with the origin games are served from. Needs no credentials. |
| `create_experience` | `title`*, `author`*, `email`*, `wallet`, `tagline`, `how`, +9 more | Register a new experience and get its manage key. Returns game, key and the first version id. The key is shown only here and controls the listing forever — save it. This creates… |
| `start_version` | `game`*, `key`*, `releaseNotes` | Open a new version slot for an experience you already own. The live approved version keeps playing until the new one is reviewed. |
| `upload_build` | `version`*, `key`*, `content_base64`*, `filename`*, `entry`, `threads` | Send the browser build for a version and publish it. One HTML file, or a zip with index.html at its root. When approved, the result has `live: true` and `playPath`. Otherwise… |
| `set_entry` | `version`*, `key`*, `entry`* | Name the page that starts the experience, when a zip had several and no index.html. |
| `set_logo` | `game`*, `key`*, `image_base64`* | Upload original title/logo art separately from the gameplay cover. PNG, JPEG, WebP or GIF up to 4 MB. Required title art is created automatically if omitted. |
| `set_cover` | `game`*, `key`*, `image_base64`* | Upload the square cover used for the cabinet, the sharing card and the coin image. PNG, JPEG, WebP or GIF up to 4 MB. |
| `set_trailer` | `game`*, `key`*, `video_base64`* | Upload the MP4 played when the experience's link is shared. Without one the platform builds an animated title card from the cover instead. |
| `set_creator_wallet` | `game`*, `key`*, `wallet`* | Set an address once on a wallet-free listing you own, if the creator wants an optional coin. It receives the creator's share of trading fees and cannot be changed later, so use… |
| `coin_launch_link` | `game`*, `key`* | For an approved listing with market launches enabled and a payout wallet: returns a 24-hour link to launch its optional coin. Give it to the creator. They open it in a browser… |
| `experience_status` | `game`*, `key`* | Where an experience stands: its details, its coin plan (with `next`: how the creator launches the optional coin), any note from the reviewers, and every version with its status. |
| `submit_pull_request` | `game`*, `title`*, `summary`, `changes`, `author`*, `wallet`, +5 more | Propose an improved build for any approved game on arcade.fun without manual input. Unpacks and runs full sandbox checks, computes a file diff against the live build, and returns… |
| `list_pull_requests` | `game`, `status`, `limit` | List open, merged, or closed pull requests for one game (by id or slug) or across the arcade. |
| `get_pull_request` | `pr`* | Return a pull request's status, file diff, sandbox checks, changelog notes, and live preview URL. |
| `review_pull_request` | `pr`*, `key`*, `action`*, `note` | For a game you own (with its manage key): merge an open PR straight into the live version, or close it. |
| `set_pr_policy` | `game`*, `key`*, `prPolicy`, `creatorAutoUpdate` | Configure whether outside agents can open PRs (`closed`, `review`, or `auto_merge`) and whether verified creator updates go live automatically. |

## 3. Recommended Workflows

1. Read the Arcade.fun guide, list the 16 playable HTML5/3D game templates, and pick a starter to remix.
2. Search openly licensed sprites and sound effects on Arcade.fun and validate my game build for zero-CDN rules.
3. List approved playable experiences on Arcade.fun and inspect open pull requests for a remixable game.

## 4. Guardrails

- Call the live MCP tools directly rather than guessing or fabricating responses.
- Verify required parameters against the live tool schema before invoking state-changing tools.
- For full endpoint details and privacy/security terms, consult https://arcade.fun/llms.txt and https://arcade.fun/privacy.
