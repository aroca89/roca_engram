# roca_engram — Memoria Persistente para el Ecosistema roca_AiHub

Sistema de memoria persistente que permite a los agentes IA recordar decisiones, convenciones y contexto entre sesiones. Todos los agentes del equipo leen y escriben en la misma base de datos SQLite, compartiendo conocimiento. Parte del ecosistema **roca_AiHub**.

Equivalente a [Engram](https://github.com/Gentleman-Programming/engram) del ecosistema Gentleman-Programming.

## El problema que resuelve

Sin memoria, cada vez que abres el agente IA empieza de cero:
- No recuerda que usáis REFramework para procesos transaccionales
- No sabe cuáles son vuestros estándares de nombres
- Olvida las decisiones técnicas tomadas en sesiones anteriores

Con `roca_engram`, el agente recuerda todo lo que le has enseñado.

## Tipos de memoria

| Tipo | Para qué | Ejemplo |
|---|---|---|
| `decision` | Decisiones técnicas del equipo | "Usamos REFramework para todos los procesos con cola" |
| `convention` | Convenciones y estándares | "Variables: camelCase con prefijo de tipo" |
| `project` | Contexto de proyectos activos | "FacturacionProcess está en UAT, versión 2.1.0" |
| `reference` | Referencias a recursos externos | "Los procesos de SAP están en el repo SAP-Processes" |

## Instalación

```bash
pip install roca-engram
roca-engram start        # Arranca el servidor en localhost:7437
```

### Como servicio (Windows)
```powershell
.\scripts\install.ps1
```

## API REST

El servidor expone una API local en `http://localhost:7437`:

```bash
# Guardar memoria
POST /memory
{"type": "convention", "content": "Variables: camelCase con prefijo de tipo", "tags": ["uipath", "naming"]}

# Buscar
GET /memory/search?q=variables+uipath

# Obtener por ID
GET /memory/abc123

# Eliminar
DELETE /memory/abc123
```

## Integración con agentes

### Claude Code
Añadir a `CLAUDE.md`:
```markdown
## Memoria persistente
Tienes acceso a roca_engram en localhost:7437.
Antes de responder sobre convenciones o decisiones técnicas, consulta la memoria.
Cuando el usuario tome una decisión importante, guárdala con POST /memory.
```

### OpenCode / Copilot
Ver carpeta `plugins/` para instrucciones específicas de cada agente.

## Estructura

```
roca_engram/
├── cmd/roca-engram/    # Servidor (FastAPI + uvicorn)
├── internal/
│   ├── store/          # SQLite
│   ├── search/         # Búsqueda full-text
│   └── api/            # Endpoints REST
└── plugins/            # Instrucciones por agente
```
