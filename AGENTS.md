# AGENTS.md — CaféDMC

## 1. Qué es el sistema
CaféDMC es el sistema de pedidos de una cafetería: dos servicios FastAPI (pedidos y clientes, y
catálogo), pantalla en Streamlit y base SQLite.
El proyecto se gestiona con Poetry en modo sin paquete (`package-mode = false`).

## 2. Comandos (siempre con Poetry)
- Instalar dependencias: `poetry install --with rag`. El grupo `rag` (chromadb y ollama) es
  opcional, pero lo necesitan el RAG, el MCP `cafe-contexto` y `tests/test_rag.py`. En Windows, clona en una ruta corta (por ejemplo
  `C:\dev\cafe-dmc`) o activa las rutas largas: streamlit trae archivos que pasan los 260
  caracteres y la instalación falla con `FileNotFoundError`.
- Pruebas: `poetry run pytest -q`
- Estilo: `poetry run ruff check .`
- Activar los hooks de pre-commit (una vez por clon): `poetry run pre-commit install`
- Correr los hooks a mano sobre todo el repo: `poetry run pre-commit run --all-files`

## 3. Levantar el sistema
Desde la raíz del repo, en este orden. Los pasos 2, 3 y 4 quedan corriendo: cada uno en su
propia terminal.

1. **Crear la base** `data/cafe.db` con datos de prueba (una vez; si ya existe, no la vuelve a
   llenar y solo aplica lo nuevo del esquema):
   `poetry run python scripts/crear_db.py`
   Para borrarla y empezar de cero: `poetry run python scripts/crear_db.py --reset`
2. **Catálogo**, puerto 8001:
   `poetry run uvicorn app.catalogo_main:app --port 8001 --reload`
3. **API de pedidos y clientes**, puerto 8000 (necesita el catálogo para crear pedidos):
   `poetry run uvicorn app.main:app --port 8000 --reload`
4. **Pantalla Streamlit** (necesita los dos servicios):
   `poetry run streamlit run ui/streamlit_app.py`

Comprobar:
- `http://localhost:8001/salud` y `http://localhost:8000/salud` responden `{"estado": "ok"}`.
- Swagger: `http://localhost:8001/docs` (catálogo) y `http://localhost:8000/docs` (pedidos y clientes).
- Pantalla: `http://localhost:8501`.

Variables opcionales: `CAFE_DB` (ruta de la base), `CAFE_CATALOGO_URL` (catálogo que usa la API
de pedidos), `CAFE_API` y `CAFE_CATALOGO_API` (servicios que usa la pantalla).

## 4. Arquitectura
- `app/` — código de los dos servicios FastAPI.
- `ui/` — pantalla Streamlit.
- `tests/` — pruebas con pytest.
- `scripts/` — scripts de apoyo (inicializar la base, configurar y probar MCP, hook de git).
- `db/` — esquema y migraciones SQL de SQLite.
- `docs/adr/` — decisiones de arquitectura (ADR).
- `mcp_servers/` — servidores MCP; `rag/` — índice y búsqueda del RAG.

**Estructura actual: un archivo por contexto.** Cada archivo tiene juntos el router, las reglas y
el SQL de su contexto (diagrama «estado actual» en `docs/arquitectura.md`):

| Archivo | Contexto | Tablas de las que es dueño |
|---|---|---|
| `app/catalogo.py` | Catálogo: productos, stock, descontar y devolver | `productos`, `categorias` |
| `app/pedidos.py` | Pedidos: crear (con compensación), consultar, cambiar estado (`TRANSICIONES`) | `pedidos`, `detalle_pedido` |
| `app/clientes.py` | Clientes: datos y «Mis pedidos» | `clientes` |
| `app/catalogo_cliente.py` | Cliente HTTP del catálogo que usa Pedidos | — |
| `app/modelos.py` | Modelos Pydantic de entrada y salida | — |
| `app/db.py` | Conexión a SQLite (una por petición) | — |

**Objetivo ([ADR-0002](docs/adr/0002-estilo-arquitectura.md)), todavía no hecho:** separar cada
contexto en una carpeta (`app/catalogo/`, `app/pedidos/`) con `router.py`, `schemas.py`,
`servicio.py` y `repositorio.py`. Hasta que se haga esa separación, el código nuevo sigue el estilo
del archivo que se toca. No hay que crear `servicio.py` ni `repositorio.py` sueltos para un solo
cambio.

El catálogo corre como servicio propio ([ADR-0003](docs/adr/0003-separar-catalogo-como-servicio.md)):
- Catálogo, puerto 8001 (`app/catalogo_main.py`): dueño de `productos` y `categorias`.
- Pedidos y clientes, puerto 8000 (`app/main.py`): no sirve `/productos`.
- Pedidos usa el catálogo **solo por HTTP**, con `app/catalogo_cliente.py` (URL en
  `CAFE_CATALOGO_URL`). Nunca importa `app/catalogo.py` ni hace SQL sobre sus tablas.
- Si pedidos descuenta stock y algo falla después, debe devolverlo (compensación); no hay
  transacción común entre los dos servicios.

