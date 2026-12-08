# Demo de punta a punta: el agente hace un cambio con RAG + MCP

**Fecha:** 2026-12-02, de 20:53 a 20:55 · **Sesión:** 5 · **Agente:** Claude Code en VS Code,
con los servidores MCP `cafe-contexto` (RAG) y `cafe-db` (base de datos).

Secuencia de capturas de la demo final. También está en `docs/bitacora.md`, en la sección
«Demo de punta a punta» de la Sesión 5.

## Prompt que recibió el agente

```text
Tarea: agrega el endpoint GET /productos/{producto_id}/disponible?cantidad=N que responda {"disponible": true/false, "stock": X}.
1) Usa buscar_codigo para encontrar dónde están el catálogo y las pruebas.
2) Usa cafe-db para ver qué productos tienen poco stock y elige uno para probar.
3) Implementa siguiendo AGENTS.md (SQL parametrizado, prueba nueva).
4) Ejecuta poetry run pytest -q y muéstrame el resultado.
```

## Dónde se ve cada paso del prompt

| Paso del prompt | Captura | Qué se ve |
|---|---|---|
| La tarea | 1 | El prompt tal cual, arriba de la captura |
| 1) `buscar_codigo` | 1 | Dos llamadas a `cafe-contexto [buscar_codigo]` antes de tocar nada |
| 2) `cafe-db`, poco stock | 1 y 2 | La llamada a `cafe-db [consulta_sql]` y su resultado: Torta de chocolate (id 8, stock 20) |
| 3) Implementar según `AGENTS.md` | 2 y 3 | La edición de `app/modelos.py`, el SQL parametrizado (`WHERE id = ? AND activo = 1`) y 8 pruebas nuevas |
| 4) `pytest -q` | 3 | `121 passed` y ruff `All checks passed!` |

## Captura 1 · 20:53 · El agente busca antes de tocar código
![El agente llama a buscar_codigo y a cafe-db antes de modificar nada](img/rag-1-buscar-codigo.png)

Antes de leer o editar archivos, el agente llama dos veces a `buscar_codigo` (catálogo y pruebas)
y después a `cafe-db [consulta_sql]`. Es el orden que pide `AGENTS.md`: buscar antes de modificar.
Claude Code pide aprobación para `buscar_codigo` porque era una herramienta nueva en el proyecto.

## Captura 2 · 20:53 · Qué encontró y primera edición
![Resultado de buscar_codigo y consulta_sql, y edición de app/modelos.py](img/rag-2-resultados-y-edicion.png)

- **`buscar_codigo`:** el catálogo está en `app/catalogo.py`, un solo archivo con las reglas en el
  router. El agente va directo a ese archivo y a `tests/test_api.py` sin recorrer el repositorio.
- **`consulta_sql`:** el producto con menos stock es Torta de chocolate (id 8, stock 20), seguido
  de Croissant (30) y Frappé de vainilla (40). Elige la torta para probar.
- **Primera edición:** después de leer el catálogo, las pruebas y los modelos, agrega el modelo
  `Disponibilidad` en `app/modelos.py`.

Entre esta captura y la siguiente, el agente corre `poetry run pytest -q; poetry run ruff check .`.
Claude Code pide permiso para ese comando; de ese paso no hay captura.

## Captura 3 · 20:55 · Resumen del agente y pruebas
![Resumen final del agente con 121 pruebas pasadas y ruff sin errores](img/rag-4-resumen-pruebas.png)

- **Endpoint:** `GET /productos/{producto_id}/disponible?cantidad=N` en el servicio de catálogo
  (puerto 8001). Hace un `SELECT` parametrizado y solo consulta: no reserva ni descuenta stock.
  Responde 404 si el producto no existe o está inactivo, y 422 si `cantidad` falta o es ≤ 0.
- **Pruebas:** 8 nuevas con la torta (stock 20). 19 y 20 → disponible; 21 → no disponible;
  consultar no cambia el stock; producto 999 → 404; `cantidad` en 0, -1 o ausente → 422.
- **Resultado:** `121 passed` y `All checks passed!`.
- **Respetó la estructura real:** siguió el estilo de `app/catalogo.py` (un archivo, SQL en el
  router) en vez de crear la carpeta `app/catalogo/` que describía la documentación de entonces.

## Qué aportó cada herramienta

| Paso | Sin MCP ni RAG | Con `buscar_codigo` y `cafe-db` |
|---|---|---|
| Ubicar el catálogo | Seguir la documentación, buscar `app/catalogo/` (no existía) y recorrer `app/` | Lo encontró directo en `app/catalogo.py` |
| Ubicar las pruebas | Buscar a mano entre los archivos de `tests/` | Fue a `tests/test_api.py` y al fixture `catalogo` |
| Elegir el dato de prueba | Adivinar o abrir la base a mano | `cafe-db` le dio la torta (stock 20), y con eso armó los casos límite 19, 20 y 21 |

## Cómo comprobarlo hoy

El endpoint está en `app/catalogo.py` (líneas 35-43) y sus pruebas en `tests/test_api.py`
(`test_disponible_*`, desde la línea 256). Con el catálogo corriendo en el puerto 8001:

```text
$ curl "http://localhost:8001/productos/8/disponible?cantidad=21"
{"disponible": false, "stock": 20}
```

Los números cambian si la base tiene otro stock. Para empezar de cero:
`poetry run python scripts/crear_db.py --reset`.

## Qué pasó después de la demo
- La demo se hizo con el índice MiniLM (colección `codigo`). Después, el RAG pasó a usar
  embeddings de Ollama (colección `codigo_ollama`), que acierta más (ver la evaluación en la
  bitácora, Sesión 5).
- La diferencia entre la documentación y el código que encontró el agente se corrigió el mismo
  día: `AGENTS.md` (sección 4) y `docs/arquitectura.md` (C4 nivel 3, «Estado actual») describen
  ahora la estructura real.
- Hoy el proyecto tiene 144 pruebas (eran 121 en la demo).
