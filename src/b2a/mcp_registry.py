"""Live Foundation MCP Directory Sync & Tiered Recommendation Engine.

Queries the official public Model Context Protocol Registry API
(`https://registry.modelcontextprotocol.io/v0/servers?limit=30`) when online,
caches results locally to `harnesses/shared/mcp_registry_cache.json`, and merges
them with curated Tier 0 / Tier 1 / Tier 2 least-privilege classifications.
Falls back cleanly to the curated foundation catalog when offline.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.request
from pathlib import Path
from typing import Any


OFFICIAL_MCP_REGISTRY_URL = "https://registry.modelcontextprotocol.io/v0/servers?limit=30"

CURATED_FOUNDATION_DIRECTORY: list[dict[str, Any]] = [
    {"name": "modelcontextprotocol/git", "provider": "Anthropic Official", "category": "vcs", "tier": "Tier 0 (Read-Only)", "description": "Inspect git diffs, history, and commit provenance."},
    {"name": "github/github-mcp-server", "provider": "GitHub Official", "category": "vcs", "tier": "Tier 2 (Human-Gated Write)", "description": "PR reviews, issues, CI checks, and gated release workflows."},
    {"name": "modelcontextprotocol/sqlite", "provider": "Anthropic Official", "category": "storage", "tier": "Tier 0/1 (Local Redacted)", "description": "Query SQLite audit ledgers and FTS5 episodic memory."},
    {"name": "modelcontextprotocol/postgres", "provider": "Anthropic Official", "category": "storage", "tier": "Tier 0 (Read-Only SELECT)", "description": "Read-only Postgres analytics and pgvector semantic recall."},
    {"name": "modelcontextprotocol/memory", "provider": "Anthropic Official", "category": "memory", "tier": "Tier 1 (Scoped Local Write)", "description": "Cross-session entity knowledge graph memory."},
    {"name": "modelcontextprotocol/fetch", "provider": "Anthropic Official", "category": "web", "tier": "Tier 0 (Untrusted Data)", "description": "Fetch external API docs and regulatory bulletins."},
    {"name": "microsoft/playwright-mcp", "provider": "Microsoft Official", "category": "qa", "tier": "Tier 2 (Human-Gated)", "description": "End-to-end browser QA for interactive Web Consoles."},
    {"name": "modelcontextprotocol/sequential-thinking", "provider": "Anthropic Official", "category": "reasoning", "tier": "Tier 0 (Local)", "description": "Structured multi-step architectural decomposition."},
]


def _classify_tier(name: str, desc: str) -> str:
    low = f"{name} {desc}".lower()
    if any(k in low for k in ("write", "github", "slack", "email", "stripe", "playwright", "deploy", "aws")):
        return "Tier 2 (Human-Gated)"
    if any(k in low for k in ("memory", "filesystem", "sqlite")):
        return "Tier 1 (Scoped Local Write)"
    return "Tier 0 (Read-Only)"


def sync_mcp_registry(
    cache_path: Path = Path("harnesses/shared/mcp_registry_cache.json"),
    allow_network: bool = True,
    timeout_sec: int = 6,
) -> dict[str, Any]:
    """Fetch live official MCP registry entries and merge with curated foundation directory."""
    live_entries: list[dict[str, Any]] = []
    source = "curated-foundation-catalog"

    if allow_network:
        try:
            req = urllib.request.Request(
                OFFICIAL_MCP_REGISTRY_URL,
                headers={"User-Agent": "business-problems-to-agents/2.0"},
            )
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            items = raw.get("servers", raw) if isinstance(raw, dict) else raw
            if isinstance(items, list):
                for item in items[:25]:
                    srv = item.get("server", item) if isinstance(item, dict) else {}
                    name = str(srv.get("name", "")).strip()
                    desc = str(srv.get("description", "")).strip()
                    if name:
                        live_entries.append(
                            {
                                "name": name,
                                "provider": "Official MCP Registry",
                                "category": "registry",
                                "tier": _classify_tier(name, desc),
                                "description": desc[:140],
                            }
                        )
                if live_entries:
                    source = f"live:{OFFICIAL_MCP_REGISTRY_URL}"
        except Exception:
            pass

    seen = {e["name"] for e in CURATED_FOUNDATION_DIRECTORY}
    merged = list(CURATED_FOUNDATION_DIRECTORY) + [e for e in live_entries if e["name"] not in seen]

    payload = {
        "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": source,
        "total_servers": len(merged),
        "live_count": len(live_entries),
        "servers": merged,
    }
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def search_mcp_directory(
    keywords: list[str],
    cache_path: Path = Path("harnesses/shared/mcp_registry_cache.json"),
) -> list[dict[str, Any]]:
    """Search cached/curated foundation MCP directory by keyword."""
    if cache_path.exists():
        servers = json.loads(cache_path.read_text(encoding="utf-8")).get("servers", CURATED_FOUNDATION_DIRECTORY)
    else:
        servers = CURATED_FOUNDATION_DIRECTORY
    kws = [k.lower().strip() for k in keywords if k.strip()]
    if not kws:
        return servers[:8]
    hits = []
    for s in servers:
        hay = f"{s.get('name','')} {s.get('category','')} {s.get('description','')}".lower()
        if any(k in hay for k in kws):
            hits.append(s)
    return hits


def main() -> None:
    p = argparse.ArgumentParser(description="Sync & search the Official Foundation MCP Directory.")
    p.add_argument("--cache", type=Path, default=Path("harnesses/shared/mcp_registry_cache.json"))
    p.add_argument("--offline", action="store_true")
    p.add_argument("--search", nargs="*", default=None)
    args = p.parse_args()

    if args.search is not None:
        hits = search_mcp_directory(args.search, cache_path=args.cache)
        print(json.dumps(hits, indent=2))
        return

    res = sync_mcp_registry(cache_path=args.cache, allow_network=not args.offline)
    print(f"Synced MCP Registry ({res['source']}): {res['total_servers']} total servers ({res['live_count']} live) -> {args.cache}")


if __name__ == "__main__":
    main()
