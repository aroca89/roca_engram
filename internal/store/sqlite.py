"""
sqlite.py — Persistencia SQLite para roca_engram.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class EngramStore:
    def __init__(self, db_path: Optional[Path] = None):
        default_path = Path.home() / ".roca" / "engram" / "engram.db"
        self.db_path = Path(db_path) if db_path else default_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '[]',
                    project TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_memories_created_at ON memories(created_at DESC)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_memories_type_project ON memories(type, project)"
            )
            conn.commit()
        finally:
            conn.close()

    def save_memory(
        self,
        memory_type: str,
        content: str,
        tags: Optional[list[str]] = None,
        project: Optional[str] = None,
    ) -> dict[str, Any]:
        memory_id = str(uuid.uuid4())
        created_at = _utc_now_iso()
        tags_value = tags or []

        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT INTO memories (id, type, content, tags, project, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    memory_id,
                    memory_type,
                    content,
                    json.dumps(tags_value, ensure_ascii=False),
                    project,
                    created_at,
                ),
            )
            conn.commit()
        finally:
            conn.close()

        return {
            "id": memory_id,
            "type": memory_type,
            "content": content,
            "tags": tags_value,
            "project": project,
            "created_at": created_at,
        }

    def get_memory(self, memory_id: str) -> Optional[dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT id, type, content, tags, project, created_at FROM memories WHERE id = ?",
                (memory_id,),
            ).fetchone()
        finally:
            conn.close()

        return self._row_to_dict(row) if row else None

    def delete_memory(self, memory_id: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()

    def search_memory(
        self,
        q: str,
        memory_type: Optional[str] = None,
        project: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        sql = "SELECT id, type, content, tags, project, created_at FROM memories WHERE 1=1"
        params: list[Any] = []

        query = (q or "").strip()
        if query:
            sql += " AND LOWER(content) LIKE ?"
            params.append(f"%{query.lower()}%")
        if memory_type:
            sql += " AND type = ?"
            params.append(memory_type)
        if project:
            sql += " AND project = ?"
            params.append(project)

        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 200)))

        conn = self._connect()
        try:
            rows = conn.execute(sql, params).fetchall()
        finally:
            conn.close()

        return [self._row_to_dict(row) for row in rows]

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        tags_raw = row["tags"] if row["tags"] else "[]"
        try:
            tags = json.loads(tags_raw)
        except json.JSONDecodeError:
            tags = []

        return {
            "id": row["id"],
            "type": row["type"],
            "content": row["content"],
            "tags": tags,
            "project": row["project"],
            "created_at": row["created_at"],
        }
