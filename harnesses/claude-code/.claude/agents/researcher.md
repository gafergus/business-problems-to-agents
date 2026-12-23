<!-- COMPILED FROM config/harness.yaml (hash=46a27817894128a5) -->
---
name: researcher
description: Read-only codebase, documentation, and MCP directory investigator
access_tier: read-only
---

# Subagent: researcher

- **Role:** Read-only codebase, documentation, and MCP directory investigator
- **Access Tier:** `read-only`
- **Allowed Tools:** `read_file, grep, git_log, web_fetch`
- **Required Handoff Output:** Structured findings with exact file paths, line numbers, and citations.