Reglas de conexión (se cumplen hoy y siguen valiendo después de la separación):
- Cada tabla tiene un solo archivo dueño (tabla de arriba), y solo él hace SQL sobre ella.
  Excepción conocida: `crear_pedido` en `app/pedidos.py` hace `SELECT 1 FROM clientes` para
  comprobar que el cliente existe. Lo correcto es pedírselo a `app/clientes.py`; queda pendiente.
- Un módulo usa a otro por sus funciones públicas dentro del mismo servicio (por ejemplo,
  `clientes.py` llama a `pedidos.listar_por_cliente`) o por HTTP entre servicios (por ejemplo,
  Pedidos descuenta stock con `POST /productos/{id}/descontar` del catálogo).
- Las reglas de negocio van en el archivo del contexto dueño, nunca en la pantalla.
- La pantalla Streamlit solo llama a los servicios por HTTP (`CAFE_API` y `CAFE_CATALOGO_API`);
  no importa código de `app/`.

## 5. Reglas
- Las dependencias se agregan solo con `poetry add` (desarrollo: `poetry add --group dev`).
  No edites a mano `pyproject.toml` ni `poetry.lock` para agregar paquetes, y no uses `pip install`.
- Todo SQL va parametrizado (`?` o parámetros con nombre). Nunca armes SQL con f-strings,
  `%` ni concatenación de valores.
- Cada endpoint nuevo o modificado lleva al menos una prueba en `tests/`.
- No leas, abras ni muestres `.env` ni nada dentro de `data/`.
- Antes de terminar un cambio, `poetry run pytest -q` y `poetry run ruff check .` deben pasar.
- Los commits pasan por pre-commit (ruff, ver `.pre-commit-config.yaml`). Si un hook falla,
  corrige el código y vuelve a hacer commit; nunca uses `git commit --no-verify` ni desactives hooks.
  Al actualizar ruff en `poetry.lock`, actualiza también su `rev` en `.pre-commit-config.yaml`.

## 6. Glosario
- **Pedido** — solicitud de un cliente a la cafetería; agrupa uno o más ítems y tiene un estado.
- **Ítem** — línea de un pedido: un producto del menú con su cantidad y precio unitario.
- **Stock** — cantidad disponible de un producto; limita qué ítems se pueden pedir.
- **Cliente** — persona que hace el pedido.
- **Estado del pedido** — etapa en la que está el pedido. Valores posibles:
  - `pendiente` — creado, aún sin pagar.
  - `pagado` — pago registrado; listo para preparar y entregar.
  - `entregado` — entregado al cliente. Estado final.
  - `anulado` — cancelado antes de la entrega. Estado final.

  Flujo: `pendiente` → `pagado` → `entregado`; `pendiente` o `pagado` → `anulado`.

## Herramientas MCP
- cafe-archivos: lee y busca archivos del proyecto (sin .env/.git/data) y guarda notas nuevas
  en `docs/notas/` con `guardar_nota` (no sobrescribe ni escribe en otra carpeta).
- Probar sin agente: `poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py`
- Regenerar configuración: `poetry run python scripts/configurar_mcp.py`

- cafe-db: consultas SELECT (máx. 50 filas), `ventas_por_producto` (nombre, unidades e
  ingresos, sin anulados), esquema en esquema://cafe,
  crear_pedido y anular_pedido (motivo de 10+ caracteres) vía API (requiere uvicorn).
  consulta_sql enmascara los emails. Todo queda en logs/auditoria.jsonl.

- cafe-contexto: buscar_codigo(consulta) busca por significado en código y docs.
  Úsalo ANTES de modificar algo que no sabes dónde está. Con `tipo` se limita la búsqueda:
  `"python"` (código), `"markdown"` (documentación) o `"sql"` (tablas de `db/*.sql`, un
  fragmento por CREATE TABLE). `solo_codigo=True` busca en código sin tests.
- Reindexar tras cambios: `poetry run python rag/indexar.py` (completo, ~2 min) o solo algunos
  archivos: `poetry run python rag/indexar.py app/db.py docs/arquitectura.md` (incremental).
- Reindexado automático: el hook `scripts/git-hooks/post-commit` reindexa, en segundo plano y
  solo los archivos `.py`, `.md` y `.sql` del commit (se los pasa a `rag/indexar.py`). Si el
  commit cambia `rag/indexar.py`, hace el reindexado completo. Salida en `logs/rag-indexar.log`.
  Los hooks no se versionan dentro de `.git/`: instálalo una vez por clon con
  `cp scripts/git-hooks/post-commit .git/hooks/post-commit` (en Git Bash; en PowerShell,
  `Copy-Item scripts/git-hooks/post-commit .git/hooks/post-commit`). No corre en `git merge` ni
  `git pull` (git no llama a post-commit ahí): después de esos, reindexa a mano.
- El índice usa embeddings de Ollama (`nomic-embed-text`, colección `codigo_ollama`): indexar y
  buscar necesitan Ollama corriendo en `http://localhost:11434` (`ollama pull nomic-embed-text`).