"""
fulltext.py — Búsqueda de memorias para roca_engram.
"""

from __future__ import annotations

from typing import Optional

from internal.store.sqlite import EngramStore


class FullTextSearch:
    def __init__(self, store: EngramStore):
        self.store = store

    def search(
        self,
        q: str,
        memory_type: Optional[str] = None,
        project: Optional[str] = None,
        limit: int = 50,
    ):
        return self.store.search_memory(
            q=q,
            memory_type=memory_type,
            project=project,
            limit=limit,
        )
