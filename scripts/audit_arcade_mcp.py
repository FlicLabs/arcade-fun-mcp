#!/usr/bin/env python3
"""Arcade.fun MCP & Open Templates Automated Validation and Hardening Audit.

Supports two modes:
  --offline  Validate all local MCP Registry, Claude, Codex, Cursor, Glama, Open Agent
             Plugin manifests, assets, SKILL.md frontmatter, and README/SKILL tool parity.
  --live     Audit live https://arcade.fun & https://arcade.fun/mcp endpoints:
             - MCP protocol conformance (initialize, tools/list, resources/list, resources/read)
             - All open templates (get_template, validate_game, check_build, static XSS/CDN scan,
               game.json, CREDITS.md, cover & asset HTTP 200 checks)
             - All 12 game engineering handbooks (get_handbook + resources/read parity)
             - Starter, module, remix, experience, asset, and make_game studio tools
             - Adversarial sandbox/XSS/CSP security regressions
             - Viral "Play & Remix" share links (WIN-002): /create?template=..., ?remix=...,
               ?starter=..., ?maker=..., and /play/<slug> OG cards & remix links.

Uses `DNT: 1` and `X-MCP-Client: rsio-probe` headers so automated audits do not inflate
anonymous server usage counters, and honors HTTP 429 Retry-After headers gracefully.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import pathlib
import re
import struct
import sys
import time
import urllib.error
import urllib.request
import zipfile
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
MCP_URL = "https://arcade.fun/mcp"
BASE_URL = "https://arcade.fun"

REQUIRED_MANIFESTS = [
    "server.json",
    "glama.json",
    ".mcp.json",
    "mcp.json",
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    ".cursor-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
]

EXPECTED_LIVE_TOOLS = [
    "list_elements",
    "make_game",
    "guide",
    "list_starters",
    "get_starter",
    "list_templates",
    "get_template",
    "list_handbooks",
    "get_handbook",
    "validate_game",
    "list_modules",
    "get_module",
    "search_assets",
    "get_asset",
    "list_remixable",
    "get_source",
    "check_build",
    "set_remix",
    "list_experiences",
    "create_experience",
    "start_version",
    "upload_build",
    "set_entry",
    "set_logo",
    "set_cover",
    "set_trailer",
    "set_creator_wallet",
    "coin_launch_link",
    "experience_status",
    "submit_pull_request",
    "list_pull_requests",
    "get_pull_request",
    "review_pull_request",
    "set_pr_policy",
]

EXPECTED_HANDBOOKS = [
    "start",
    "brief",
    "genres",
    "3c",
    "feel",
    "stylization",
    "3d",
    "audio",
    "playable-ad",
    "gates",
    "rubric",
    "publish",
]

# Static safety patterns for template HTML/JS/CSS audits.
DISALLOWED_TEMPLATE_PATTERNS: dict[str, re.Pattern[str]] = {
    "external_script_src": re.compile(r'<script[^>]+src=["\'](?:https?:)?//', re.I),
    "external_stylesheet_href": re.compile(r'<link[^>]+href=["\'](?:https?:)?//', re.I),
    "external_fetch": re.compile(r'\bfetch\s*\(\s*["\']https?://', re.I),
    "eval_call": re.compile(r"\beval\s*\("),
    "new_function": re.compile(r"\bnew\s+Function\s*\("),
    "document_write": re.compile(r"\bdocument\.write\s*\("),
    "javascript_url": re.compile(r"javascript:", re.I),
    "top_navigation": re.compile(r"\b(?:window\.)?top\.location\b"),
    "unsanitized_url_params": re.compile(r"\blocation\.(?:search|hash)\b"),
}

TOOL_ROW_RE = re.compile(r"^\|\s*`([a-z0-9_]+)`\s*\|", re.M)


def parse_frontmatter(text: str) -> dict[str, Any]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise AssertionError("Missing YAML frontmatter block")
    raw = match.group(1)
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load(raw)
        if not isinstance(loaded, dict):
            raise AssertionError("Frontmatter must deserialize to a mapping")
        return loaded
    except ImportError:
        # Minimal fallback parser for environments without PyYAML.
        data: dict[str, Any] = {}
        current_key: str | None = None
        for line in raw.splitlines():
            if not line.strip():
                continue
            if line.startswith("  ") and current_key is not None:
                if isinstance(data[current_key], dict):
                    k, _, v = line.strip().partition(":")
                    data[current_key][k.strip()] = v.strip().strip('"').strip("'")
                else:
                    data[current_key] = (data[current_key] + " " + line.strip()).strip()
                continue
            k, _, v = line.partition(":")
            k = k.strip()
            v = v.strip()
            if v in (">-", "|", ">", "|-"):
                data[k] = ""
                current_key = k
            elif v == "":
                data[k] = {}
                current_key = k
            else:
                data[k] = v.strip('"').strip("'")
                current_key = None
        return data


def validate_offline(root: pathlib.Path = ROOT) -> dict[str, Any]:
    """Validate all manifests, icons, SKILL.md frontmatter, and README/SKILL consistency."""
    loaded: dict[str, Any] = {}
    errors: list[str] = []
    warnings: list[str] = []

    for rel in REQUIRED_MANIFESTS:
        p = root / rel
        if not p.is_file():
            errors.append(f"Missing required manifest: {rel}")
            continue
        try:
            loaded[rel] = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")

    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings}

    # 1. MCP Registry server.json (2025-12-11 schema)
    srv = loaded["server.json"]
    if not re.match(r"^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$", str(srv.get("name", ""))):
        errors.append("Invalid server.json name")
    if not (1 <= len(str(srv.get("description", ""))) <= 100):
        errors.append(f"server.json description length out of bounds (1..100): {len(str(srv.get('description', '')))}")
    if not (1 <= len(str(srv.get("title", ""))) <= 100):
        errors.append(f"server.json title length out of bounds (1..100): {len(str(srv.get('title', '')))}")
    if not isinstance(srv.get("icons"), list) or len(srv["icons"]) < 1:
        errors.append("Missing icons in server.json")
    remotes = srv.get("remotes") or []
    if not remotes or remotes[0].get("type") != "streamable-http" or remotes[0].get("url") != MCP_URL:
        errors.append(f"server.json remote must be streamable-http at {MCP_URL}")

    # 2. Glama ownership manifest
    glama = loaded["glama.json"]
    if glama.get("$schema") != "https://glama.ai/mcp/schemas/server.json":
        errors.append("glama.json $schema mismatch")
    if not isinstance(glama.get("maintainers"), list) or len(glama["maintainers"]) < 1:
        errors.append("glama.json requires at least one maintainer")

    # 3. Open Agent Plugins 1.0.0 strict schema
    ap = loaded["plugin.json"]
    allowed_ap = {
        "$schema",
        "name",
        "version",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "extensions",
    }
    extra_ap = set(ap.keys()) - allowed_ap
    if extra_ap:
        errors.append(f"Unexpected keys in plugin.json: {sorted(extra_ap)}")
    if ap.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        errors.append("plugin.json $schema mismatch")

    am = loaded["mcp.json"]
    if am.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json":
        errors.append("mcp.json $schema mismatch")
    if am.get("mcpServers", {}).get("arcade-fun", {}).get("type") != "streamable-http":
        errors.append("mcp.json must declare streamable-http transport")
    if am.get("mcpServers", {}).get("arcade-fun", {}).get("url") != MCP_URL:
        errors.append(f"mcp.json url must equal {MCP_URL}")

    dot_mcp = loaded[".mcp.json"]
    if dot_mcp.get("mcpServers", {}).get("arcade-fun", {}).get("url") != MCP_URL:
        errors.append(f".mcp.json url must equal {MCP_URL}")

    # 4. Cursor plugin + marketplace
    cp = loaded[".cursor-plugin/plugin.json"]
    if not set(cp.get("author", {}).keys()) <= {"name", "email"}:
        errors.append(".cursor-plugin/plugin.json author may only have name and email")
    if not (root / str(cp.get("logo", ""))).is_file():
        errors.append(f"Missing Cursor logo: {cp.get('logo')}")
    cm = loaded[".cursor-plugin/marketplace.json"]
    if cm.get("plugins", [{}])[0].get("name") != cp.get("name"):
        errors.append("Cursor marketplace plugin name mismatch")

    # 5. Claude Code plugin + marketplace
    clp = loaded[".claude-plugin/plugin.json"]
    clm = loaded[".claude-plugin/marketplace.json"]
    if not (clp.get("name") == clm.get("plugins", [{}])[0].get("name") == "arcade-fun"):
        errors.append("Claude plugin/marketplace name mismatch")
    if not str(clp.get("privacyPolicyUrl", "")).startswith("https://"):
        errors.append("Claude plugin.json must declare https privacyPolicyUrl")

    # 6. Codex plugin manifest
    cxp = loaded[".codex-plugin/plugin.json"]
    iface = cxp.get("interface", {})
    if not str(iface.get("privacyPolicyURL", "")).startswith("https://"):
        errors.append("Codex plugin.json interface.privacyPolicyURL must be https")
    if not (root / str(iface.get("logo", "")).lstrip("./")).is_file():
        errors.append(f"Missing Codex interface logo: {iface.get('logo')}")

    # 7. Cross-manifest version parity
    versions = {
        "server.json": srv.get("version"),
        "plugin.json": ap.get("version"),
        ".claude-plugin/plugin.json": clp.get("version"),
        ".claude-plugin/marketplace.json:metadata": clm.get("metadata", {}).get("version"),
        ".claude-plugin/marketplace.json:plugin": clm.get("plugins", [{}])[0].get("version"),
        ".cursor-plugin/plugin.json": cp.get("version"),
        ".codex-plugin/plugin.json": cxp.get("version"),
    }
    unique_versions = set(versions.values())
    if len(unique_versions) != 1 or None in unique_versions:
        errors.append(f"Version mismatch across manifests: {versions}")

    # 8. Icon integrity (valid PNG header + SVG root)
    png_path = root / "assets/icon.png"
    svg_path = root / "assets/icon.svg"
    if not png_path.is_file():
        errors.append("Missing assets/icon.png")
    else:
        raw_png = png_path.read_bytes()
        if raw_png[:8] != b"\x89PNG\r\n\x1a\n":
            errors.append("assets/icon.png does not have a valid PNG signature")
        elif len(raw_png) >= 24:
            w, h = struct.unpack(">II", raw_png[16:24])
            if w < 64 or h < 64:
                errors.append(f"assets/icon.png dimensions too small: {w}x{h}")
    if not svg_path.is_file():
        errors.append("Missing assets/icon.svg")
    else:
        svg_text = svg_path.read_text(encoding="utf-8")
        if "<svg" not in svg_text.lower() or "<script" in svg_text.lower():
            errors.append("assets/icon.svg must be a clean, script-free SVG")

    # 9. SKILL.md frontmatter + version parity + README/SKILL tool parity
    skill_md = root / "skills/arcade-fun/SKILL.md"
    readme_md = root / "README.md"
    if not skill_md.is_file():
        errors.append("Missing skills/arcade-fun/SKILL.md")
    else:
        skill_text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(skill_text)
        if fm.get("name") != "arcade-fun":
            errors.append(f"SKILL.md name mismatch: {fm.get('name')}")
        if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", str(fm.get("name", ""))):
            errors.append(f"Invalid SKILL.md name: {fm.get('name')}")
        desc = str(fm.get("description", ""))
        if not (1 <= len(desc) <= 1024):
            errors.append(f"SKILL.md description length invalid: {len(desc)}")
        skill_ver = (fm.get("metadata") or {}).get("version")
        if skill_ver != srv.get("version"):
            errors.append(f"SKILL.md metadata.version ({skill_ver}) != server.json version ({srv.get('version')})")

        skill_tools = TOOL_ROW_RE.findall(skill_text)
        if sorted(set(skill_tools)) != sorted(EXPECTED_LIVE_TOOLS):
            missing = sorted(set(EXPECTED_LIVE_TOOLS) - set(skill_tools))
            extra = sorted(set(skill_tools) - set(EXPECTED_LIVE_TOOLS))
            errors.append(f"SKILL.md tool table mismatch: missing={missing} extra={extra}")

        if "javascript:" in skill_text.lower():
            errors.append("Unexpected javascript: URI in SKILL.md")

    if not readme_md.is_file():
        errors.append("Missing README.md")
    else:
        readme_text = readme_md.read_text(encoding="utf-8")
        readme_tools = TOOL_ROW_RE.findall(readme_text)
        if sorted(set(readme_tools)) != sorted(EXPECTED_LIVE_TOOLS):
            missing = sorted(set(EXPECTED_LIVE_TOOLS) - set(readme_tools))
            extra = sorted(set(readme_tools) - set(EXPECTED_LIVE_TOOLS))
            errors.append(f"README.md tool table mismatch: missing={missing} extra={extra}")
        if "https://arcade.fun/create?template=" not in readme_text:
            errors.append("README.md should document viral Play & Remix deep-link URLs (/create?template=...)")
        if "javascript:" in readme_text.lower():
            errors.append("Unexpected javascript: URI in README.md")

    return {
        "ok": len(errors) == 0,
        "version": srv.get("version"),
        "manifests_checked": len(REQUIRED_MANIFESTS),
        "tools_documented": len(EXPECTED_LIVE_TOOLS),
        "errors": errors,
        "warnings": warnings,
    }


class LiveMcpClient:
    """Minimal Streamable HTTP JSON-RPC 2.0 client with polite rate-limit backoff."""

    def __init__(self, endpoint: str = MCP_URL, timeout: float = 35.0):
        self.endpoint = endpoint
        self.timeout = timeout
        self._req_id = 0

    def rpc(self, method: str, params: dict[str, Any] | None = None, *, retries: int = 4) -> dict[str, Any]:
        self._req_id += 1
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": self._req_id, "method": method}
        if params is not None:
            payload["params"] = params
        body = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "arcade-fun-mcp-audit/1.1.1 (rsio-probe)",
            "DNT": "1",
            "X-MCP-Client": "rsio-probe",
        }
        for attempt in range(retries):
            req = urllib.request.Request(self.endpoint, data=body, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    ct = resp.headers.get("Content-Type", "")
                    if "text/event-stream" in ct:
                        last_obj: dict[str, Any] | None = None
                        for line in raw.splitlines():
                            if line.startswith("data:"):
                                chunk = line[5:].strip()
                                if chunk:
                                    last_obj = json.loads(chunk)
                        if last_obj is None:
                            raise RuntimeError("Empty SSE response")
                        return last_obj
                    return json.loads(raw)
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt + 1 < retries:
                    ra = exc.headers.get("Retry-After")
                    exc.close()
                    wait = float(ra) if ra and ra.isdigit() else 15.0 * (attempt + 1)
                    time.sleep(min(wait, 65.0))
                    continue
                raise
        raise RuntimeError(f"Exceeded retries calling {method}")

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        res = self.rpc("tools/call", {"name": name, "arguments": arguments or {}})
        if "error" in res:
            return {"_rpc_error": res["error"], "_isError": True}
        result = res.get("result", {})
        is_err = bool(result.get("isError", False))
        texts = [c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"]
        joined = "\n".join(texts)
        try:
            parsed = json.loads(joined)
            if isinstance(parsed, dict):
                parsed["_isError"] = is_err
                return parsed
            return {"_data": parsed, "_isError": is_err}
        except json.JSONDecodeError:
            return {"_raw": joined, "_isError": is_err}


def _http_fetch(url: str, *, method: str = "GET", timeout: float = 20.0) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(
        url,
        method=method,
        headers={"User-Agent": "arcade-fun-mcp-audit/1.1.1", "DNT": "1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            data = b"" if method == "HEAD" else resp.read()
            return resp.status, headers, data
    except urllib.error.HTTPError as exc:
        headers = {k.lower(): v for k, v in exc.headers.items()}
        return exc.code, headers, exc.read()


def _zip_base64(files: dict[str, str | bytes]) -> str:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, content in files.items():
            zf.writestr(path, content.encode("utf-8") if isinstance(content, str) else content)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def audit_live(
    *,
    validate_all_templates: bool = False,
    heavy_sample_count: int = 3,
    check_assets: bool = True,
) -> dict[str, Any]:
    """Run live contract, template, handbook, sandbox security, and WIN-002 Play & Remix audits."""
    client = LiveMcpClient()
    errors: list[str] = []
    warnings: list[str] = []
    report: dict[str, Any] = {}

    # 1. MCP initialize & tools/list
    init = client.rpc(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "arcade-fun-mcp-audit", "version": "1.1.1"},
        },
    )
    server_info = init.get("result", {}).get("serverInfo", {})
    report["serverInfo"] = server_info
    if server_info.get("name") != "arcade.fun":
        errors.append(f"Unexpected serverInfo.name: {server_info}")

    tools_res = client.rpc("tools/list", {})
    tools = tools_res.get("result", {}).get("tools", [])
    live_tool_names = [t["name"] for t in tools]
    report["tools_count"] = len(live_tool_names)
    if sorted(live_tool_names) != sorted(EXPECTED_LIVE_TOOLS):
        errors.append(
            f"Live tool list drift: missing={sorted(set(EXPECTED_LIVE_TOOLS) - set(live_tool_names))} "
            f"extra={sorted(set(live_tool_names) - set(EXPECTED_LIVE_TOOLS))}"
        )
    for t in tools:
        schema = t.get("inputSchema")
        if not isinstance(schema, dict) or schema.get("type") != "object":
            errors.append(f"Tool {t['name']} missing valid object inputSchema")

    # 2. All 12 handbooks (resources/list + list_handbooks + get_handbook + resources/read parity)
    resources = client.rpc("resources/list", {}).get("result", {}).get("resources", [])
    lh = client.call_tool("list_handbooks")
    handbooks = lh.get("handbooks", [])
    report["handbooks_count"] = len(handbooks)
    if len(handbooks) != len(EXPECTED_HANDBOOKS) or len(resources) != len(EXPECTED_HANDBOOKS):
        errors.append(f"Expected {len(EXPECTED_HANDBOOKS)} handbooks/resources, got {len(handbooks)}/{len(resources)}")
    for h in handbooks:
        slug = h["slug"]
        uri = h["uri"]
        gh = client.call_tool("get_handbook", {"slug": slug})
        rr = client.rpc("resources/read", {"uri": uri})
        rr_text = (rr.get("result", {}).get("contents") or [{}])[0].get("text", "")
        gh_text = gh.get("markdown") or gh.get("content") or gh.get("_raw", "")
        if gh.get("_isError") or len(gh_text) < 100 or gh_text.strip() != rr_text.strip():
            errors.append(f"Handbook parity/content failure for {slug}")

    # 3. All open templates (REST shelf + MCP list_templates + static XSS/CDN scan + live QA/check_build)
    lt = client.call_tool("list_templates")
    templates = lt.get("templates", [])
    report["templates_count"] = len(templates)
    if len(templates) < 16:
        errors.append(f"Expected at least 16 open templates, got {len(templates)}")

    # Fetch full template sources via /api/remix/template:<id> for all templates (no heavy MCP quota burn)
    # and run live MCP validate_game + check_build on either all templates or a stratified sample.
    template_results = []
    webp_mime_warnings = 0
    heavy_indices = set(range(len(templates))) if validate_all_templates else set(
        sorted({0, len(templates) // 2, len(templates) - 1})[:heavy_sample_count]
    )

    for idx, t in enumerate(templates):
        tid = t["id"]
        st, _, raw_src = _http_fetch(f"{BASE_URL}/api/remix/template:{tid}")
        if st != 200:
            errors.append(f"Template source endpoint failed for {tid}: HTTP {st}")
            continue
        src = json.loads(raw_src.decode("utf-8"))
        files = src.get("files", {})

        # Verify required files & valid JSON
        if "index.html" not in files:
            errors.append(f"Template {tid} missing index.html")
        if "game.json" not in files:
            errors.append(f"Template {tid} missing game.json")
        else:
            try:
                json.loads(files["game.json"])
            except Exception as exc:
                errors.append(f"Template {tid} invalid game.json: {exc}")
        if not any(k.lower().endswith("credits.md") for k in files):
            errors.append(f"Template {tid} missing CREDITS.md")

        # Static zero-CDN & XSS/sandbox safety scan
        static_hits: dict[str, list[str]] = {}
        for fname, content in files.items():
            if not isinstance(content, str):
                continue
            for pname, pat in DISALLOWED_TEMPLATE_PATTERNS.items():
                if pat.search(content):
                    static_hits.setdefault(pname, []).append(fname)
        if static_hits:
            errors.append(f"Template {tid} tripped static security/sandbox scan: {static_hits}")

        # Cover & asset HTTP 200 check
        cover = t.get("cover", "")
        if check_assets and cover:
            cst, chdrs, _ = _http_fetch(BASE_URL + cover if cover.startswith("/") else cover, method="HEAD")
            if cst != 200:
                errors.append(f"Template {tid} cover failed: HTTP {cst} ({cover})")
            elif cover.endswith(".webp") and "image/webp" not in chdrs.get("content-type", ""):
                webp_mime_warnings += 1

        # Live MCP get_template + validate_game + check_build
        vg_ok = None
        cb_ok = None
        if idx in heavy_indices:
            gt = client.call_tool("get_template", {"template": tid})
            if gt.get("_isError") or "index.html" not in gt.get("files", {}):
                errors.append(f"MCP get_template failed for {tid}")
            vg = client.call_tool("validate_game", {"files": files, "orientation": t.get("orientation", "")})
            vg_ok = bool(vg.get("ok"))
            if not vg_ok:
                errors.append(f"MCP validate_game failed for template {tid}: {vg.get('summary')}")
            cb = client.call_tool("check_build", {"content_base64": _zip_base64(files), "filename": f"{tid}.zip"})
            cb_ok = bool(cb.get("ok")) and not cb.get("blocking")
            if not cb_ok:
                errors.append(f"MCP check_build failed for template {tid}: {cb.get('blocking')}")

        template_results.append({"id": tid, "orientation": t.get("orientation"), "vg_ok": vg_ok, "cb_ok": cb_ok})

    if webp_mime_warnings:
        warnings.append(
            f"{webp_mime_warnings}/{len(templates)} template .webp covers returned non-image/webp Content-Type "
            "(application/octet-stream with X-Content-Type-Options: nosniff)."
        )
    report["templates_audited"] = len(template_results)
    report["templates_heavy_verified"] = len(heavy_indices)

    # 4. Publish / Remix / Studio tools smoke check (non-mutating)
    elements = client.call_tool("list_elements")
    if elements.get("_isError") or not elements.get("modes"):
        errors.append("list_elements failed")
    made = client.call_tool("make_game", {})
    if made.get("_isError") or not str(made.get("openInStudio", "")).startswith(f"{BASE_URL}/create?maker="):
        errors.append(f"make_game returned invalid openInStudio: {made.get('openInStudio')}")
    starters = client.call_tool("list_starters")
    starter_items = starters.get("starters") or starters.get("templates") or []
    if starters.get("_isError") or len(starter_items) < 1:
        errors.append("list_starters failed")
    remixable = client.call_tool("list_remixable")
    if remixable.get("_isError") or len(remixable.get("templates", [])) < 16:
        errors.append("list_remixable failed")
    experiences = client.call_tool("list_experiences")
    games = experiences.get("games", [])
    report["live_experiences"] = len(games)
    if experiences.get("_isError") or len(games) < 1:
        errors.append("list_experiences failed")

    # 5. Adversarial security / sandboxing / path-traversal probes
    adv_cdn = client.call_tool(
        "validate_game",
        {
            "files": {
                "index.html": '<!doctype html><meta name="viewport" content="width=device-width">'
                '<script src="https://evil.example/x.js"></script><script>arcade.ready();</script>'
            },
            "playableAd": True,
        },
    )
    if adv_cdn.get("ok") is not False:
        errors.append("Adversarial probe failed: validate_game did not reject external CDN in playableAd mode")

    adv_syn = client.call_tool("validate_game", {"files": {"index.html": "<!doctype html><script>function bad( {</script>"}})
    if adv_syn.get("ok") is not False:
        errors.append("Adversarial probe failed: validate_game did not reject broken JS syntax")

    adv_trav = client.call_tool(
        "check_build",
        {
            "content_base64": _zip_base64({"../evil.html": "<h1>x</h1>", "index.html": "<h1>ok</h1>"}),
            "filename": "traversal.zip",
        },
    )
    if adv_trav.get("ok") is not False or not adv_trav.get("blocking"):
        errors.append("Adversarial probe failed: check_build did not block zip path traversal")

    adv_exe = client.call_tool(
        "check_build",
        {
            "content_base64": _zip_base64({"index.html": "<h1>ok</h1>", "drop.exe": b"MZ\x90\x00"}),
            "filename": "exe.zip",
        },
    )
    if adv_exe.get("ok") is not False or not adv_exe.get("blocking"):
        errors.append("Adversarial probe failed: check_build did not block .exe binary")

    bad_tpl = client.call_tool("get_template", {"template": "../../etc/passwd"})
    if not bad_tpl.get("_isError"):
        errors.append("Adversarial probe failed: get_template did not reject path traversal")

    bad_hb = client.call_tool("get_handbook", {"slug": "../../etc/passwd"})
    if not bad_hb.get("_isError"):
        errors.append("Adversarial probe failed: get_handbook did not reject path traversal")

    # 6. HTTP CSP / Sandbox / Viral "Play & Remix" Share Links (WIN-002)
    share_urls = [
        f"{BASE_URL}/",
        f"{BASE_URL}/create?template={templates[0]['id']}",
        f"{BASE_URL}/create?remix=template:{templates[-1]['id']}",
        f"{BASE_URL}/create?starter=first-game",
        str(made.get("openInStudio", f"{BASE_URL}/create")),
        f"{BASE_URL}/play/fishy",
    ]
    for url in share_urls:
        st, hdrs, body = _http_fetch(url)
        if st != 200:
            errors.append(f"Share/Studio URL failed: HTTP {st} ({url})")
            continue
        csp = hdrs.get("content-security-policy", "")
        if "object-src 'none'" not in csp or "frame-ancestors 'none'" not in csp:
            errors.append(f"Missing strict CSP directives on {url}")
        if hdrs.get("x-content-type-options", "").lower() != "nosniff":
            errors.append(f"Missing X-Content-Type-Options: nosniff on {url}")
        if url.endswith("/play/fishy"):
            html_body = body.decode("utf-8", errors="replace")
            if 'property="og:image"' not in html_body or 'name="twitter:card"' not in html_body:
                errors.append("Missing OG/Twitter share card metadata on /play/fishy")
            if 'id="gameRemixLink"' not in html_body:
                errors.append("Missing #gameRemixLink on /play/fishy")
            og_m = re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', html_body)
            if og_m:
                ost, ohdrs, _ = _http_fetch(og_m.group(1), method="HEAD")
                if ost != 200 or "image/" not in ohdrs.get("content-type", ""):
                    errors.append(f"OG share image failed: HTTP {ost} {ohdrs.get('content-type')} ({og_m.group(1)})")

    # Verify hosted game sandbox origin isolation (games.rcade.fun)
    first_game_url = next((g.get("url") for g in games if g.get("url")), None)
    if first_game_url:
        gst, ghdrs, _ = _http_fetch(first_game_url, method="HEAD")
        if gst != 200:
            errors.append(f"Hosted sandbox game URL failed: HTTP {gst} ({first_game_url})")
        else:
            gcsp = ghdrs.get("content-security-policy", "")
            if "frame-ancestors https://arcade.fun" not in gcsp or "form-action 'none'" not in gcsp:
                errors.append(f"Sandbox origin CSP missing strict framing/form restrictions: {gcsp}")
            if ghdrs.get("x-robots-tag", "").lower() != "noindex":
                errors.append("Sandbox origin missing X-Robots-Tag: noindex")

    report["ok"] = len(errors) == 0
    report["errors"] = errors
    report["warnings"] = warnings
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Arcade.fun MCP manifests, templates, security & share links.")
    parser.add_argument("--offline", action="store_true", help="Run offline manifest, icon, and doc parity checks.")
    parser.add_argument("--live", action="store_true", help="Run live MCP, template, sandbox, and share-link checks.")
    parser.add_argument("--all-templates", action="store_true", help="Run heavy MCP validate_game/check_build on every template (respects 429 Retry-After).")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    if not args.offline and not args.live:
        args.offline = True

    out: dict[str, Any] = {}
    ok = True
    if args.offline:
        out["offline"] = validate_offline()
        ok = ok and out["offline"]["ok"]
    if args.live:
        out["live"] = audit_live(validate_all_templates=args.all_templates)
        ok = ok and out["live"]["ok"]

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        for section, res in out.items():
            status = "PASS" if res["ok"] else "FAIL"
            print(f"[{status}] {section}: {json.dumps({k: v for k, v in res.items() if k not in ('errors', 'warnings')})}")
            for w in res.get("warnings", []):
                print(f"  WARN: {w}")
            for e in res.get("errors", []):
                print(f"  ERROR: {e}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
