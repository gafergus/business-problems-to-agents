"""Durable SQLite + FTS5 Long-Term Episodic Memory Store for AI Agents.

Demonstrates connecting agents to long-term storage with:
- Automatic PII/secret redaction before write
- Provenance tags (entity_id, source_event_id, policy_hash, timestamp_utc)
- Fast BM25 full-text search via SQLite FTS5
"""

from __future__ import annotations

import datetime as dt
import re
import sqlite3
from pathlib import Path
from typing import Any


_REDACT = [
    (re.compile(r"\b\d{2}-\d{7}\b"), "[TAXID_REDACTED]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN_REDACTED]"),
    (re.compile(r"\bACCT-\d{8,12}\b"), "[BANK_REDACTED]"),
]


def _sanitize(text: str) -> str:
    out = text
    for pat, repl in _REDACT:
        out = pat.sub(repl, out)
    return out


class LongTermMemoryStore:
    """SQLite + FTS5 persistent episodic memory for cross-session agent recall."""

    def __init__(self, db_path: str | Path = "runs/long_term_memory.sqlite") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity_id TEXT NOT NULL,
                    source_event_id TEXT NOT NULL,
                    tags TEXT NOT NULL,
                    content TEXT NOT NULL,
                    policy_hash TEXT NOT NULL,
                    timestamp_utc TEXT NOT NULL,
                    scope TEXT NOT NULL DEFAULT 'repo',
                    provenance TEXT NOT NULL DEFAULT 'manual',
                    expires_at TEXT
                )
                """
            )
            # Safe migration for pre-v3.0 SQLite databases
            cols = {r[1] for r in conn.execute("PRAGMA table_info(memories)").fetchall()}
            if "scope" not in cols:
                conn.execute("ALTER TABLE memories ADD COLUMN scope TEXT NOT NULL DEFAULT 'repo'")
            if "provenance" not in cols:
                conn.execute("ALTER TABLE memories ADD COLUMN provenance TEXT NOT NULL DEFAULT 'manual'")
            if "expires_at" not in cols:
                conn.execute("ALTER TABLE memories ADD COLUMN expires_at TEXT")
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                    entity_id, tags, content, content='memories', content_rowid='id'
                )
                """
            )
            conn.execute(
                """
                CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
                    INSERT INTO memories_fts(rowid, entity_id, tags, content)
                    VALUES (new.id, new.entity_id, new.tags, new.content);
                END
                """
            )

    def remember(
        self,
        entity_id: str,
        content: str,
        tags: list[str] | None = None,
        source_event_id: str = "manual",
        policy_hash: str = "v1",
        scope: str = "repo",
        provenance: str = "manual",
        ttl_seconds: int | None = None,
    ) -> dict[str, Any]:
        clean_content = _sanitize(content)
        tag_str = ",".join(tags or [])
        now = dt.datetime.now(dt.timezone.utc)
        ts = now.isoformat()
        expires_at = (now + dt.timedelta(seconds=ttl_seconds)).isoformat() if ttl_seconds is not None else None
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO memories (entity_id, source_event_id, tags, content, policy_hash, timestamp_utc, scope, provenance, expires_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (entity_id, source_event_id, tag_str, clean_content, policy_hash, ts, scope, provenance, expires_at),
            )
            mem_id = cur.lastrowid
        return {
            "id": mem_id,
            "entity_id": entity_id,
            "source_event_id": source_event_id,
            "tags": tags or [],
            "content": clean_content,
            "policy_hash": policy_hash,
            "timestamp_utc": ts,
            "scope": scope,
            "provenance": provenance,
            "expires_at": expires_at,
        }

    def recall(self, query: str, limit: int = 5, scope: str | None = None, include_expired: bool = False) -> list[dict[str, Any]]:
        safe_q = re.sub(r"[^a-zA-Z0-9_\s]", " ", query).strip()
        if not safe_q:
            return []
        now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
        where_clauses = ["memories_fts MATCH ?"]
        params: list[Any] = [safe_q]
        if scope:
            where_clauses.append("m.scope = ?")
            params.append(scope)
        if not include_expired:
            where_clauses.append("(m.expires_at IS NULL OR m.expires_at > ?)")
            params.append(now_iso)
        params.append(limit)
        sql = (
            "SELECT m.id, m.entity_id, m.source_event_id, m.tags, m.content, m.policy_hash, "
            "m.timestamp_utc, m.scope, m.provenance, m.expires_at "
            "FROM memories_fts f JOIN memories m ON m.id = f.rowid "
            f"WHERE {' AND '.join(where_clauses)} "
            "ORDER BY bm25(memories_fts) LIMIT ?"
        )
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
        return [
            {
                "id": r[0],
                "entity_id": r[1],
                "source_event_id": r[2],
                "tags": [t for t in r[3].split(",") if t],
                "content": r[4],
                "policy_hash": r[5],
                "timestamp_utc": r[6],
                "scope": r[7],
                "provenance": r[8],
                "expires_at": r[9],
            }
            for r in rows
        ]
