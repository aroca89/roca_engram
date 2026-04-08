"""
server.py — API REST de roca_engram.

Expone los endpoints para guardar, buscar y eliminar memorias.
"""

from __future__ import annotations
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from internal.search.fulltext import FullTextSearch
from internal.store.sqlite import EngramStore

app = FastAPI(
    title="roca_engram",
    description="Servidor de memoria persistente para el ecosistema roca_AiHub",
    version="0.1.0",
)


class MemoryCreate(BaseModel):
    type: str  # decision | convention | project | reference
    content: str
    tags: list[str] = []
    project: Optional[str] = None


class Memory(BaseModel):
    id: str
    type: str
    content: str
    tags: list[str]
    project: Optional[str]
    created_at: str


class DeleteResponse(BaseModel):
    id: str
    deleted: bool


store = EngramStore()
search_engine = FullTextSearch(store)


@app.get("/health")
def health():
    """Comprueba que el servidor está en ejecución."""
    return {"status": "ok", "service": "roca_engram"}


@app.post("/memory", response_model=Memory, status_code=201)
def save_memory(memory: MemoryCreate):
    """Guarda una nueva memoria."""
    saved = store.save_memory(
        memory_type=memory.type,
        content=memory.content,
        tags=memory.tags,
        project=memory.project,
    )
    return Memory(**saved)


@app.get("/memory/search")
def search_memory(q: str, type: Optional[str] = None, project: Optional[str] = None):
    """Busca memorias por texto y filtros opcionales."""
    results = search_engine.search(q=q, memory_type=type, project=project)
    return results


@app.get("/memory/{memory_id}", response_model=Memory)
def get_memory(memory_id: str):
    """Obtiene una memoria por su ID."""
    memory = store.get_memory(memory_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Memoria no encontrada")
    return Memory(**memory)


@app.delete("/memory/{memory_id}", response_model=DeleteResponse)
def delete_memory(memory_id: str):
    """Elimina una memoria por su ID."""
    deleted = store.delete_memory(memory_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Memoria no encontrada")
    return DeleteResponse(id=memory_id, deleted=True)
