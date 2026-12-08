# CaféDMC

Sistema de pedidos de una cafetería, hecho con agentes de IA: dos servicios FastAPI (pedidos y
clientes, y catálogo), una pantalla en Streamlit y una base SQLite. Incluye tres servidores MCP
(archivos, base de datos y contexto con RAG) para que un agente trabaje sobre el proyecto.

Proyecto final individual · Jose Bustamante.

## Dónde encontrar cada cosa

| Qué | Dónde |
|---|---|
| **Demo de punta a punta** (secuencia de capturas) | [`docs/demo.md`](docs/demo.md) |
| Bitácora de las 5 sesiones, con capturas fechadas | [`docs/bitacora.md`](docs/bitacora.md) (índice por sesión al inicio) |
| Instrucciones para agentes: comandos, arquitectura y reglas | [`AGENTS.md`](AGENTS.md) (y [`CLAUDE.md`](CLAUDE.md)) |
| Diagramas C4 (niveles 1 a 3) y modelo de datos (ER) | [`docs/arquitectura.md`](docs/arquitectura.md) |
| Decisiones de arquitectura (ADR) | [`docs/adr/`](docs/adr/README.md) |
| Servidores MCP | [`mcp_servers/`](mcp_servers/): `fs_server.py` (archivos), `db_server.py` (base de datos), `rag_server.py` (contexto) |
| RAG: índice y búsqueda | [`rag/indexar.py`](rag/indexar.py) y [`rag/buscar.py`](rag/buscar.py) |
| Evaluación del RAG (acierto@1 y acierto@3) | [`docs/bitacora.md`](docs/bitacora.md), Sesión 5 |

## Probarlo

Requisitos: Python 3.11 a 3.14, Poetry y, para el RAG, [Ollama](https://ollama.com) con el modelo
`nomic-embed-text`. En Windows, clona en una ruta corta (por ejemplo `C:\dev\cafe-dmc`).

```text
poetry install --with rag
poetry run python scripts/crear_db.py
poetry run pytest -q
poetry run ruff check .
```

- **Levantar los servicios y la pantalla:** [`AGENTS.md`](AGENTS.md), sección 3.
- **Servidores MCP para el agente:**
  1. `poetry run python scripts/configurar_mcp.py` genera la configuración.
  2. `ollama pull nomic-embed-text` y `poetry run python rag/indexar.py` crean el índice del RAG.
  3. `poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py` prueba un servidor sin
     agente.
