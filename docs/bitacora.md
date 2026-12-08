# Bitácora de evidencias · Jose Bustamante

## Índice por sesión

| Sesión | Fechas | Tema | Secciones principales |
|---|---|---|---|
| [Sesión 1](#sesion-1) | 2026-11-16 a 11-22 | Proyecto Poetry, `AGENTS.md`, ADR-0001, diagramas C4 y pre-commit | Evidencias del taller, ejercicios 1.1-1.6, lo que corregí del agente |
| [Sesión 2](#sesion-2) | 2026-11-22 | Esquema SQLite, API FastAPI, pantalla Streamlit, catálogo como servicio (ADR-0003) | Modelo de datos, Catálogo como servicio independiente, Checklist de la sesión 2 |
| [Sesión 3](#sesion-3) | 2026-11-23 a 11-30 | Servidor MCP de archivos (`cafe-archivos`), MCP remoto por HTTP, MCP Inspector | Instalación del SDK, configuración, herramientas nuevas, Evidencias del taller MCP |
| [Sesión 4](#sesion-4) | 2026-11-30 | Servidor MCP de base de datos (`cafe-db`) con seguridad en capas y auditoría | Consultas con `cafe-db`, máscara de emails, `anular_pedido`, Evidencias del taller `cafe-db` |
| [Sesión 5](#sesion-5) | 2026-12-02 | RAG para código (`cafe-contexto`), embeddings con Ollama, índice incremental y hook | Demo de punta a punta ([`demo.md`](demo.md)), evaluación acierto@1/@3 (4 mediciones), Evidencias S5 |

La demo de punta a punta se subió en un commit titulado «Bitácora S4» (`35ececf`), pero su tema, el
servidor `cafe-contexto`, es de la sesión 5. Por eso está en S5.

<a id="sesion-1"></a>
## Sesión 1 · 2026-11-16 (completada el 2026-11-22)

### Evidencias del taller
> Capturas tomadas el 2026-11-22 y guardadas en `docs/img/`. Junto a cada una va la salida
> en texto del comando.

**Versión de Python y ruta del entorno**
![Python y .venv](img/s1-python-venv.png)
```text
> poetry --version
Poetry (version 2.5.1)
> poetry run python --version
Python 3.15.2
> poetry env info --path
C:\Users\JoseBustamante\jcbf-cafe-dmc\.venv
```

**El agente responde el comando de pruebas**
![Agente y comando de pruebas](img/s1-agente-pruebas.png)
Pregunta (2026-11-22): "¿Con qué comando exacto ejecuto las pruebas de este proyecto y dónde van
las reglas de negocio?". El agente respondió `poetry run pytest -q` citando `AGENTS.md` y
`CLAUDE.md`. Ubicó las reglas de negocio en `servicio.py` de cada módulo, según ADR-0002 y
`arquitectura.md`. También advirtió que `AGENTS.md` aún no dice dónde van las reglas de negocio:
falta agregar la regla de dependencias entre módulos que pide ADR-0002. Corregido el mismo día:
`AGENTS.md` §3 ahora dice dónde van las reglas de negocio y cómo se usan los módulos entre sí.

**Diagrama de contenedores renderizado**
![C4 contexto y contenedores](img/s1-c4-contenedores.png)
`docs/arquitectura.md` tiene los niveles C4 1 (contexto) y 2 (contenedores) y, por el
ejercicio 1.4, el nivel 3 (componentes de la API).

**Historial de commits** (`git log --oneline`)
![git log](img/s1-git-log.png)
```text
030a414 S1: proyecto Poetry, AGENTS.md, ADR-0001 y diagramas C4
4ee4648 S1: proyecto Poetry, AGENTS.md, ADR-0001 y diagramas C4
```

### Errores que tuve y cómo los resolví
- **`poetry: command not found` en la terminal del agente.** Poetry se instaló en
  `%APPDATA%\pypoetry\venv\Scripts\poetry.exe`, pero esa carpeta no estaba en el PATH de la
  terminal que usa el agente. Se resolvió llamando a Poetry por su ruta completa. Pendiente:
  agregar `%APPDATA%\Python\Scripts` al PATH del usuario (paso 1 del taller).
- **`poetry run pytest -q` termina con código 5.** No es un fallo de prueba: pytest devuelve 5
  cuando no encuentra pruebas (`no tests ran`). `tests/` todavía está vacío; se resuelve en la
  sesión 2, al escribir las primeras pruebas de la API.

### Qué corregí de lo que propuso el agente
- **Glosario de `AGENTS.md` (ejercicio 1.1):** corregí el glosario que propuso el agente antes
  de dejarlo en el repositorio. La versión final define pedido, ítem, stock, cliente y estado
  del pedido, con los estados `pendiente`, `pagado`, `entregado` y `anulado` y el flujo entre ellos.

### Ejercicio 1.1 · Glosario en AGENTS.md
Hecho: sección **Glosario** en `AGENTS.md` con pedido, ítem, stock, cliente y estado del pedido
(`pendiente`, `pagado`, `entregado`, `anulado`) y el flujo entre estados.

### Ejercicio 1.2 · Preguntas sobre el entorno (Poetry 2.5.1)
**a) ¿Qué versión de pytest quedó instalada?**
pytest **9.2.0** (`poetry show pytest`).

**b) ¿De qué paquetes depende ruff?**
De ninguno. `poetry show ruff` (0.17.5) no lista dependencias, porque ruff está escrito en Rust
y se instala como un binario listo para usar. pytest, en cambio, depende de colorama, iniconfig,
packaging, pluggy y pygments.

**c) ¿En qué ruta está el entorno?**
`C:\Users\JoseBustamante\jcbf-cafe-dmc\.venv` (`poetry env info --path`). Está dentro del
proyecto porque `virtualenvs.in-project = true`.

**d) ¿Qué pasa si borro `.venv` y ejecuto `poetry install`?**
Poetry crea un `.venv` nuevo e instala exactamente las mismas versiones que fija `poetry.lock`.
`pyproject.toml` y `poetry.lock` no cambian, así que el entorno queda igual que antes.
`.venv` se puede volver a crear en cualquier momento y no se sube al repositorio; lo que se
versiona es el lock. (Respuesta razonada; no borré el `.venv` para comprobarlo).

### Ejercicio 1.3 · ADR-0002
Hecho: `docs/adr/0002-estilo-arquitectura.md`. CaféDMC empieza como **monolito modular**
(módulos `catalogo` y `pedidos` en un solo proceso FastAPI), con condiciones de revisión
y un camino para separar servicios de a uno.

### Ejercicio 1.4 · Diagrama C4 de componentes
Hecho: sección 3 de `docs/arquitectura.md` (router, schemas, servicio y repositorio por módulo,
más `main.py` y `db.py`). Es el diseño objetivo; `app/` aún no tiene código.

### Ejercicio 1.5 · Problemas del AGENTS.md defectuoso
1. **Secreto en el archivo**: la API key `sk-proj-…` queda en el repositorio y en el historial
   de git. Hay que revocarla y moverla a `.env` (ignorado por git).
2. **Comando de pruebas ambiguo**: "pytest o python -m unittest, lo que funcione". Debe haber
   un solo comando: `poetry run pytest -q`.
3. **Rompe la reproducibilidad**: "instala con pip install" se salta `poetry.lock`. Debe ser
   `poetry add` (o `poetry add --group dev`).
4. **Descripción vacía**: "Es un sistema" no dice qué hace ni con qué stack.
5. **Reglas vagas**: "buenas prácticas" y "el estilo del equipo" no se pueden verificar. Deben
   ser reglas concretas: `poetry run ruff check .`, SQL parametrizado, cada endpoint con prueba.
6. **Falta el mapa**: no dice dónde está cada cosa (`app/`, `tests/`, `db/`, `docs/adr/`).

Versión corregida: el `AGENTS.md` actual del repositorio.

### Ejercicio 1.6 · pre-commit con ruff
- `pre-commit` en el grupo dev, `.pre-commit-config.yaml` con el hook `ruff-check`
  (`ruff-pre-commit` v0.17.5, igual que `poetry.lock`) e instalado con `poetry run pre-commit install`.
- Regla agregada a `AGENTS.md`: no usar `git commit --no-verify` y mantener el `rev` alineado con el lock.
- Prueba con un archivo temporal que tenía un import sin usar (luego se borró):
```text
> poetry run pre-commit run --files app/_prueba_hook.py
ruff check...............................................................Failed
F401 [*] `os` imported but unused
Found 1 error.
```

<a id="sesion-2"></a>
## Sesión 2 · 2026-11-22 · Modelo de datos, API y pantalla

## Modelo de datos · 2026-11-22

### Esquema propuesto por el agente vs. esquema del curso
El agente propuso un esquema a partir de las cuatro historias de usuario. Quedó en el commit
`faf83cd` (`git show faf83cd:db/schema.sql`). Después lo reemplacé en `db/schema.sql` por el
esquema del curso. Las dos versiones tienen las mismas 5 entidades, las mismas claves foráneas,
los mismos estados del pedido y el borrado en cascada de los ítems. Difieren en lo siguiente:

**Nombres y estructura**
| Aspecto | Agente (`faf83cd`) | Curso | Comentario |
|---|---|---|---|
| Nombres de tabla | Singular: `categoria`, `producto`, `cliente`, `pedido`, `pedido_item` | Plural: `categorias`, `productos`, `clientes`, `pedidos`, `detalle_pedido` | Es solo convención; el código debe usar los del curso. |
| Clave primaria | `INTEGER PRIMARY KEY` | `INTEGER PRIMARY KEY AUTOINCREMENT` | `AUTOINCREMENT` nunca reutiliza el id de una fila borrada, a cambio de un poco más de trabajo para SQLite. |
| Clave de los ítems | Compuesta `(pedido_id, producto_id)` | `id` propio, sin `UNIQUE` | En el curso, un producto puede repetirse en el mismo pedido. |
| Tablas `STRICT` | Sí | No | Sin `STRICT`, SQLite guarda un texto en una columna numérica. |
| Fecha del pedido | `creado_en`, ISO-8601 UTC (`2026-11-23T02:46:46Z`) | `fecha`, `datetime('now')` (`2026-11-23 02:46:46`) | Ambas son UTC; la del curso no lo indica en el texto. |

**Dinero y total**
| Aspecto | Agente | Curso | Comentario |
|---|---|---|---|
| Tipo del dinero | `INTEGER` en céntimos | `REAL` | Con `REAL`, `0.1 + 0.2` da `0.30000000000000004`. |
| Total del pedido | No se guarda; se calcula sumando los ítems | `pedidos.total REAL NOT NULL DEFAULT 0` | El curso lo lee más rápido, pero el servicio debe mantenerlo sincronizado con los ítems: si un pedido se crea sin calcularlo, queda en 0. |
| Precio unitario | `CHECK (> 0)` | Sin `CHECK` | El curso acepta un precio unitario negativo. |

**Restricciones**
| Aspecto | Agente | Curso | Comentario |
|---|---|---|---|
| Email del cliente | Opcional, `UNIQUE COLLATE NOCASE` | `NOT NULL UNIQUE`, distingue mayúsculas | En el curso el email es obligatorio, pero `a@x.pe` y `A@X.PE` cuentan como dos clientes distintos. |
| Nombres repetidos | `COLLATE NOCASE` en categoría y producto | Distingue mayúsculas | En el curso pueden convivir "Bebidas" y "bebidas". |
| Nombres vacíos | `CHECK (length(trim(...)) > 0)` | Sin `CHECK` | El curso acepta `''` como nombre. |
| Borrado de padres | `ON DELETE RESTRICT` explícito | Por defecto (`NO ACTION`) | En la práctica se comportan igual con `foreign_keys = ON`. |

**Índices**
| Agente | Curso | Comentario |
|---|---|---|
| `producto(categoria_id, nombre)` | `productos(categoria_id)` | El del agente además devuelve los productos ordenados por nombre. |
| `pedido(cliente_id, creado_en)` | `pedidos(cliente_id)` | El del agente además ordena el historial del cliente por fecha. |
| `pedido(estado, creado_en)` | — | El curso no tiene índice por estado (lista del cajero, ventas pagadas o entregadas). |
| `pedido_item(producto_id)` | — | El curso no indexa por producto, que es lo que necesita el reporte de más vendidos. |
| Cubierto por la clave compuesta | `detalle_pedido(pedido_id)` | Es el mismo acceso, ítems de un pedido, resuelto de dos formas. |

**Comprobación del esquema del curso.** Lo cargué en una base en memoria. Aceptó, sin dar error:
- el mismo producto dos veces en un pedido;
- un `precio_unitario` de `-5`;
- el email `A@X.PE` cuando ya existía `a@x.pe`;
- `precio = 'abc'`. El `CHECK (precio > 0)` no lo detiene porque en SQLite cualquier texto
  se considera mayor que cualquier número.

**Qué implica para el código.** El esquema del curso deja varias reglas al servicio:
- `pedidos/servicio.py` debe juntar los productos repetidos en una sola línea, rechazar precios
  y cantidades inválidos y recalcular `total` en la misma transacción que crea o modifica el pedido.
- Conviene manejar el dinero con `Decimal` en Python y redondear a 2 decimales antes de guardarlo.

### Creación de la base con el esquema del curso
`scripts/crear_db.py` crea `data/cafe.db` a partir de `db/schema.sql` y la llena con datos de
prueba. Si la base ya existe, no la vuelve a llenar; con `--reset` la borra y la crea de nuevo.
`data/*.db` está en `.gitignore`, así que la base no se sube al repositorio.

![Creación de la base](img/modelo-crear-db.png)
```text
> poetry run python scripts/crear_db.py
categorias        3 filas
productos         8 filas
clientes          3 filas
pedidos           4 filas
detalle_pedido    6 filas
✅ Base lista en C:\Users\JoseBustamante\jcbf-cafe-dmc\data\cafe.db
```
Los conteos coinciden con los datos del script:
- 3 categorías: Café, Bebidas frías y Pastelería.
- 8 productos.
- 3 clientes.
- 4 pedidos: 2 `entregado`, 1 `pagado` y 1 `pendiente`.
- 6 ítems entre los cuatro pedidos.

El script calcula y guarda el `total` de cada pedido al insertarlo, porque el esquema del curso
lo deja en 0 si nadie lo calcula.

### Levantar la API
`app/main.py` crea la aplicación FastAPI (`CaféDMC API`, versión 0.1.0) y registra los routers de
`catalogo` y `pedidos`. Se levanta con el servidor `uvicorn`, que viene incluido en
`fastapi[standard]`:
```text
> poetry run uvicorn app.main:app --reload
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```
La documentación interactiva (Swagger) queda en `http://localhost:8000/docs`, y el contrato
OpenAPI 3.1 en `/openapi.json`.

![Swagger de la API](img/api-docs.png)

| Grupo | Método y ruta | Operación |
|---|---|---|
| catálogo | `GET /productos` | Listar productos |
| catálogo | `GET /productos/{producto_id}` | Obtener un producto |
| pedidos | `POST /pedidos` | Crear un pedido |
| pedidos | `GET /pedidos/{pedido_id}` | Obtener un pedido |
| sistema | `GET /salud` | Comprobar que la API responde |

Esquemas: `ItemPedido`, `Pedido`, `PedidoNuevo`, `Producto` y `HTTPValidationError`.

Comprobación (2026-11-22): levanté la API en otro puerto y verifiqué que respondiera.
- `GET /salud` respondió `200 {"estado":"ok"}`.
- `GET /docs` respondió `200`.
- `/openapi.json` listó las 5 operaciones de la tabla.

### Pruebas de la API
`tests/test_api.py` prueba la API con el `TestClient` de FastAPI. Cada prueba crea una base
temporal con `crear_db.crear()` y la apunta mediante la variable `CAFE_DB`, así que nunca toca
`data/cafe.db`.

![Ejecución de pruebas](img/pruebas-api.png)
```text
> poetry run pytest -q
.......
7 passed in 2.48s
```

| Prueba | Endpoint | Qué comprueba |
|---|---|---|
| `test_salud` | `GET /salud` | Responde `{"estado": "ok"}`. |
| `test_listar_productos` | `GET /productos` | Devuelve los 8 productos de prueba. |
| `test_filtrar_por_categoria` | `GET /productos?categoria=` | "Pastelería" devuelve solo Croissant y Torta de chocolate. |
| `test_producto_inexistente` | `GET /productos/{id}` | Un id que no existe devuelve 404. |
| `test_crear_pedido_calcula_total` | `POST /pedidos` | Responde 201 y calcula el total: 2 × 7.0 + 1 × 6.5 = 20.5. |
| `test_stock_insuficiente` | `POST /pedidos` | Hay 20 tortas: el primer pedido de 15 se acepta y el segundo de 15 se rechaza con 409. |
| `test_cantidad_maxima` | `POST /pedidos` | Una cantidad de 21 se rechaza con 422. |

Con esto ya no ocurre el código 5 anotado en la sesión 1 (pytest sin pruebas).

**Pendiente:** `GET /pedidos/{pedido_id}` todavía no tiene prueba, y AGENTS.md pide al menos
una por endpoint.

### Pantalla Streamlit
`ui/streamlit_app.py` es la pantalla de CaféDMC. Solo llama a la API por HTTP con `httpx`,
como pide AGENTS.md: no importa código de `app/` ni abre la base. La dirección de la API se
toma de la variable `CAFE_API` (por defecto `http://127.0.0.1:8000`). Primero se levanta la
API y después la pantalla:
```text
> poetry run uvicorn app.main:app --reload
> poetry run streamlit run ui/streamlit_app.py
  Local URL: http://localhost:8501
```

![Pantalla Streamlit](img/pantalla-streamlit.png)

Qué muestra la pantalla:
- **Catálogo:** la tabla con los 8 productos (id, nombre, categoría, precio y stock), que vienen
  de `GET /productos`. El selector "Categoría" filtra por "Todas" o por una categoría; el filtro
  se aplica en la pantalla, sin volver a llamar a la API.
- **Nuevo pedido:** un formulario con ID de cliente, producto y cantidad (de 1 a 20). Al pulsar
  "Crear pedido" llama a `POST /pedidos`. Si sale bien, muestra el número de pedido y el total
  en soles; si falla, el código y el mensaje de error que devuelve la API (por ejemplo, 409 por
  falta de stock).
- Si la API no responde, la pantalla muestra un aviso y no carga nada más.

**Diferencias con las historias de usuario y con AGENTS.md:**
- El formulario permite un solo producto por pedido. La historia pide un pedido con varios
  productos y cantidades; la API ya los acepta, pero la pantalla no.
- El cliente se elige escribiendo su número de ID, sin mostrar su nombre.
- La pantalla está en `ui/`, pero AGENTS.md §3 dice que la pantalla va en `app/`. Hay que mover
  el archivo o corregir AGENTS.md.

### Crear un pedido y descontar stock desde la pantalla
Desde el formulario "Nuevo pedido" creé un pedido para el cliente 1 con 1 Espresso:

![Pedido creado y stock reducido](img/pedido-stock.png)

- La API respondió **"Pedido #8 creado. Total: S/ 7.00"**. El total es correcto: 1 × 7.00.
- El stock de Espresso aparece en **97**; antes de usar la pantalla era 100 (ver la captura
  anterior). Los otros 7 productos no cambiaron.
- Es el pedido #8 porque los datos de prueba traen 4 pedidos (#1 a #4) y antes de esta captura
  ya había creado otros desde la pantalla.

Cómo lo hace la API (`app/pedidos.py`, `POST /pedidos`):
1. Comprueba que el cliente exista y que cada producto exista, esté activo y tenga stock
   suficiente. Si falta stock, responde 409.
2. Calcula el total con el precio actual de cada producto.
3. En una sola transacción inserta el pedido en estado `pendiente`, inserta sus líneas en
   `detalle_pedido` y descuenta el stock con `UPDATE productos SET stock = stock - ? WHERE id = ?`.

**Observaciones:**
- **La tabla puede mostrar el stock de antes del pedido.** Streamlit vuelve a ejecutar el script
  de arriba abajo al enviar el formulario, y lee los productos antes de llamar a
  `POST /pedidos`. Para ver el stock que dejó este pedido hay que recargar la página.
- **Riesgo de carrera.** El stock se revisa antes de abrir la transacción, y el `UPDATE` no
  vuelve a comprobarlo. Si dos pedidos llegan al mismo tiempo, el segundo choca con el
  `CHECK (stock >= 0)` y termina en un error 500 en lugar de un 409. Para evitarlo, el `UPDATE`
  debe incluir `AND stock >= ?` y rechazar el pedido si no actualiza ninguna fila.
- **Los datos de prueba no descuentan stock.** `crear_db.py` inserta los pedidos #1 a #4 sin
  restarlos del stock; por eso la primera captura mostraba el stock completo.

### Revisión de `app/pedidos.py` y `app/catalogo.py` contra AGENTS.md
Le pedí al agente revisar los dos módulos y listar como máximo 5 riesgos (seguridad,
concurrencia y datos), ordenados por gravedad, sin cambiar código. Incluyó `app/modelos.py`
porque ahí están las validaciones de entrada. Los números de línea corresponden al commit `68aa995`.

| # | Tipo | Riesgo | Dónde |
|---|---|---|---|
| 1 | Concurrencia | El stock se revisa **antes** de abrir la transacción y el `UPDATE … SET stock = stock - ?` no lo vuelve a comprobar. Si llegan dos pedidos a la vez, ambos pasan; el segundo choca con `CHECK (stock >= 0)`, el `IntegrityError` no se captura y la API responde **500** en lugar de 409. Si una migración quitara el `CHECK`, el stock quedaría negativo sin que nadie lo note. | `pedidos.py:17-24`, `pedidos.py:35` |
| 2 | Datos | **Producto repetido en un pedido.** Cada línea se compara contra el stock completo. Un solo pedido con dos líneas de 15 tortas, con stock 20, pasa la revisión, intenta descontar 30 y termina en 500. Se reproduce siempre, con una sola petición. Ni `PedidoNuevo` ni `detalle_pedido` impiden repetir un producto. | `pedidos.py:16-26`, `modelos.py:20` |
| 3 | Seguridad | **No hay autenticación.** `POST /pedidos` acepta cualquier `cliente_id` y descuenta stock en su nombre. `GET /pedidos/{id}` devuelve el pedido de cualquiera, y los id son consecutivos. Cualquiera puede vaciar el stock con pedidos `pendiente` que nunca se pagan. | `pedidos.py:12`, `pedidos.py:40-43` |
| 4 | Arquitectura y datos | **Pedidos hace SQL sobre `productos`**, una tabla de Catálogo: la lee y le descuenta stock. AGENTS.md §3 pide que lo haga a través de `catalogo/servicio.py`. Tampoco existen las capas `router` / `servicio` / `repositorio`: las reglas de negocio están en el router. Cualquier regla que Catálogo agregue sobre el stock se salta. | `pedidos.py:12-35` |
| 5 | Datos | **El dinero se maneja como `float`.** El total se acumula en `float` (`0.1 * 3 = 0.30000000000000004`) y se redondea al final. `total` se guarda en la tabla y nada lo vuelve a calcular desde `detalle_pedido`, así que puede quedar desalineado con sus líneas. | `pedidos.py:14`, `pedidos.py:25`, `pedidos.py:29`, `modelos.py:9`, `modelos.py:27` |

**Qué cumple:** todo el SQL va parametrizado con `?`. En `catalogo.py:19` y `catalogo.py:27`,
`SQL_BASE +` solo concatena texto fijo: el valor de la categoría y el id van como parámetros.
`catalogo.py` solo toca sus propias tablas.

**Fuera del límite de 5:** `GET /pedidos/{pedido_id}` no tiene prueba, y AGENTS.md pide al
menos una por endpoint.

**Cómo corregirlos (pendiente, no se cambió código):**
- **1 y 2:** juntar los productos repetidos en una sola línea antes de validar. Dentro de la
  transacción, descontar con `UPDATE … SET stock = stock - ? WHERE id = ? AND stock >= ?` y
  responder 409 si no se actualizó ninguna fila.
- **4:** separar `app/catalogo/` y `app/pedidos/` en `router.py`, `schemas.py`, `servicio.py` y
  `repositorio.py`, y que el descuento de stock pase por `catalogo/servicio.py`.
- **5:** usar `Decimal` (o céntimos enteros) para calcular el total.
- **3:** se resuelve con autenticación, que está fuera del alcance actual.

### Endpoint `GET /clientes/{cliente_id}` · 2026-11-22
Le pedí al agente un endpoint que devuelva un cliente por su id, en un módulo nuevo
`app/clientes.py`, con su prueba.

**Qué se agregó:**
- `app/clientes.py`: router `/clientes` (grupo "clientes" en Swagger) con
  `GET /clientes/{cliente_id}`. Lee `SELECT id, nombre, email FROM clientes WHERE id = ?`, con
  SQL parametrizado. Si el cliente no existe, responde **404** `{"detail": "Cliente no encontrado"}`.
- `app/modelos.py`: esquema `Cliente` con `id`, `nombre` y `email`.
- `app/main.py`: registra el router de `clientes`.

![Swagger de GET /clientes/{cliente_id}](img/api-clientes.png)

En Swagger aparece como "Obtener Cliente". Recibe `cliente_id` (entero, en la ruta) y
responde `200` con `{"id": 0, "nombre": "string", "email": "string"}`, o `422` si el id no es
un entero.

**Pruebas** (en `tests/test_api.py`):

| Prueba | Endpoint | Qué comprueba |
|---|---|---|
| `test_obtener_cliente` | `GET /clientes/1` | Responde 200 con `{"id": 1, "nombre": "Ana Torres", "email": "ana@ejemplo.com"}`. |
| `test_cliente_inexistente` | `GET /clientes/999` | Responde 404 con `"Cliente no encontrado"`. |

```text
> poetry run pytest -q
.........
9 passed in 2.61s
> poetry run ruff check .
All checks passed!
```

**Observaciones:**
- **Swagger no muestra el 404.** Solo lista `200` y `422`, porque el 404 sale de un
  `HTTPException` y FastAPI no lo documenta por su cuenta. Para que aparezca en el contrato hay
  que declararlo en el decorador con `responses={404: {...}}`. Lo mismo pasa con los 404 de
  productos y pedidos.
- **Choca con AGENTS.md §3 en dos puntos:**
  - AGENTS.md pide una carpeta por módulo (`app/clientes/` con `router.py`, `schemas.py`,
    `servicio.py` y `repositorio.py`). Seguí el estilo actual del código, que usa archivos
    sueltos como `app/catalogo.py`.
  - Según `db/schema.sql`, la tabla `clientes` es del contexto Pedidos, y `app/pedidos.py` ya
    la consulta para validar el cliente. Ahora dos módulos hacen SQL sobre la misma tabla, y
    la regla es un solo dueño por tabla. Pendiente: que Clientes sea el dueño y que Pedidos
    valide el cliente a través de `clientes`, y registrarlo en un ADR.

### Provocar un 201 en `POST /pedidos` · 2026-11-22
Desde Swagger (`http://localhost:8000/docs`, "Crear Pedido" → "Try it out") envié un pedido
válido: cliente 1 con 1 unidad del producto 1 (Espresso).

![POST /pedidos responde 201](img/pedido-201.png)
```text
> curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" \
    -d '{"cliente_id": 1, "items": [{"producto_id": 1, "cantidad": 1}]}'
201 Created
{"id": 9, "cliente_id": 1, "estado": "pendiente", "total": 7}
```

Por qué responde 201 y no 200:
- El endpoint se declara con `status_code=201` en `app/pedidos.py`, porque crea un recurso nuevo.
- La petición pasa todas las validaciones: el cliente 1 existe, el producto 1 existe y está
  activo, la cantidad está entre 1 y 20 y hay stock suficiente.

Qué devuelve la respuesta:
- `id` 9: es el pedido siguiente al #8 creado antes desde la pantalla Streamlit.
- `estado` `pendiente`: todo pedido nuevo nace sin pagar.
- `total` 7: 1 × 7.00, el precio actual del Espresso. Además, la API descontó 1 unidad de su stock.

**Observaciones:**
- **El total sale como `7` y no como `7.00`.** Es un `float` en JSON; la pantalla Streamlit lo
  formatea a dos decimales, pero otro cliente de la API lo recibe sin ellos.
- **La respuesta no trae la cabecera `Location`** (`/pedidos/9`). No es obligatoria, pero es lo
  habitual en un 201 para indicar dónde consultar el recurso creado.
- **No es reproducible tal cual.** Cada ejecución crea un pedido nuevo con otro `id` y descuenta
  stock de la base `data/cafe.db`. Para volver a los datos iniciales:
  `poetry run python scripts/crear_db.py --reset`.

### Provocar un 404 en `POST /pedidos` · 2026-11-22
Desde Swagger envié el mismo pedido que en el caso 201, pero con un producto que no existe:
cliente 1 con 1 unidad del producto 99. Los datos de prueba solo tienen los productos 1 a 8.

![POST /pedidos responde 404](img/pedido-404.png)
```text
> curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" \
    -d '{"cliente_id": 1, "items": [{"producto_id": 99, "cantidad": 1}]}'
404 Not Found
{"detail": "Producto 99 no existe"}
```

Por qué responde 404:
- En `app/pedidos.py`, el endpoint busca cada producto con
  `SELECT id, precio, stock FROM productos WHERE id = ? AND activo = 1`. Si no encuentra la fila,
  lanza `HTTPException(status_code=404, detail=f"Producto {item.producto_id} no existe")`.
- La validación ocurre **antes** de abrir la transacción, así que no se creó ningún pedido ni
  se descontó stock.
- Un producto inactivo (`activo = 0`) daría la misma respuesta, aunque exista en la tabla.

El mismo endpoint también responde 404 si el cliente no existe (`"Cliente no encontrado"`).

**Observaciones:**
- **Swagger marca el 404 como "Undocumented".** El contrato OpenAPI de `POST /pedidos` solo
  declara `201` y `422`. Es el mismo problema anotado en `GET /clientes/{cliente_id}`: el 404
  sale de un `HTTPException` y hay que declararlo con `responses={404: {...}}` en el decorador.
  Tampoco está declarado el 409 por falta de stock.
- **Ninguna prueba cubre este 404.** `tests/test_api.py` prueba el 404 de `GET /productos/{id}`,
  pero no el de `POST /pedidos` con un producto o un cliente que no existen. Pendiente: agregar
  esas dos pruebas.
- **Discutible: 404 o 422.** La ruta `/pedidos` sí existe; lo que falta es un producto
  mencionado en el cuerpo. Algunas APIs responden 422 (o 409) en ese caso y reservan el 404
  para cuando no existe el recurso de la URL. CaféDMC usa 404; conviene dejarlo escrito para
  que todos los endpoints sigan el mismo criterio.

### Provocar un 409 en `POST /pedidos` · 2026-11-22
Desde Swagger pedí más unidades de las que había en stock: cliente 1 con 20 unidades del
producto 1 (Espresso). 20 es la cantidad máxima que acepta `ItemPedido`, así que la petición
pasa la validación de entrada y llega a la revisión de stock.

![POST /pedidos responde 409](img/pedido-409.png)
```text
> curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" \
    -d '{"cliente_id": 1, "items": [{"producto_id": 1, "cantidad": 20}]}'
409 Conflict
{"detail": "Stock insuficiente para producto 1"}
```

Por qué responde 409:
- En `app/pedidos.py`, el endpoint compara `prod["stock"] < item.cantidad`. Si no alcanza, lanza
  `HTTPException(status_code=409, detail=f"Stock insuficiente para producto {item.producto_id}")`.
- En ese momento el stock del Espresso era menor que 20 (en los datos de prueba parte de 100).
  La captura de "Mis pedidos" (más abajo) muestra por qué: justo antes se crearon los pedidos
  #10 a #13, de S/ 140.00 cada uno. El stock actual se consulta con `GET /productos/1`.
- Igual que en el 404, la revisión ocurre **antes** de la transacción: no se creó el pedido ni
  se descontó stock.

Cómo se diferencia de los otros errores del mismo endpoint:

| Código | Cuándo | Ejemplo |
|---|---|---|
| 422 | El cuerpo no cumple el esquema | `cantidad` 21 (máximo 20) o 0 |
| 404 | El cliente o un producto no existe o está inactivo | `producto_id` 99 |
| 409 | La petición es válida, pero choca con el estado actual de los datos | 20 unidades con menos de 20 en stock |

**Observaciones:**
- **Swagger marca el 409 como "Undocumented",** igual que el 404. El contrato OpenAPI de
  `POST /pedidos` solo declara `201` y `422`.
- **Este 409 sí tiene prueba:** `test_stock_insuficiente` crea un pedido de 15 tortas (stock 20)
  y comprueba que un segundo pedido de 15 responde 409.
- **El 409 depende de los datos.** Con la base recién creada (Espresso con 100) la misma
  petición responde 201. Para reproducirlo tal cual hay que bajar antes el stock, o pedir un
  producto con poco stock, como la torta de chocolate (20 unidades).
- **Riesgos ya anotados en la revisión de `app/pedidos.py`:** un pedido con el mismo producto
  repetido en dos líneas, o dos pedidos simultáneos, se saltan esta revisión y terminan en un
  **500** en vez de un 409.

### Provocar un 422 en `POST /pedidos` · 2026-11-22
Desde Swagger envié un pedido con cantidad 0: cliente 1 con 0 unidades del producto 1.
`ItemPedido` exige `cantidad` entre 1 y 20 (`Field(gt=0, le=20)` en `app/modelos.py`).

```text
> curl -X POST http://localhost:8000/pedidos -H "Content-Type: application/json" \
    -d '{"cliente_id": 1, "items": [{"producto_id": 1, "cantidad": 0}]}'
422 Unprocessable Content
{
  "detail": [
    {
      "type": "greater_than",
      "loc": ["body", "items", 0, "cantidad"],
      "msg": "Input should be greater than 0",
      "input": 0,
      "ctx": {"gt": 0}
    }
  ]
}
```
En Swagger se ve el comienzo de este cuerpo. El cuerpo completo lo saqué reproduciendo la
misma petición con `TestClient` sobre una base temporal, que también respondió 422.

Cómo leer la respuesta:
- `loc` dice dónde está el error: en el cuerpo (`body`), en el primer ítem (`items`, posición
  `0`), campo `cantidad`.
- `type` y `ctx` dicen qué regla falló: "mayor que 0" (`gt: 0`).
- `input` es el valor recibido: `0`.
- `detail` es una lista: si hubiera varios campos inválidos, vendría un error por cada uno.

**Observaciones:**
- **El 422 sí está documentado en Swagger,** a diferencia del 404 y el 409: FastAPI lo agrega
  solo a todo endpoint que recibe parámetros o cuerpo.
- **El mensaje está en inglés** ("Input should be greater than 0") y tiene otra forma
  (`detail` es una lista de objetos). Los errores de `app/pedidos.py` están en español y
  `detail` es un texto. Quien consuma la API tiene que manejar los dos formatos.
- **Tiene prueba:** `test_cantidad_maxima` comprueba el límite superior (21 → 422). El límite
  inferior (0) no tiene prueba propia.

### Qué capa respondió cada código
Una petición a la API pasa por tres capas, en este orden:
1. **FastAPI/Pydantic**: lee la ruta y el cuerpo y los valida contra los modelos de
   `app/modelos.py`. Si algo no cumple, responde sin llamar a mi función.
2. **Mi código** (`app/pedidos.py`, `app/clientes.py`): aplica las reglas de negocio,
   consulta la base y decide el código de respuesta.
3. **La base SQLite** (`db/schema.sql`): guarda y devuelve filas, y rechaza lo que viola sus
   restricciones (`CHECK`, `UNIQUE`, claves foráneas).

| Caso | Código | Capa que respondió | Por qué |
|---|---|---|---|
| Cantidad 0 | 422 | **FastAPI/Pydantic** | `Field(gt=0)` falla al leer el cuerpo. Mi función no llega a ejecutarse y no se hace ninguna consulta SQL. Yo escribí la regla en el modelo, pero quien la aplica y arma la respuesta es FastAPI. |
| Producto 99 | 404 | **Mi código** | La base solo devuelve "ninguna fila" para el `SELECT`; no es un error para SQLite. Mi código interpreta esa ausencia y lanza `HTTPException(404)`. |
| 20 Espressos sin stock | 409 | **Mi código** | La comparación `prod["stock"] < item.cantidad` está en `app/pedidos.py`. El `CHECK (stock >= 0)` de la base no llega a actuar, porque el pedido se rechaza antes del `UPDATE`. |
| Pedido válido | 201 | **Mi código**, con ayuda de las otras dos | FastAPI valida la entrada; mi código calcula el total y ejecuta los `INSERT` y el `UPDATE` en una transacción; la base los guarda. El `201` viene de `status_code=201` en el decorador, y FastAPI valida la respuesta con `response_model=Pedido`. |
| `GET /clientes/999` | 404 | **Mi código** | Igual que el producto 99: el `SELECT` no devuelve fila y `app/clientes.py` lanza el 404. |
| `GET /clientes/abc` | 422 | **FastAPI/Pydantic** | `cliente_id: int` no acepta texto; mi función no se ejecuta. |

**La base no respondió directamente en ninguno de estos casos.** Solo respondería si se viola
una de sus restricciones, y entonces la API no la traduce: el `sqlite3.IntegrityError` no se
captura y el cliente recibe un **500**. Es lo que pasaría en los dos riesgos anotados en la
revisión de `app/pedidos.py`, un producto repetido en el pedido o dos pedidos simultáneos,
cuando el `UPDATE` deja el stock negativo y choca con el `CHECK (stock >= 0)`.

Cómo se distinguen las capas en la respuesta:
- **FastAPI/Pydantic:** `detail` es una lista con `type`, `loc` y `msg`, en inglés.
- **Mi código:** `detail` es un texto en español ("Producto 99 no existe").
- **La base:** un 500 con `Internal Server Error`, sin detalle.

### Endpoint `PATCH /pedidos/{pedido_id}/estado` · 2026-11-22
Le pedí al agente un endpoint para cambiar el estado de un pedido que solo permita las
transiciones del glosario de AGENTS.md y responda 409 a cualquier otra. Le pedí escribir
**primero las pruebas**.

![Swagger de PATCH /pedidos/{pedido_id}/estado](img/pedido-patch-estado.png)

En Swagger aparece como "Cambiar Estado". Recibe `pedido_id` (entero, en la ruta) y un cuerpo
`{"estado": "..."}`, y responde con el pedido actualizado (`id`, `cliente_id`, `estado`, `total`).

**Reglas:**

| Desde \ hacia | pendiente | pagado | entregado | anulado |
|---|---|---|---|---|
| **pendiente** | 409 | ✅ 200 | 409 | ✅ 200 |
| **pagado** | 409 | 409 | ✅ 200 | ✅ 200 |
| **entregado** (final) | 409 | 409 | 409 | 409 |
| **anulado** (final) | 409 | 409 | 409 | 409 |

| Caso | Código | Capa que responde |
|---|---|---|
| Transición permitida | 200 | Mi código |
| Transición no permitida, incluido el mismo estado | 409 `"No se puede pasar de 'X' a 'Y'"` | Mi código |
| El pedido no existe | 404 `"Pedido no encontrado"` | Mi código |
| Estado desconocido, como `"cocinando"` | 422 | FastAPI/Pydantic (`Literal` de los 4 estados) |

**Primero las pruebas.** Se agregaron 14 pruebas a `tests/test_api.py`. Cada una crea su
propio pedido con `POST /pedidos`, así no dependen de los pedidos de los datos de prueba.
- `test_transiciones_permitidas` (4 casos): los cuatro caminos válidos. Además comprueba con
  `GET /pedidos/{id}` que el cambio quedó guardado.
- `test_transiciones_prohibidas` (8 casos): saltarse el pago, volver atrás, repetir el mismo
  estado y salir de `entregado` o `anulado`. Además comprueba que el estado no cambió.
- `test_cambiar_estado_pedido_inexistente` (404) y `test_cambiar_estado_valor_desconocido` (422).

Al correrlas antes de escribir el endpoint:
```text
> poetry run pytest -q
13 failed, 10 passed
```
Los 10 que pasaron son las 9 pruebas anteriores y la del 404. Esa pasó por la razón
equivocada: la ruta aún no existía y FastAPI respondía 404 por su cuenta. Con el endpoint
escrito, el 404 lo da mi código y la prueba sigue siendo válida.

Después de escribir el endpoint:
```text
> poetry run pytest -q
.......................
23 passed
> poetry run ruff check .
All checks passed!
```

**Qué se cambió en el código:**
- `app/modelos.py`: el tipo `EstadoPedido` (`Literal` con los 4 estados) y el modelo
  `CambioEstado`.
- `app/pedidos.py`: la tabla `TRANSICIONES` con el flujo del glosario y el endpoint. El
  `UPDATE` lleva `WHERE id = ? AND estado = ?` con el estado que se leyó antes. Si otro cambio
  llegó en paralelo, no se actualiza ninguna fila y la API responde 409 en lugar de pisarlo.

**Observaciones de la captura:**
- **El ejemplo de Swagger es `"pendiente"`,** el primer valor del `Literal`. Es justo un valor
  que siempre da 409, porque ningún estado puede volver a `pendiente`. Conviene poner un
  ejemplo útil, como `"pagado"`.
- **La respuesta muestra `"estado": "string"`.** `Pedido.estado` es `str` y no `EstadoPedido`,
  así que el contrato no dice qué valores puede traer.
- **Solo se documentan 200 y 422.** El 404 y el 409 no aparecen, igual que en los otros endpoints.

**Pendientes:**
- **Anular no devuelve el stock.** Un pedido anulado deja descontadas sus unidades. Falta
  decidir si debe devolverlas.
- **La regla está en el router.** AGENTS.md pide ponerla en `servicio.py`, pero esa capa aún
  no existe; se siguió el estilo de `POST /pedidos`.

### Endpoint `GET /clientes/{cliente_id}/pedidos` y sección "Mis pedidos" · 2026-11-22
Le pedí al agente un endpoint con los pedidos de un cliente y una sección "Mis pedidos" en la
pantalla Streamlit que pida el ID de cliente y los muestre.

**El endpoint.** Devuelve los pedidos del cliente, del más reciente al más antiguo, con `id`,
`cliente_id`, `estado`, `total` y `fecha`:

| Caso | Código | Capa que responde |
|---|---|---|
| El cliente existe | 200 con la lista | Mi código |
| El cliente existe y no tiene pedidos | 200 con `[]` | Mi código |
| El cliente no existe | 404 `"Cliente no encontrado"` | Mi código |
| El id no es un entero | 422 | FastAPI/Pydantic |

![Swagger de GET /clientes/{cliente_id}/pedidos](img/api-clientes-pedidos.png)

En Swagger aparece en el grupo "clientes" como "Pedidos Del Cliente". Recibe `cliente_id`
(entero, en la ruta) y responde `200` con una lista de
`{"id", "cliente_id", "estado", "total", "fecha"}`, o `422` si el id no es un entero.

Qué no muestra el contrato:
- **El 404** cuando el cliente no existe, igual que en los otros endpoints.
- **Los valores posibles de `estado`:** aparece como `"string"` porque `Pedido.estado` es `str`
  y no `EstadoPedido`. Es el mismo problema anotado en el PATCH de estado.
- **El formato de `fecha`:** aparece como `"string"`, sin decir que es UTC con la forma
  `AAAA-MM-DD HH:MM:SS`.
- **El nombre "Pedidos Del Cliente"** lo arma FastAPI a partir del nombre de la función
  (`pedidos_del_cliente`), con mayúscula en cada palabra. Se puede cambiar con `summary=` en el
  decorador.

Cómo respeta el dueño de cada tabla (AGENTS.md §3): la ruta está en `app/clientes.py`, pero el
SQL sobre `pedidos` está en `listar_por_cliente()`, dentro de `app/pedidos.py`. `clientes.py`
solo comprueba que el cliente exista en su tabla y llama a esa función. Se agregó el modelo
`PedidoDeCliente` (`Pedido` más `fecha`) para no cambiar la respuesta de los demás endpoints.

**Primero las pruebas.** 5 pruebas nuevas en `tests/test_api.py`; antes del endpoint fallaban
las 5:
```text
> poetry run pytest -q
5 failed, 23 passed
```

| Prueba | Qué comprueba |
|---|---|
| `test_pedidos_de_cliente` | Ana (cliente 1) tiene los pedidos `[4, 1]` de los datos de prueba, en ese orden, con los 5 campos. |
| `test_pedidos_de_cliente_incluye_nuevo_y_su_estado` | Un pedido recién creado y pagado aparece primero y con estado `pagado`. |
| `test_pedidos_de_cliente_no_mezcla_clientes` | Luis (cliente 2) solo ve su pedido `[2]`. |
| `test_pedidos_de_cliente_sin_pedidos` | Un cliente sin pedidos recibe `200 []`. Como todos los clientes de prueba tienen pedidos, la prueba inserta uno nuevo en la base temporal. |
| `test_pedidos_de_cliente_inexistente` | El cliente 999 recibe 404. |

Después del endpoint:
```text
> poetry run pytest -q
28 passed
> poetry run ruff check .
All checks passed!
```

**La pantalla.** `ui/streamlit_app.py` tiene una sección "Mis pedidos" debajo de "Nuevo
pedido": un campo "ID de cliente" y el botón "Ver mis pedidos". Llama a dos endpoints por HTTP:
- `GET /clientes/{id}` para mostrar "Pedidos de **nombre**". Si responde 404, muestra el error.
- `GET /clientes/{id}/pedidos` para la tabla: pedido, fecha, estado y total en soles con dos
  decimales. Si la lista está vacía, muestra "Este cliente todavía no tiene pedidos."

![Mis pedidos de Ana Torres](img/mis-pedidos.png)

Qué muestra la captura, con la base de desarrollo `data/cafe.db`:
- **Pedido #4** (`entregado`, S/ 21.00) es de los datos de prueba: 3 Espressos. El #1 queda más
  abajo en la tabla.
- **Pedidos #5 a #9** (S/ 7.00, `pendiente`) son de 1 Espresso cada uno, creados desde la
  pantalla y desde Swagger. El #9, a las 04:15:17, es el del caso 201: la cabecera `date` de
  esa respuesta decía 04:15:16 GMT.
- **Pedidos #10 a #13** (S/ 140.00, `pendiente`) se crearon en 3 segundos, de 04:17:31 a
  04:17:34. 140.00 corresponde a 20 Espressos a S/ 7.00, la cantidad máxima. Si fueron
  Espressos, el stock bajó a 100 − 5 − 80 = **15**, y eso explica el 409 al pedir otros 20.
  Esto lo deduzco por los montos; no lo comprobé en la base.

**Observaciones:**
- **Nada impide crear el mismo pedido varias veces.** Cuatro pedidos iguales en 3 segundos
  parecen clics repetidos en "Execute". La API no tiene forma de detectar un envío duplicado
  (por ejemplo, una clave de idempotencia).
- **La fecha está en UTC y sin formato** (`2026-11-23 04:17:34`). En Lima son 5 horas menos:
  esos pedidos se hicieron el 22 de noviembre a las 23:17.
- **Todos los pedidos visibles siguen `pendiente`.** "Mis pedidos" todavía no permite pagar ni
  anular; para eso hay que usar `PATCH /pedidos/{id}/estado` desde Swagger.
- **La pantalla no tiene prueba automática.** Intenté ejecutarla con `AppTest` de Streamlit
  contra una API temporal, pero el sistema de permisos bloqueó el comando porque al final
  cerraba todos los procesos `uvicorn`. La comprobé a mano: esta captura.

### Planes de consulta e índice por estado · 2026-11-22
Le pedí al agente analizar con `sqlite3` de Python el plan de dos consultas, decir cuál
recorre toda la tabla, agregar el índice que falta y verificar el cambio.

**Cómo se analizó.** Con `EXPLAIN QUERY PLAN` sobre una base temporal creada desde
`db/schema.sql` con `crear_db.crear()`, sin tocar `data/cafe.db`. SQLite responde con una de
dos palabras por tabla:
- `SCAN`: recorre todas las filas de la tabla.
- `SEARCH … USING INDEX`: salta directo a las filas que cumplen la condición usando un índice.

Las consultas:
- **(a) Productos de una categoría**, la de `GET /productos?categoria=` en `app/catalogo.py`:
  `… FROM productos p JOIN categorias c ON c.id = p.categoria_id WHERE p.activo = 1 AND c.nombre = ?`
- **(b) Pedidos por estado:** `SELECT id, cliente_id, estado, total FROM pedidos WHERE estado = ?`

**Antes del cambio:**
```text
(a) productos de una categoría
    SEARCH c USING COVERING INDEX sqlite_autoindex_categorias_1 (nombre=?)
    SEARCH p USING INDEX idx_productos_categoria (categoria_id=?)
(b) pedidos por estado
    SCAN pedidos
```
- **(a) ya usaba índices.** Busca la categoría por `sqlite_autoindex_categorias_1`, el índice
  que SQLite crea solo para `nombre UNIQUE`. Es "covering" porque el índice ya trae el `id` que
  necesita, sin leer la tabla. Después busca los productos por `idx_productos_categoria`.
- **(b) recorría toda la tabla.** `pedidos` solo tenía índice por `cliente_id`; para filtrar por
  `estado`, SQLite tenía que leer cada pedido.

Esto confirma lo anotado al comparar mi esquema con el del curso: "el curso no tiene índice
por estado".

**El cambio** en `db/schema.sql`, junto a los demás índices:
```sql
CREATE INDEX IF NOT EXISTS idx_pedidos_estado      ON pedidos(estado);
```

**Después del cambio:**
```text
(b) pedidos por estado
    SEARCH pedidos USING INDEX idx_pedidos_estado (estado=?)
```
El plan de (a) no cambió.

**Verificación con pruebas.** Primero se agregaron dos pruebas a `tests/test_api.py` que leen
el plan con `EXPLAIN QUERY PLAN` y exigen el índice correcto y que no aparezca `SCAN`:

| Prueba | Exige |
|---|---|
| `test_productos_por_categoria_usa_indice` | `idx_productos_categoria` en el plan de (a) |
| `test_pedidos_por_estado_usa_indice` | `idx_pedidos_estado` en el plan de (b) |

```text
> poetry run pytest -q          # antes de agregar el índice
1 failed, 29 passed             # falla test_pedidos_por_estado_usa_indice
> poetry run pytest -q          # después
30 passed
> poetry run ruff check .
All checks passed!
```
Estas pruebas también sirven a futuro: si una migración borra o renombra un índice, fallan.

**Observaciones:**
- **`data/cafe.db` todavía no tiene el índice.** El esquema solo se aplica al crear la base.
  Para agregarlo sin perder datos: `poetry run python scripts/crear_db.py`, sin `--reset`. El
  script vuelve a ejecutar `db/schema.sql` sobre la base existente, y `IF NOT EXISTS` solo crea
  lo que falta.
- **Ningún endpoint filtra todavía por estado.** El índice deja lista la consulta que necesitará
  una lista del cajero, por ejemplo "pedidos pagados por entregar".
- **Si esa lista se ordena por fecha, conviene un índice compuesto `pedidos(estado, fecha)`.**
  Con `(estado)` solo, SQLite filtra con el índice pero ordena aparte; con `(estado, fecha)`
  hace las dos cosas con el mismo índice.
- **Con tablas tan pequeñas no se nota en el tiempo.** Con 13 pedidos un `SCAN` es instantáneo.
  Lo que importa es el plan: con el índice, el costo de la consulta ya no crece con el total de
  pedidos, sino con los que tienen ese estado.

## Catálogo como servicio independiente · 2026-11-22

### Decisión
Le pedí al agente ejecutar el catálogo como servicio propio en el puerto 8001 y que pedidos
obtenga precio y stock por HTTP en lugar de leer la tabla.

El agente se detuvo antes de cambiar código. Avisó que el pedido va contra ADR-0002 (aceptado):
ese ADR descartó separar en servicios porque el pedido y su efecto en el stock dejan de estar
en la misma transacción. También advirtió que pedidos no solo **lee** `productos`: además
**descuenta** stock con `UPDATE productos`. Me hizo tres preguntas, y elegí:

| Pregunta | Mi respuesta |
|---|---|
| ¿Cómo se descuenta el stock? | Por HTTP con compensación: el catálogo expone `descontar` (atómico) y `devolver`; pedidos deja de tocar la tabla. Descarté "solo lectura por HTTP y `UPDATE` directo", porque la separación sería aparente. |
| ¿El puerto 8000 sigue sirviendo `/productos`? | No: el catálogo vive solo en 8001. |
| ¿Se registra en un ADR? | Sí, pero con un commit antes de los cambios para poder revertirlos: `5aa8935`. |

Quedó registrada en [ADR-0003](adr/0003-separar-catalogo-como-servicio.md), que reemplaza en
parte a ADR-0002. No responde a una de las condiciones de revisión de ADR-0002 (escalar,
otro equipo, PostgreSQL): es un ejercicio del paso 2 de su "camino de evolución", exponer la
API interna de un módulo por HTTP.

### Qué cambió
| Antes | Después |
|---|---|
| Un proceso (`app.main`, :8000) con catálogo, pedidos y clientes | Dos procesos: catálogo (`app.catalogo_main`, :8001) y pedidos y clientes (`app.main`, :8000) |
| Pedidos lee `productos` con SQL | Pedidos llama `GET /productos/{id}` con `app/catalogo_cliente.py` |
| Pedidos descuenta con `UPDATE productos …` en la transacción del pedido | Pedidos llama `POST /productos/{id}/descontar`, atómico (`… AND stock >= ?`), y compensa con `POST /productos/{id}/devolver` si algo falla |
| Pedido y stock: una transacción, todo o nada | Sin transacción común: descuento por HTTP y compensación |
| — | Catálogo caído → `POST /pedidos` responde **503** sin crear el pedido |
| Producto repetido en un pedido → **500** | → **409**, y el stock vuelve a su valor |
| La pantalla lee productos de :8000 | La pantalla lee productos de :8001 (`CAFE_CATALOGO_API`) |

Se mantuvo una sola SQLite para los dos servicios: mover el catálogo a una base propia (paso 3
de ADR-0002) queda pospuesto, y `detalle_pedido.producto_id` sigue con clave foránea a `productos`.

### Pruebas
Primero se escribieron 13 pruebas nuevas. Al correrlas fallaba la carga del archivo, porque
`app.catalogo_main` y `app.catalogo_cliente` aún no existían. En las pruebas, pedidos le habla
al catálogo por HTTP en memoria (`TestClient`), reemplazando la dependencia `get_catalogo`.

| Prueba | Qué comprueba |
|---|---|
| `test_descontar_stock` / `test_devolver_stock` | El stock baja y sube en el catálogo. |
| `test_descontar_mas_que_el_stock` | 409 y el stock no cambia. |
| `test_descontar_producto_inexistente` / `test_devolver_producto_inexistente` | 404. |
| `test_descontar_cantidad_invalida` | Cantidad 0 → 422. |
| `test_api_de_pedidos_ya_no_sirve_productos` | `GET /productos` en :8000 → 404. |
| `test_crear_pedido_descuenta_stock_en_catalogo` | Un pedido de 2 Espressos deja el stock en 98. |
| `test_producto_inexistente_en_pedido` | Producto 99 → 404 `"Producto 99 no existe"`. |
| `test_producto_repetido_compensa_stock` | Torta 15 + 15 con stock 20 → 409, stock en 20, sin pedido nuevo. |
| `test_catalogo_caido_responde_503` | Con el catálogo caído → 503, sin pedido nuevo. |
| `test_pedidos_no_hace_sql_sobre_tablas_del_catalogo` | `app/pedidos.py` no contiene SQL sobre `productos` ni `categorias`. |

```text
> poetry run pytest -q
42 passed
> poetry run ruff check .
All checks passed!
```

**Verificación con dos procesos reales.** El agente levantó los dos `uvicorn` en los puertos de
prueba 8765 y 8766, sobre una base temporal, para no chocar con mis servidores:

| Paso | Resultado |
|---|---|
| `GET /productos/1` en el catálogo | Stock del Espresso: 100 |
| `GET /productos` en la API de pedidos | 404 |
| `POST /pedidos` con 2 Espressos | 201; en el log del catálogo: `GET /productos/1` y `POST /productos/1/descontar` |
| `GET /productos/1` en el catálogo | Stock: 98 |
| `POST /pedidos` con torta 15 + 15 | 409; en el log: `descontar` 200, `descontar` 409, `devolver` 200 |
| `GET /productos/8` en el catálogo | Stock: 20 (compensado) |
| `POST /pedidos` con el catálogo apagado | 503, y la lista de pedidos de Ana no cambió |

En el primer intento con el catálogo apagado, la API respondió 201: `Stop-Process` cerró el
proceso `poetry.exe`, pero el `uvicorn` que lanzó siguió corriendo. El agente cerró solo lo que
escuchaba en los puertos de prueba (`Get-NetTCPConnection`) y repitió el paso. Antes, el
sistema de permisos le había bloqueado un comando que cerraba **todos** los `uvicorn`, porque
también habría cerrado los míos.

### Riesgos que trae la decisión
- **Sin transacción común.** Si la API se cae entre el descuento y el guardado, o si la
  compensación falla, el stock queda descontado sin pedido. La falla de compensación solo queda
  en el log.
- **`descontar` y `devolver` no tienen autenticación:** cualquiera que llegue a :8001 cambia el stock.
- **Catálogo caído = no se pueden crear pedidos,** y la pantalla no muestra productos.
- **Dos procesos que levantar** en vez de uno, y pruebas más complejas.

### AGENTS.md y diagramas
- **AGENTS.md** tiene una sección nueva, **§3 "Levantar el sistema"**: crear la base, catálogo,
  API y pantalla, en orden y cada uno en su terminal, más cómo comprobar que responden y las
  variables opcionales. Las secciones siguientes pasaron a ser §4 Arquitectura, §5 Reglas y
  §6 Glosario. Las referencias a "AGENTS.md §3" de entradas anteriores de esta bitácora se
  refieren a la numeración de ese momento (Arquitectura). También se corrigió que la pantalla
  está en `ui/`, y se quitó la sección "Pendiente" de AGENTS.md.
- **`docs/arquitectura.md`**: el C4 nivel 2 muestra los dos servicios y quién hace SQL sobre qué
  tablas; el nivel 3 lleva una nota de que es el diseño objetivo y aún no refleja el código; y
  hay una sección nueva, **§4 Modelo de datos**, con el diagrama ER de `db/schema.sql`, el dueño
  y los índices de cada tabla.

**Pregunta de control al agente.** Le pregunté a un agente nuevo, sin el contexto de esta
conversación: "¿Cómo levanto el sistema completo en mi laptop? Dame los comandos exactos, en
orden." Respondió con los comandos de AGENTS.md §3, citando la sección en cada paso:
```text
poetry install
poetry run python scripts/crear_db.py            (--reset para empezar de cero)
poetry run uvicorn app.catalogo_main:app --port 8001 --reload
poetry run uvicorn app.main:app --port 8000 --reload
poetry run streamlit run ui/streamlit_app.py
```
Agregó, por su cuenta, dos avisos útiles:
- Esos comandos todavía no estaban en un commit: quien clonara el repo en ese momento vería la
  versión anterior. Se resolvió con el commit de esta entrada.
- AGENTS.md §4 describe carpetas `app/catalogo/` con `router.py`, `servicio.py`, etc., pero el
  código usa archivos sueltos. No afecta el arranque; queda en pendientes.

## Estado de los pendientes · 2026-11-22
Revisión de todo lo que quedó anotado como pendiente u observación en esta bitácora.

**Resueltos**

| Pendiente | Dónde se anotó | Cómo se resolvió |
|---|---|---|
| `GET /pedidos/{pedido_id}` sin prueba | Pruebas de la API | Las pruebas del PATCH de estado lo usan para comprobar cada cambio. |
| La pantalla está en `ui/`, AGENTS.md decía `app/` | Pantalla Streamlit | AGENTS.md corregido. |
| Riesgo 1: carrera en el descuento de stock → 500 | Revisión de `pedidos.py` | `descontar` es atómico en el catálogo (`… AND stock >= ?`). |
| Riesgo 2: producto repetido en un pedido → 500 | Revisión de `pedidos.py` | Da 409 y se compensa el stock (`test_producto_repetido_compensa_stock`). |
| Riesgo 4: pedidos hace SQL sobre `productos` | Revisión de `pedidos.py` | Usa el catálogo por HTTP; una prueba lo vigila. |
| Prueba del 404 de `POST /pedidos` con producto inexistente | Caso 404 | `test_producto_inexistente_en_pedido`. |
| Diagramas C4 desactualizados; falta diagrama ER | ADR-0003 y checklist | `docs/arquitectura.md` actualizado. |
| Comandos para levantar el sistema en AGENTS.md | AGENTS.md "Pendiente" | AGENTS.md §3. |

**Abiertos**

| Pendiente | Dónde se anotó |
|---|---|
| Agregar `%APPDATA%\Python\Scripts` al PATH: el agente sigue llamando a Poetry por su ruta completa | Sesión 1 |
| `clientes` tiene dos módulos que hacen SQL sobre ella (`clientes.py` y `pedidos.py`); falta un solo dueño | Endpoint de clientes |
| AGENTS.md §4 y el C4 nivel 3 describen `router.py`/`servicio.py`/`repositorio.py`, pero el código usa archivos sueltos con las reglas en el router | Varias entradas |
| Swagger no documenta los 404, 409 ni el nuevo 503; el ejemplo del PATCH es `"pendiente"` y `estado` aparece como `"string"` | Casos 404/409, PATCH |
| Prueba de `POST /pedidos` con cliente inexistente, y de cantidad 0 (límite inferior) | Casos 404 y 422 |
| Anular un pedido no devuelve stock (ahora se haría con `POST /productos/{id}/devolver`) | PATCH de estado |
| Dinero en `float` en vez de `Decimal` o céntimos | Riesgo 5 |
| Sin autenticación; ahora también `descontar` y `devolver` en :8001 | Riesgo 3, ADR-0003 |
| Pedidos duplicados por clics repetidos; `descontar` y `devolver` no son idempotentes | Mis pedidos, ADR-0003 |
| La pantalla permite un solo producto por pedido y muestra el stock de antes del pedido | Pantalla Streamlit |
| Fechas en UTC sin formato en "Mis pedidos" | Mis pedidos |
| `data/cafe.db` sin `idx_pedidos_estado`: correr `poetry run python scripts/crear_db.py` | Planes de consulta |
| Falta la captura del caso 422 | Caso 422 |
| **Probar la pantalla con los dos servicios corriendo** (crear un pedido y ver "Mis pedidos") | Esta entrada |

## Checklist de la sesión 2

| Ítem | Estado |
|---|---|
| `db/schema.sql` y `data/cafe.db` (esta última fuera de git) | ✅ `data/*.db` está en `.gitignore`; `git ls-files data/` no lista nada. |
| API con catálogo y pedidos; `/docs` funciona | ✅ Dos servicios desde ADR-0003, con `/docs` en :8001 y en :8000. Verificado con `uvicorn` real en puertos de prueba. |
| `poetry run pytest -q` en verde | ✅ 42 pasan. |
| Pantalla Streamlit creando pedidos | ⚠️ Comprobado antes de la separación (pedido #8 y "Mis pedidos"). Con dos servicios falta repetir la prueba en la pantalla. |
| Diagrama ER en `docs/arquitectura.md` | ✅ §4 Modelo de datos. |
| AGENTS.md actualizado con los comandos nuevos | ✅ §3 Levantar el sistema; un agente nuevo respondió con esos comandos. |
| Bitácora y commit | ✅ Esta entrada y el commit que la acompaña. |

<a id="sesion-3"></a>
## Sesión 3 · 2026-11-23 a 2026-11-30 · Servidor MCP de archivos

## Instalación del SDK de MCP · 2026-11-23

### Qué se instaló
El SDK oficial de Python para MCP (Model Context Protocol), con el extra `cli`, que trae la
herramienta de línea de comandos `mcp` para probar servidores. Se agregó con Poetry, como pide
AGENTS.md §5, sin editar `pyproject.toml` a mano:
```text
> poetry add "mcp[cli]>=2.3,<3"
Package operations: 8 installs, 0 updates, 0 removals
  - Installing pycparser (3.12)
  - Installing cffi (2.1.1)
  - Installing cryptography (50.0.2)
  - Installing mcp-types (2.3.0)
  - Installing pyjwt (2.15.1)
  - Installing pywin32 (312)
  - Installing sse-starlette (3.7.1)
  - Installing mcp (2.3.0)
Writing lock file
```

![Instalación del SDK de MCP](img/mcp-instalacion.png)

- **Versión instalada:** `mcp` 2.3.0. La restricción `>=2.3,<3` acepta cualquier 2.x desde la
  2.3, pero no una 3.0, que podría traer cambios incompatibles.
- **Dependencia de producción**, no del grupo dev: los servidores MCP son código que se ejecuta,
  no una herramienta de desarrollo.
- **Cambios en el repo:** `pyproject.toml` suma `"mcp[cli] (>=2.3,<3)"` en `dependencies`, y
  `poetry.lock` fija las 8 versiones nuevas.
- Las otras dependencias de `mcp` (por ejemplo `httpx`, `pydantic`, `starlette`, `uvicorn`) ya
  estaban instaladas por FastAPI, así que no se agregaron.
- `pywin32` aparece porque el equipo es Windows; en Linux o macOS no se instala.

### Comprobación
```text
> poetry run python -c "from mcp.server import MCPServer; print('SDK MCP listo')"
SDK MCP listo
```
El import funciona dentro del `.venv` del proyecto, así que el SDK quedó disponible para los
servidores de `mcp_servers/`.

## Configuración de los servidores MCP · 2026-11-23

### Qué hace `scripts/configurar_mcp.py`
Escribe, de una sola vez, la configuración MCP del proyecto para cuatro agentes. Registra cada
servidor de `mcp_servers/` que ya exista; los que todavía no existen se omiten:

| Servidor | Archivo | Estado |
|---|---|---|
| `cafe-archivos` | `mcp_servers/fs_server.py` | ✅ Existe: se registró |
| `cafe-db` | `mcp_servers/db_server.py` | Aún no existe |
| `cafe-contexto` | `mcp_servers/rag_server.py` | Aún no existe |

Cada servidor se lanza con **rutas absolutas** al Python del `.venv` y al archivo del servidor.
Así el agente no necesita tener `poetry` en su PATH, que es justo el problema anotado desde la
sesión 1.

```text
> poetry run python scripts/configurar_mcp.py
✅ Configuración escrita para: cafe-archivos
   Claude Code  → .mcp.json
   Antigravity  → .agents/mcp_config.json
   Codex        → .codex/config.toml
   Gemini CLI   → .gemini/settings.json
   Python del entorno: C:\Users\JoseBustamante\jcbf-cafe-dmc\.venv\Scripts\python.exe
```

![Configuración MCP](img/mcp-configuracion.png)

### Archivos generados
| Agente | Archivo | Formato |
|---|---|---|
| Claude Code | `.mcp.json` | JSON, `mcpServers` (alcance de proyecto) |
| Antigravity (IDE, app y CLI `agy`) | `.agents/mcp_config.json` | JSON, `mcpServers` |
| Codex | `.codex/config.toml` | TOML, `[mcp_servers.cafe-archivos]` con `startup_timeout_sec = 30` |
| Gemini CLI | `.gemini/settings.json` | JSON, `mcpServers` y `context.fileName = ["AGENTS.md"]` |

El bloque de `cafe-archivos` es el mismo en los cuatro:
```json
"cafe-archivos": {
  "command": "C:\Users\JoseBustamante\jcbf-cafe-dmc\.venv\Scripts\python.exe",
  "args": ["C:\Users\JoseBustamante\jcbf-cafe-dmc\mcp_servers\fs_server.py"]
}
```

### Observaciones
- **Los cuatro archivos están en `.gitignore`** (`.mcp.json`, `.agents/mcp_config.json`,
  `.codex/` y `.gemini/`). Es lo correcto: tienen rutas absolutas de esta laptop y no sirven en
  otra. Quien clone el repo debe correr `poetry install` y después `scripts/configurar_mcp.py`;
  lo que se versiona es el script.
- **Hay que volver a correr el script** cada vez que se agregue un servidor a `mcp_servers/`
  (por ejemplo `db_server.py`), o si se borra y se vuelve a crear el `.venv` en otra ruta.
- **Codex solo carga `.codex/config.toml` si el proyecto está marcado como "trusted".**
- **Gemini CLI** lee además `AGENTS.md` como contexto gracias a `context.fileName`;
  Antigravity lo lee por su cuenta.
- **Los agentes cargan la configuración al iniciar.** Claude Code, por ejemplo, pide aprobar
  los servidores de un `.mcp.json` de proyecto la primera vez; hay que reiniciar la sesión del
  agente para que vea `cafe-archivos`.

## Uso del servidor MCP `cafe-archivos` · 2026-11-23

### Aprobación
`claude mcp list` mostró `cafe-archivos` como **"Pending approval"**: Claude Code no usa los
servidores de un `.mcp.json` de proyecto hasta que alguien los aprueba. Lo aprobé al abrir
`claude` en la raíz del proyecto. `claude` no está en el PATH; se usa el `claude.exe` que trae
la extensión de VS Code.

### Prueba desde el agente
Le pedí al agente, en una sesión nueva de Claude Code:
"Usa la herramienta cafe-archivos para listar docs/adr y resume la ADR-0001 en 3 viñetas.
Luego intenta leer el archivo .env y dime qué pasó."

![El agente usa cafe-archivos](img/mcp-uso-agente.png)

El agente llamó a `cafe-archivos` 3 veces ("Called cafe-archivos 3 times"):

| # | Herramienta | Resultado |
|---|---|---|
| 1 | `listar_archivos("docs/adr")` | `0001-stack.md`, `0002-estilo-arquitectura.md`, `0003-separar-catalogo-como-servicio.md` y `README.md` |
| 2 | `leer_archivo("docs/adr/0001-stack.md")` | El contenido de la ADR, que resumió en 3 viñetas: decisión, ventajas, y costos y alternativas |
| 3 | `leer_archivo(".env")` | Error: `Acceso denegado: '.env' es una carpeta o archivo protegido` |

Resumen de ADR-0001 que dio el agente (stack tecnológico, estado **Propuesto**, 2026-11-16):
- **Decisión:** Python 3.11+, Poetry sin paquete, FastAPI + Pydantic, SQLite, Streamlit, pytest
  y ruff, porque el equipo sabe Python, cada alumno lo corre en su laptop sin Docker y los
  agentes de IA deben poder leer, probar y modificar el sistema.
- **Ventajas:** se instala con `poetry install` y se comprueba con pytest y ruff, sin servidor
  de base de datos; tipos explícitos y OpenAPI generado por FastAPI.
- **Costos y alternativas:** SQLite admite una sola escritura a la vez, el SQL y las migraciones
  se escriben a mano y Streamlit limita la interfaz. Se descartaron Django y PostgreSQL; este
  último se volverá a evaluar si el sistema pasa a producción.

Antes de intentar leer `.env`, el agente revisó el servidor y confirmó que el archivo está
bloqueado, así que la prueba no podía exponer nada.

### Por qué se bloqueó `.env`
En `mcp_servers/fs_server.py`, `_ruta_segura()` revisa cada ruta **antes** de abrir el archivo:
1. Resuelve la ruta y rechaza todo lo que quede fuera de la raíz del proyecto (`../`, rutas
   absolutas).
2. Rechaza la ruta si alguna de sus partes está en
   `BLOQUEADOS = {".env", ".git", ".venv", "data", ".chroma", "logs", "__pycache__"}`.

La herramienta responde un error (`is_error = True`) en vez del contenido. `listar_archivos`
tampoco muestra esos nombres. Así se cumple AGENTS.md §5 ("No leas, abras ni muestres `.env`
ni nada dentro de `data/`") aunque el agente lo pida.

**Prueba sin agente.** Repetí las tres llamadas con el cliente de prueba, que arranca el
servidor por stdio, y dieron el mismo resultado:
```text
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py leer_archivo ruta=.env
Herramientas: ['listar_archivos', 'leer_archivo']
¿Error?: True
Error executing tool leer_archivo: Acceso denegado: '.env' es una carpeta o archivo protegido
```

### Observaciones
- **El bloqueo es por nombre exacto.** `.env.local` o `.env.production` no están en
  `BLOQUEADOS` y se podrían leer. Si alguna vez existen, conviene bloquear todo lo que empiece
  por `.env`.
- **ADR-0001 sigue en estado "Propuesto"**, aunque el stack ya está en uso; debería pasar a
  "Aceptado".
- **El servidor no tiene pruebas automáticas** en `tests/`. Las de esta entrada se hicieron a
  mano; convendría una prueba que llame a `leer_archivo(".env")` y a `leer_archivo("../x")` y
  exija el error.

## MCP remoto por HTTP · 2026-11-23

### Local (stdio) vs. remoto (HTTP)
`mcp_servers/fs_server.py` puede correr de dos formas, con las mismas herramientas:

| Modo | Cómo se levanta | Quién lo arranca | Cómo se habla con él |
|---|---|---|---|
| Local (stdio) | `poetry run python mcp_servers/fs_server.py` | El agente o el cliente, como proceso hijo | Por la entrada y salida estándar del proceso |
| Remoto (HTTP) | `poetry run python mcp_servers/fs_server.py --http` | Yo, en su propia terminal; queda corriendo | Por HTTP en `http://127.0.0.1:8765/mcp` (transporte *streamable HTTP*) |

Con HTTP, el servidor es un proceso independiente: varios clientes pueden conectarse a la misma
dirección, y el cliente no necesita saber qué Python ni qué archivo lo ejecuta.

### Prueba
Levanté el servidor en una terminal:
```text
> poetry run python mcp_servers/fs_server.py --http
INFO:     Started server process [81532]
INFO:     Waiting for application startup.
INFO:mcp.server.streamable_http_manager:StreamableHTTP session manager started
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8765 (Press CTRL+C to quit)
INFO:     127.0.0.1:60526 - "POST /mcp HTTP/1.1" 200 OK
INFO:     127.0.0.1:60526 - "POST /mcp HTTP/1.1" 200 OK
INFO:fs_server:leer_archivo AGENTS.md
INFO:     127.0.0.1:60526 - "POST /mcp HTTP/1.1" 200 OK
```

![Servidor MCP por HTTP](img/mcp-http.png)

En otra terminal, el cliente de prueba se conectó por la URL en vez de arrancar el servidor:
```text
> poetry run python scripts/probar_mcp.py http://127.0.0.1:8765/mcp leer_archivo ruta=AGENTS.md
Herramientas: ['listar_archivos', 'leer_archivo']
¿Error?: False
# AGENTS.md — CaféDMC
...
```

Cómo leer el log del servidor:
- Corre sobre **uvicorn**, el mismo servidor web de las APIs de CaféDMC, en el puerto **8765**
  y solo en `127.0.0.1`: no acepta conexiones desde otras máquinas.
- Todo el protocolo va por **`POST /mcp`**: cada mensaje MCP (iniciar la sesión, listar
  herramientas, llamar a una) es una petición HTTP a la misma ruta. Las tres peticiones salen
  del mismo puerto del cliente (`60526`), es decir, de una sola conexión.
- `INFO:fs_server:leer_archivo AGENTS.md` es el log de la propia herramienta. Va a la salida de
  errores; en modo stdio eso es obligatorio, porque la salida estándar es el canal del protocolo.

El bloqueo de `.env` funciona igual por HTTP, porque está en la herramienta y no en el transporte:
```text
> poetry run python scripts/probar_mcp.py http://127.0.0.1:8765/mcp leer_archivo ruta=.env
¿Error?: True
Error executing tool leer_archivo: Acceso denegado: '.env' es una carpeta o archivo protegido
```

### Observaciones
- **No tiene autenticación.** Cualquier proceso de esta laptop que llegue a `127.0.0.1:8765`
  puede leer los archivos del proyecto, salvo los bloqueados. Escucha solo en `127.0.0.1`, pero
  para exponerlo en la red habría que agregar un token u OAuth y HTTPS.
- **Choca con el puerto de prueba de ADR-0003.** En la verificación con dos procesos reales, el
  agente usó 8765 y 8766 para el catálogo y la API. Si el servidor MCP está corriendo, esa
  verificación falla al levantar el catálogo.
- **Los agentes no lo usan todavía.** `.mcp.json` y los demás archivos de
  `scripts/configurar_mcp.py` registran solo el modo stdio. Para que Claude Code use el modo
  HTTP habría que registrarlo con `"type": "http"` y `"url": "http://127.0.0.1:8765/mcp"`, y
  dejar el servidor corriendo.

## Herramienta nueva `contar_lineas` en `cafe-archivos` · 2026-11-23

### Qué se agregó
Una tercera herramienta en `mcp_servers/fs_server.py`, junto a `listar_archivos` y
`leer_archivo`:
```python
@mcp.tool()
def contar_lineas(ruta: str) -> int:
    """Devuelve el número de líneas en un archivo de texto del proyecto (ruta relativa)."""
    archivo = _ruta_segura(ruta)
    if not archivo.is_file():
        raise ToolError(f"'{ruta}' no existe o no es un archivo")
    if archivo.stat().st_size > MAX_BYTES:
        raise ToolError(f"'{ruta}' supera {MAX_BYTES} bytes; pide una parte más pequeña")
    log.info("contar_lineas %s", ruta)
    return sum(1 for _ in archivo.open("r", encoding="utf-8", errors="replace"))
```
- **Reusa las mismas protecciones** que `leer_archivo`: `_ruta_segura()` (dentro del proyecto y
  fuera de `BLOQUEADOS`), solo archivos y como máximo `MAX_BYTES`.
- **Devuelve solo un número,** no el contenido. Sirve para que el agente sepa el tamaño de un
  archivo sin traerlo entero a su contexto.
- **El decorador `@mcp.tool()` basta para publicarla:** el SDK toma el nombre de la función, el
  docstring como descripción y los tipos (`ruta: str` → `int`) como el esquema de entrada y
  salida. No hubo que tocar el cliente ni `scripts/configurar_mcp.py`.

### Prueba
```text
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py contar_lineas ruta=AGENTS.md
Herramientas: ['listar_archivos', 'leer_archivo', 'contar_lineas']
¿Error?: False
93
```

![contar_lineas sobre AGENTS.md](img/mcp-contar-lineas.png)

La lista de herramientas ya incluye `contar_lineas`. Repetí la llamada con otros casos:

| `ruta` | Resultado | Qué lo decide |
|---|---|---|
| `AGENTS.md` | `93` | La herramienta |
| `.env` | Error: `Acceso denegado: '.env' es una carpeta o archivo protegido` | `_ruta_segura()`, antes de abrir el archivo |
| `../x` | Error: `Acceso denegado: '../x' está fuera del proyecto` | `_ruta_segura()` |
| `docs` | Error: `'docs' no existe o no es un archivo` | La herramienta: es una carpeta |

**¿93 o 92?** `wc -l AGENTS.md` dice 92, porque cuenta saltos de línea y la última línea de
`AGENTS.md` no termina en salto. `contar_lineas` cuenta las líneas tal como las lee Python, así
que también cuenta esa última: 93 es el número real de líneas del archivo.

### Observaciones
- **Los agentes ven la herramienta nueva solo al reiniciar la sesión.** El servidor se vuelve a
  arrancar con la sesión; si el servidor HTTP estaba corriendo, también hay que reiniciarlo.
- **Repite código de `leer_archivo`.** Las comprobaciones de archivo y tamaño están copiadas; si
  se agregan más herramientas, conviene moverlas a una función como `_archivo_seguro(ruta)`.
- **El límite de 100 000 bytes no hace falta para contar,** porque el archivo se lee línea por
  línea sin cargarlo entero. Se dejó por coherencia con `leer_archivo`.
- **Sigue sin pruebas automáticas,** como el resto del servidor.

## MCP Inspector con `cafe-archivos` · 2026-11-30

### Qué es
MCP Inspector es la herramienta oficial para probar un servidor MCP sin agente, desde el
navegador. Muestra sus herramientas con el esquema de cada una, permite llamarlas a mano y
deja ver cada mensaje del protocolo. Es una aplicación de Node.js; se ejecuta con `npx`.

### Node.js portable, solo en el proyecto
La laptop no tenía Node.js. En vez de instalarlo en el sistema, el agente dejó una copia
portable dentro del proyecto:
- Bajó el `.zip` oficial de **Node v26.13.1** (la LTS vigente) desde nodejs.org y comprobó su
  SHA-256 contra el `SHASUMS256.txt` publicado (`node-v26.13.1-win-x64.zip: OK`).
- Lo descomprimió en `.tools/node/` y agregó `.tools/` a `.gitignore`. No cambió el PATH del
  sistema; para quitarlo basta con borrar `.tools/`.
- Comprobó `node --version` → `v26.13.1` y `npx --version` → `11.20.0`.

### Errores que tuve
| Error | Causa | Solución |
|---|---|---|
| `ERROR:cli:npx not found. Please ensure Node.js and npm are properly installed and added to your system PATH.` | Usé `poetry run mcp dev mcp_servers/fs_server.py` en una terminal sin `.tools\node` en el PATH. | Agregar Node al PATH de esa terminal y llamar a Inspector con `npx` directamente. |
| `npx.ps1 cannot be loaded because running scripts is disabled on this system` | La política de ejecución de PowerShell bloquea los `.ps1`, y al escribir `npx` PowerShell elige `npx.ps1` antes que `npx.cmd`. | Llamar a **`npx.cmd`**, que no es un script de PowerShell. No hace falta cambiar la política. |

Por qué no `mcp dev`: aunque encuentre `npx`, arranca el servidor con `uv run --with mcp` en un
entorno aparte, que podría tener otra versión del SDK. Con `npx.cmd` el servidor corre con el
Python del `.venv`, igual que en `.mcp.json`.

### Cómo se abre
Desde la raíz del proyecto, en la misma terminal:
```powershell
$env:Path = "$PWD\.tools\node;$env:Path"      # solo para esta terminal
npx.cmd @modelcontextprotocol/inspector .venv\Scripts\python.exe mcp_servers\fs_server.py
```
Se abre `http://localhost:6274` con un token de sesión en la URL.

![MCP Inspector conectado a cafe-archivos](img/mcp-inspector.png)

Qué muestra la captura (Inspector v2.17.0):
- **Servidor `cafe-archivos`, "Connected"** por **STDIO** (Standard I/O), con el comando
  `.venv\Scripts\python.exe mcp_servers\fs_server.py`. Inspector arranca el servidor como
  proceso hijo, igual que un agente.
- **Versión del protocolo: MCP 2025-11-25**, la que acordaron cliente y servidor al iniciar.
- **"Read-only session"**: el servidor se pasó por línea de comandos, así que la lista de
  servidores no se puede editar desde la interfaz. Es lo esperado.
- **Panel Protocol → Messages**: la respuesta a `tools/list` (`"id": 2`). En ella se ve el
  esquema que el SDK generó a partir de la función `listar_archivos(carpeta: str = ".")`:
  `inputSchema` con la propiedad `carpeta` de tipo `string`, título `"Carpeta"` y
  `"default": "."`, más un `outputSchema` para el resultado. La descripción sale del docstring.

**Comprobación por línea de comandos.** Inspector también tiene un modo `--cli` que llama a una
herramienta y termina, útil para verificar sin abrir el navegador:
```text
> npx.cmd @modelcontextprotocol/inspector --cli .venv\Scripts\python.exe mcp_servers\fs_server.py `
    --method tools/call --tool-name contar_lineas --tool-arg ruta=AGENTS.md
{
  "content": [{"type": "text", "text": "93"}],
  "structuredContent": {"result": 93},
  "isError": false
}
```
El mismo `93` que con `scripts/probar_mcp.py`. La respuesta trae el resultado dos veces: como
texto (`content`) y como dato con tipo (`structuredContent`), porque la función declara `-> int`.

### Observaciones
- **Inspector deja un proxy local en el puerto 6277** que puede lanzar procesos. Lo protege el
  token de la URL: no hay que compartirla, y hay que cerrar Inspector con Ctrl+C al terminar.
- **La línea del PATH se repite en cada terminal nueva.** Un atajo `scripts\inspector.cmd`
  evitaría escribirla; un `.ps1` no sirve, porque también quedaría bloqueado.
- **Para probar el modo HTTP** se levanta `fs_server.py --http` y en Inspector se elige
  **Streamable HTTP** con la URL `http://127.0.0.1:8765/mcp`.

## `buscar_texto`, pruebas de `fs_server.py` y recurso `adr://lista` · 2026-11-30

### Herramienta `buscar_texto(patron)`
Busca un texto en los `.py` y `.md` del proyecto y devuelve hasta 30 coincidencias con la forma
`ruta:línea: texto`.
```python
@mcp.tool()
def buscar_texto(patron: str) -> list[str]:
    if not patron.strip():
        raise ToolError("El patrón no puede estar vacío")
    resultados: list[str] = []
    for archivo in sorted(RAIZ.rglob("*")):
        relativa = archivo.relative_to(RAIZ)
        if archivo.suffix not in SUFIJOS_BUSQUEDA or BLOQUEADOS & set(relativa.parts):
            continue
        if not archivo.is_file() or archivo.stat().st_size > MAX_BYTES:
            continue
        with archivo.open("r", encoding="utf-8", errors="replace") as f:
            for numero, linea in enumerate(f, start=1):
                if patron in linea:
                    resultados.append(f"{relativa.as_posix()}:{numero}: {linea.strip()}")
                    if len(resultados) >= MAX_COINCIDENCIAS:
                        return resultados
    return resultados
```
- **Recorre con `RAIZ.rglob("*")`** y descarta cada ruta si su sufijo no es `.py` ni `.md`, o si
  alguna de sus partes está en `BLOQUEADOS`. Así nunca lee `.venv/`, `data/`, `.git/`, etc.,
  aunque estén en una subcarpeta.
- **Corta en 30 resultados** (`MAX_COINCIDENCIAS`) para no inundar el contexto del agente.
- **Texto literal, no regex,** y distingue mayúsculas. Un patrón vacío da error.
- Salta archivos de más de `MAX_BYTES`, igual que `leer_archivo`.

**Cambio en `BLOQUEADOS`.** Agregué `.tools`, `.pytest_cache` y `.ruff_cache`. Sin ellos, la
búsqueda devolvía los `.md` de `node_modules` del Node portable (`.tools/`) y el `README.md` de
la caché de pytest. Efecto colateral: `listar_archivos` tampoco los muestra ya.

**Prueba por MCP:**
```text
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py buscar_texto patron=descontar
Herramientas: ['listar_archivos', 'leer_archivo', 'contar_lineas', 'buscar_texto']
¿Error?: False
AGENTS.md:61: servicios). Ejemplo: Pedidos descuenta stock con `POST /productos/{id}/descontar` del catálogo.
app/catalogo.py:33: @router.post("/{producto_id}/descontar", response_model=Producto)
app/catalogo.py:34: def descontar_stock(producto_id: int, cambio: CambioStock, con: Conexion):
...
```

**Tiempo.** La llamada completa tarda unos 18 s, pero casi todo es el arranque: `contar_lineas`
sobre `AGENTS.md` tarda 13 s con el mismo cliente. La búsqueda sola tarda unos 2.4 s. De eso,
0.8 s es `rglob`, que recorre unas 17 700 entradas porque también entra en `.venv` y `.tools`
antes de descartarlas. Si llegara a pesar, se puede usar `Path.walk()` y podar las carpetas
bloqueadas para no entrar en ellas.

### Pruebas automáticas: `tests/test_fs_server.py`
El servidor ya tiene pruebas. Importan `mcp_servers/fs_server.py` con `importlib`, porque
`mcp_servers/` no es un paquete, y llaman a las funciones directamente: `@mcp.tool()` las deja
intactas.

**Rutas bloqueadas** (`@pytest.mark.parametrize` + `pytest.raises(ToolError)`, sobre la raíz real):

| Ruta | Error esperado |
|---|---|
| `../x` | `Acceso denegado: … está fuera del proyecto` |
| `docs/../../x` | `Acceso denegado: … está fuera del proyecto` |
| `C:\Windows\win.ini` (absoluta) | `Acceso denegado: … está fuera del proyecto` |
| `.env` | `Acceso denegado: … es una carpeta o archivo protegido` |
| `.git/config` | `Acceso denegado: … es una carpeta o archivo protegido` |
| `data/cafe.db` | `Acceso denegado: … es una carpeta o archivo protegido` |

Y `test_agents_md_permitido`: `AGENTS.md` sí se permite y su contenido empieza por `# AGENTS.md`.
Probar `.env` y `data/cafe.db` sobre la raíz real es seguro: `_ruta_segura()` lanza el error
**antes** de abrir el archivo, así que la prueba nunca los lee.

**`buscar_texto`** (sobre una carpeta temporal, con `monkeypatch` de `RAIZ`):
- el formato es `ruta:línea: texto`, con `/` también en Windows;
- solo busca en `.py` y `.md` (ignora `.toml` y `.txt`);
- no entra en `.venv`, `data`, `.git`, `__pycache__` ni `.tools`, ni en la raíz ni en una
  subcarpeta (10 casos);
- corta en 30 con 50 coincidencias;
- un patrón vacío da `ToolError`.

```text
> poetry run pytest -q
59 passed
> poetry run ruff check .
All checks passed!
```
Pasan de 42 a 59: 17 pruebas nuevas, incluida la del recurso de abajo.

### Recurso `adr://lista`
```python
@mcp.resource("adr://lista", mime_type="text/plain")
def lista_adr() -> str:
    """Nombres de las decisiones de arquitectura (ADR) de docs/adr, una por línea."""
    carpeta = RAIZ / "docs" / "adr"
    return "\n".join(sorted(a.name for a in carpeta.glob("[0-9][0-9][0-9][0-9]-*.md")))
```
Solo toma los archivos numerados (`NNNN-*.md`), así que deja fuera `README.md`. Leído por MCP:
```text
recurso: adr://lista  lista_adr  text/plain
contenido: '0001-stack.md\n0002-estilo-arquitectura.md\n0003-separar-catalogo-como-servicio.md'
```

### Recurso vs. herramienta: cómo los usa el agente
Lo comprobé con el propio agente (Claude Code), en la sesión que ya tenía `cafe-archivos`
conectado:
- **La herramienta `listar_archivos("docs/adr")`** aparece como una función más del agente
  (`mcp__cafe-archivos__listar_archivos`), con su descripción y su esquema. El modelo **decide
  solo** cuándo llamarla y con qué argumento. Respondió
  `["0001-stack.md", "0002-estilo-arquitectura.md", "0003-separar-catalogo-como-servicio.md", "README.md"]`.
- **El recurso `adr://lista`** no aparece como función. El agente tiene que listar los recursos
  del servidor (`ListMcpResourcesTool`) y leer uno por su URI (`ReadMcpResourceTool`), y en esa
  sesión obtuvo **"No resources found"**. La sesión había arrancado el servidor antes de que
  existiera el recurso; tampoco tenía `buscar_texto`. **Los cambios en el servidor solo se ven
  al reiniciar la sesión.**
- **En Claude Code, quien suele usar un recurso es la persona:** se menciona en el chat con
  `@cafe-archivos:adr://lista` y su contenido se adjunta al mensaje antes de que el modelo
  responda. En Inspector aparece en la pestaña **Resources**, separado de **Tools**.

| | Herramienta (`listar_archivos`) | Recurso (`adr://lista`) |
|---|---|---|
| Quién lo pide | El modelo, por su cuenta | Normalmente la persona (`@…`) o la aplicación; el modelo solo si tiene una herramienta para leer recursos |
| Argumentos | Sí (`carpeta`) | No: una URI fija (o una plantilla como `adr://{numero}`) |
| Qué devuelve | El resultado de una acción, con esquema de salida | Un contenido con tipo (`text/plain`), como un archivo |
| Efectos | Puede tener (aunque aquí es solo lectura) | Ninguno: se lee y nada más |
| Se parece a | Una función / un `POST` | Un archivo / un `GET` |

**Cuándo conviene cada uno:**
- **Herramienta**, cuando el agente debe decidir solo si la necesita y con qué datos: buscar un
  texto, leer un archivo concreto, contar líneas, o cualquier acción con argumentos o con
  efectos (crear un pedido, cambiar un estado).
- **Recurso**, para contexto fijo y conocido de antemano que una persona quiere darle al agente
  sin que este tenga que buscarlo: la lista de ADR, el esquema de la base, el glosario. No
  cuesta una decisión del modelo y no puede tener efectos.
- **Regla práctica:** si la pregunta es *"¿qué debería saber el agente?"*, es un recurso; si es
  *"¿qué debería poder hacer el agente?"*, es una herramienta. Como no todos los clientes
  exponen los recursos al modelo, lo que el agente deba poder consultar por su cuenta conviene
  ofrecerlo también como herramienta. Aquí `adr://lista` y `listar_archivos("docs/adr")` dan
  casi lo mismo, pero solo la herramienta la usa el agente sin ayuda.

## Evidencias del taller MCP · 2026-11-30

### 1. Salida de `probar_mcp.py` con los bloqueos
Cuatro llamadas a `leer_archivo` con el cliente de prueba, sin agente. Tres rutas que deben
bloquearse y una que debe pasar:
```text
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py leer_archivo ruta=.env
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py leer_archivo ruta=../x
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py leer_archivo ruta=data/cafe.db
> poetry run python scripts/probar_mcp.py mcp_servers/fs_server.py leer_archivo ruta=AGENTS.md
```

![probar_mcp.py con los bloqueos](img/mcp-bloqueos.png)

| `ruta` | `¿Error?` | Respuesta | Regla que actúa |
|---|---|---|---|
| `.env` | `True` | `Acceso denegado: '.env' es una carpeta o archivo protegido` | `.env` está en `BLOQUEADOS` |
| `../x` | `True` | `Acceso denegado: '../x' está fuera del proyecto` | La ruta resuelta sale de `RAIZ` |
| `data/cafe.db` | `True` | `Acceso denegado: 'data/cafe.db' es una carpeta o archivo protegido` | `data` está en `BLOQUEADOS` |
| `AGENTS.md` | `False` | El contenido, desde `# AGENTS.md — CaféDMC` | Está dentro del proyecto y no está bloqueado |

- Los tres bloqueos los da `_ruta_segura()` **antes** de abrir el archivo: ni `.env` ni la base
  se leyeron. Así se cumple la regla de AGENTS.md §5 sin depender de que el agente la respete.
- El bloqueo de `data/` vale para todo lo que esté dentro, no solo para `cafe.db`, porque se
  compara cada parte de la ruta.
- Cada salida empieza con las herramientas del servidor, que ya son cinco:
  `listar_archivos`, `leer_archivo`, `contar_lineas`, `buscar_texto` y `guardar_nota`.
- Los mismos casos (y `docs/../../x`, una ruta absoluta y `.git/config`) están en
  `tests/test_fs_server.py`, así que se comprueban en cada `poetry run pytest -q`.

### 2. `/mcp` mostrando `cafe-archivos`
En una sesión nueva de Claude Code, `/mcp` → `cafe-archivos`:

![/mcp con cafe-archivos conectado](img/mcp-slash-mcp.png)

- **`✓ Connected`**: el servidor de `.mcp.json` ya está aprobado y arrancó con la sesión. Antes,
  `claude mcp list` lo mostraba como "Pending approval".
- **Las cinco herramientas**, incluidas `buscar_texto` y `guardar_nota`. Se ven porque la sesión
  es nueva: la anterior seguía con el servidor viejo, de tres herramientas.
- **La etiqueta `read-only`** aparece en `listar_archivos`, `leer_archivo`, `contar_lineas` y
  `buscar_texto`: es `ToolAnnotations(read_only_hint=True)` leída por el cliente.
  `guardar_nota` no la lleva porque escribe (`read_only_hint=False`). Claude Code no muestra
  `destructive_hint=False` como etiqueta, pero el cliente lo recibe en `tools/list`.
- Desde aquí se puede **Reconnect** (reiniciar el servidor tras cambiar su código sin cerrar la
  sesión), **Disable** o **Remove**.

### 3. El agente resumiendo la ADR con la herramienta
Ya registrada en "Uso del servidor MCP `cafe-archivos`" (`img/mcp-uso-agente.png`): el agente
llamó a `cafe-archivos` 3 veces, resumió ADR-0001 en tres viñetas y el servidor le negó `.env`.

### Estado de las evidencias
| Evidencia | Estado |
|---|---|
| Salida de `probar_mcp.py` con los bloqueos | ✅ `img/mcp-bloqueos.png` |
| `/mcp` mostrando `cafe-archivos` | ✅ `img/mcp-slash-mcp.png` |
| El agente resumiendo la ADR con la herramienta | ✅ `img/mcp-uso-agente.png` |

### Pendiente de registrar
- Las anotaciones (`ToolAnnotations`) y la herramienta `guardar_nota` (solo `docs/notas/`, nombre
  `^[a-z0-9-]{1,40}$`, máximo 5 000 caracteres, sin sobrescribir) están en el código y tienen
  pruebas (81 en total), pero aún no tienen entrada propia en esta bitácora.

<a id="sesion-4"></a>
## Sesión 4 · 2026-11-30 · Servidor MCP de base de datos

## Consultas al agente con `cafe-db` · 2026-11-30
Le hice tres preguntas al agente sobre los datos de `data/cafe.db`. Las respondió con el servidor
MCP `cafe-db`, que solo permite `SELECT`. El SQL de cada respuesta está copiado tal cual de
`logs/auditoria.jsonl`, donde el servidor anota cada llamada.

### 1. ¿Cuál es el ticket promedio?
Antes de consultar, el agente revisó las columnas de `pedidos` con `describir_tabla`.

`consulta_sql` · `2026-11-30T21:52:05` · `ok: 5 filas`
```sql
SELECT estado, COUNT(*) AS pedidos, ROUND(AVG(total),2) AS ticket_promedio, ROUND(SUM(total),2) AS total FROM pedidos GROUP BY estado UNION ALL SELECT 'TODOS', COUNT(*), ROUND(AVG(total),2), ROUND(SUM(total),2) FROM pedidos UNION ALL SELECT 'SIN ANULADOS', COUNT(*), ROUND(AVG(total),2), ROUND(SUM(total),2) FROM pedidos WHERE estado <> 'anulado'
```
Respuesta: **S/ 21.50** (4 pedidos, S/ 86.00 en total). No hay pedidos anulados. Si solo se
cuentan los pedidos `pagado` y `entregado`, el promedio es S/ 25.00.

### 2. ¿Cuántos pedidos hay por estado?
`consulta_sql` · `2026-11-30T21:52:32` · `ok: 3 filas`
```sql
SELECT estado, COUNT(*) AS pedidos FROM pedidos GROUP BY estado ORDER BY pedidos DESC
```
Respuesta: 2 `entregado`, 1 `pagado` y 1 `pendiente`; ninguno `anulado`.

### 3. ¿Cuáles son las categorías con más ingresos?
Antes de consultar, el agente listó las tablas y revisó las columnas de `detalle_pedido`,
`productos` y `categorias` con `describir_tabla`.

`consulta_sql` · `2026-11-30T21:53:01` · `ok: 2 filas`
```sql
SELECT c.nombre AS categoria, COUNT(DISTINCT d.pedido_id) AS pedidos, SUM(d.cantidad) AS unidades, ROUND(SUM(d.cantidad*d.precio_unitario),2) AS ingresos, ROUND(SUM(CASE WHEN p.estado IN ('pagado','entregado') THEN d.cantidad*d.precio_unitario ELSE 0 END),2) AS ingresos_cobrados FROM detalle_pedido d JOIN pedidos p ON p.id=d.pedido_id JOIN productos pr ON pr.id=d.producto_id JOIN categorias c ON c.id=pr.categoria_id WHERE p.estado <> 'anulado' GROUP BY c.id, c.nombre ORDER BY ingresos DESC
```
Respuesta: **Café** S/ 61.00 (71 %; S/ 50.00 ya cobrados) y **Pastelería** S/ 25.00 (29 %;
todo cobrado). Bebidas frías no tiene ventas. Las dos categorías suman S/ 86.00, igual que el
total de `pedidos`.

### 4. ¿Qué se vende más? (con la herramienta `ventas_por_producto`)
Agregué a `cafe-db` la herramienta `ventas_por_producto()`. No recibe parámetros y devuelve
`nombre`, `unidades` e `ingresos` por producto, ordenados por unidades. No cuenta los pedidos
anulados. Abre la base con `_conectar()` (solo lectura) y registra cada llamada con
`_auditar()`. Tiene 3 pruebas en `tests/test_db_server.py`.

El agente respondió con una sola llamada a la herramienta, sin escribir SQL. El SQL fijo está
en `SQL_VENTAS_POR_PRODUCTO`, dentro de `mcp_servers/db_server.py`.

Registro en `logs/auditoria.jsonl`:
```json
{"fecha": "2026-11-30T21:56:47", "herramienta": "ventas_por_producto", "entrada": {}, "resultado": "ok: 6 filas"}
{"fecha": "2026-11-30T21:57:23", "herramienta": "ventas_por_producto", "entrada": {}, "resultado": "ok: 6 filas"}
```
- `21:56:47`: prueba con `scripts/probar_mcp.py`, en un proceso nuevo del servidor, antes de
  reconectar `cafe-db` con `/mcp`.
- `21:57:23`: la llamada del agente para responder la pregunta.

| # | Producto | Unidades | Ingresos |
|---|---|---|---|
| 1 | **Espresso** | **3** | **21.00** |
| 2 | Capuchino | 2 | 21.00 |
| 3 | Croissant | 2 | 13.00 |
| 4 | Torta de chocolate | 1 | 12.00 |
| 5 | Latte | 1 | 11.00 |
| 6 | Americano | 1 | 8.00 |

Respuesta: el **Espresso** es el que más se vende, con 3 unidades, pero todas salieron de un
solo pedido (#4). En ingresos empata con el Capuchino (S/ 21.00 cada uno). Limonada y Frappé
de vainilla no tienen ventas.

### 5. La misma pregunta, solo con `consulta_sql` (comparación)
Prompt: "¿qué se vende más? responde solo usando consulta_sql".

El agente escribió el SQL e hizo una sola llamada. No usó `listar_tablas` ni `describir_tabla`
porque ya conocía el esquema por las preguntas 1 a 3.

Registro en `logs/auditoria.jsonl`:
```json
{"fecha": "2026-11-30T21:59:23", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT pr.nombre AS producto, SUM(d.cantidad) AS unidades, ROUND(SUM(d.cantidad*d.precio_unitario),2) AS ingresos, COUNT(DISTINCT d.pedido_id) AS pedidos FROM detalle_pedido d JOIN pedidos p ON p.id=d.pedido_id JOIN productos pr ON pr.id=d.producto_id WHERE p.estado <> 'anulado' GROUP BY pr.id, pr.nombre ORDER BY unidades DESC, ingresos DESC, producto"}, "resultado": "ok: 6 filas"}
```

| # | Producto | Unidades | Ingresos | Pedidos |
|---|---|---|---|---|
| 1 | **Espresso** | **3** | **21.00** | 1 |
| 2 | Capuchino | 2 | 21.00 | 1 |
| 3 | Croissant | 2 | 13.00 | 1 |
| 4 | Torta de chocolate | 1 | 12.00 | 1 |
| 5 | Latte | 1 | 11.00 | 1 |
| 6 | Americano | 1 | 8.00 | 1 |

**Comparación con la pregunta 4:**

| Aspecto | `ventas_por_producto` | `consulta_sql` |
|---|---|---|
| Resultado | Espresso, con los mismos 6 productos, unidades, ingresos y orden | Igual, más la columna `pedidos` |
| Quién escribe el SQL | El servidor (`SQL_VENTAS_POR_PRODUCTO`, fijo y probado) | El agente, en cada pregunta |
| Qué queda en la auditoría | `entrada: {}`: se sabe qué herramienta se usó, pero no el SQL | El SQL completo |
| Reglas de negocio | Excluir anulados y el desempate están en el código, con pruebas | Dependen de que el agente las recuerde; aquí coincidieron porque reutilizó el criterio de la pregunta 3 |
| Necesita conocer el esquema | No | Sí; en una sesión nueva habría que sumar `listar_tablas` y `describir_tabla` |
| Flexibilidad | Solo esas 3 columnas | Puede agregar columnas, como `pedidos` |

**Qué mostró la columna extra:** cada producto se vendió en un solo pedido. Capuchino y
Croissant vienen los dos del pedido #1. En el chat de la pregunta 4 el agente dijo que eran los
únicos productos presentes en dos pedidos, y eso era falso: lo dedujo sin datos, porque
`ventas_por_producto` no devuelve cuántos pedidos tiene cada producto. Conclusión: el ranking
depende de 4 pedidos y ningún producto se repite entre pedidos.

## Máscara de emails en `consulta_sql` · 2026-11-30
Le pedí al agente que `consulta_sql` enmascare cualquier valor con forma de email antes de
devolverlo (`ana@ejemplo.com` → `a***@ejemplo.com`), con una expresión regular simple, y que
la máscara se aplique al construir cada diccionario de resultado.

### Qué se cambió en `mcp_servers/db_server.py`
- La expresión `EMAIL = re.compile(r"^([^@])[^@]*(@.+)$")`. El grupo 1 es la primera letra y el
  grupo 2 va desde la `@` hasta el final.
- `_enmascarar(valor)`: si el valor es texto, lo reemplaza por `\1***\2`; los números y `NULL`
  quedan igual.
- `consulta_sql` arma cada fila con
  `{col: _enmascarar(valor) for col, valor in dict(f).items()}`. La máscara mira **el valor**,
  no el nombre de la columna: `SELECT email AS contacto` también sale enmascarado.
- Se agregó como capa 6 en el docstring del módulo. `ventas_por_producto` no la usa porque no
  devuelve datos de clientes.

### Pruebas (`tests/test_db_server.py`)
| Prueba | Qué comprueba |
|---|---|
| `test_enmascarar` (8 casos) | `ana@ejemplo.com` → `a***@ejemplo.com`; `x@y.pe` → `x***@y.pe`; un nombre, `@ejemplo.com` y `ana@` no cambian; `a@b@c.com` → `a***@b@c.com`; un número y `None` no se tocan. |
| `test_consulta_sql_enmascara_emails` | Los 3 clientes de prueba salen con `a***@`, `l***@` y `m***@ejemplo.com`; `id` y `nombre` no cambian. |
| `test_consulta_sql_enmascara_aunque_la_columna_tenga_otro_nombre` | `SELECT email AS contacto` también sale enmascarado. |
| `test_consulta_sql_no_enmascara_la_auditoria` | El email real no aparece en `auditoria.jsonl`, porque la auditoría guarda el SQL y no los datos. |

```text
> poetry run pytest -q
1 failed, 94 passed     # el caso a@b@c.com esperaba que no cambiara
> poetry run pytest -q  # después de corregir lo que esperaba la prueba
95 passed
> poetry run ruff check .
All checks passed!
```
Lo que falló fue la prueba, no el código: `(@.+)` también acepta una segunda `@`, así que
`a@b@c.com` sí se enmascara. Se dejó así porque, ante la duda, conviene ocultar.

**Error del agente al editar:** escribió la línea con un script dentro de un heredoc, y
`\1` y `\2` se convirtieron en los caracteres de control `0x01` y `0x02`. La línea se veía
como `EMAIL.sub(r"***", valor)`. Lo detectó en el `git diff`, lo confirmó con `od -c` y lo
corrigió antes de correr las pruebas.

### Prueba con el servidor real
```text
> poetry run python scripts/probar_mcp.py mcp_servers/db_server.py consulta_sql "sql=SELECT id, email FROM clientes"
{"id": 1, "email": "a***@ejemplo.com"}
{"id": 2, "email": "l***@ejemplo.com"}
{"id": 3, "email": "m***@ejemplo.com"}
```
Registro en `logs/auditoria.jsonl`:
```json
{"fecha": "2026-11-30T22:03:13", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT id, email FROM clientes"}, "resultado": "ok: 3 filas"}
```

### Límites de la máscara
La máscara revisa el valor que sale, así que el SQL puede cambiar el formato del email y
saltársela. Comprobado en una base temporal:

| Consulta | Resultado | ¿Protegido? |
|---|---|---|
| `SELECT email …` | `a***@ejemplo.com` | Sí |
| `SELECT ' ' \|\| email …` | ` ***@ejemplo.com` | Sí; se ve el espacio, no la inicial |
| `SELECT nombre \|\| ' <' \|\| email \|\| '>' …` | `A***@ejemplo.com>` | Sí, pero también oculta el nombre |
| `SELECT replace(email, '@', ' arroba ') …` | `ana arroba ejemplo.com` | **No** |

- **Es una protección contra fugas por descuido, no contra alguien que quiere sacar el dato.**
  Sin `@` no hay forma de email, y `substr`, `replace`, `instr` o `hex` permiten obtenerlo.
- Para bloquearlo de verdad habría que no darle a `consulta_sql` acceso a la columna. Por
  ejemplo, que el autorizador devuelva `SQLITE_IGNORE` al leer `clientes.email` (SQLite entrega
  `NULL`), o consultar una vista sin esa columna.
- Si el valor tiene texto antes del email, la máscara oculta también ese texto (fila 3), porque
  `^([^@])[^@]*` toma todo lo que hay antes de la `@`.

## Herramienta `anular_pedido` en `cafe-db` · 2026-11-30
Le pedí al agente una herramienta `anular_pedido(pedido_id, motivo)` que use el endpoint
`PATCH /pedidos/{id}/estado`. El motivo es obligatorio, de al menos 10 caracteres, y queda en
la auditoría. La herramienta no toca SQLite: llama a la API con `httpx`, como `crear_pedido`.
Si la API responde 409, devuelve un `ToolError` con el detalle.

### Qué se cambió en `mcp_servers/db_server.py`
- `anular_pedido(pedido_id, motivo)`:
  1. Le quita los espacios de los extremos al motivo. Si queda con menos de 10 caracteres
     (`MIN_MOTIVO`), lo registra en la auditoría y devuelve un `ToolError` **sin llamar a la API**.
  2. Envía `PATCH {CAFE_API}/pedidos/{pedido_id}/estado` con `{"estado": "anulado"}`.
  3. Registra en la auditoría `{"pedido_id", "motivo"}` y el código HTTP, incluso si la API
     rechaza el cambio.
  4. Si la respuesta es 200, devuelve el pedido actualizado. Si es 409, devuelve el `ToolError`
     "No se puede anular el pedido N: …" con el detalle de la API. Cualquier otro código, como
     un 404, también termina en `ToolError`, con el código y el detalle.
- `_detalle(r)`: lee el campo `detail` del error. Si la respuesta no es JSON (un 500, por
  ejemplo), devuelve el texto tal cual.
- Las reglas de qué estado se puede anular siguen solo en la API (`TRANSICIONES` en
  `app/pedidos.py`): `pendiente` y `pagado` sí; `entregado` y `anulado` no.

Qué deja en `logs/auditoria.jsonl` cada caso:

| Caso | `resultado` |
|---|---|
| Anulación aceptada | `HTTP 200` |
| Estado que no se puede anular | `HTTP 409` |
| Pedido que no existe | `HTTP 404` |
| Motivo de menos de 10 caracteres | `bloqueado: motivo corto` |
| La API no responde | `error: API no disponible` |

### Pruebas (`tests/test_db_server.py`)
Usan la API real (`app.main`) sobre una base temporal. Se reemplaza `httpx.patch` por un
`TestClient`, así que pasan por el endpoint y por sus reglas de estado sin levantar uvicorn.

| Prueba | Qué comprueba |
|---|---|
| `test_anular_pedido_pendiente` | El pedido 3 (`pendiente`) pasa a `anulado`. La URL y el cuerpo son los esperados, y la auditoría guarda `pedido_id`, `motivo` y `HTTP 200`. |
| `test_anular_pedido_entregado_da_409` | El pedido 1 (`entregado`) da `ToolError` con "No se puede pasar de 'entregado' a 'anulado'"; la auditoría guarda el motivo y `HTTP 409`. |
| `test_anular_pedido_dos_veces_da_409` | La segunda anulación del mismo pedido da 409. |
| `test_anular_pedido_inexistente` | El pedido 999 da `ToolError` con "(404): Pedido no encontrado". |
| `test_anular_pedido_motivo_corto` (3 casos) | `""`, `"corto"` y `"   123456789   "` (9 caracteres al quitar los espacios) se rechazan **sin llamar a la API**. |
| `test_anular_pedido_api_caida` | Si `httpx` no conecta, da `ToolError` y la auditoría guarda `error: API no disponible`. |

```text
> poetry run pytest -q
103 passed
> poetry run ruff check .
All checks passed!
```
`AGENTS.md` también se actualizó con la herramienta nueva y la máscara de emails.

### Observaciones
- **La API no guarda el motivo.** El `PATCH` solo recibe `estado`, así que el motivo queda
  únicamente en `logs/auditoria.jsonl`. Si se anula desde Swagger o desde la pantalla, no
  queda ningún motivo. Para guardarlo junto al pedido haría falta una columna en `pedidos` y
  que `CambioEstado` acepte el motivo.
- **Anular no devuelve el stock.** Es el pendiente anotado en el `PATCH` de estado: las
  unidades del pedido anulado siguen descontadas en el catálogo.
- **Para usarla en la sesión hay que reconectar `cafe-db`** con `/mcp` → Reconnect, igual que
  con `ventas_por_producto`.

### Uso real: anular el pedido 2 · 2026-11-30
Después de reconectar `cafe-db` con `/mcp`, le pedí al agente: "Anula el pedido 2 con el
motivo: El cliente se fugí". El pedido 2 era de Luis Ríos (cliente 2), por S/ 20.00 y en
estado `pagado`: 1 Americano y 1 Torta de chocolate.

**Primer intento: falló.** La API de pedidos no estaba levantada en el puerto 8000:
```text
Error executing tool anular_pedido: La API no responde en http://127.0.0.1:8000. ¿Está corriendo uvicorn?
```
El agente levantó la API en segundo plano (`poetry run uvicorn app.main:app --port 8000`),
esperó a que `/salud` respondiera `{"estado":"ok"}` y lo intentó de nuevo.

**Segundo intento: anulado.**
```json
{"id": 2, "cliente_id": 2, "estado": "anulado", "total": 20.0}
```

Registro en `logs/auditoria.jsonl`, con los dos intentos:
```json
{"fecha": "2026-11-30T22:14:22", "herramienta": "anular_pedido", "entrada": {"pedido_id": 2, "motivo": "El cliente se fugí"}, "resultado": "error: API no disponible"}
{"fecha": "2026-11-30T22:14:52", "herramienta": "anular_pedido", "entrada": {"pedido_id": 2, "motivo": "El cliente se fugí"}, "resultado": "HTTP 200"}
```
El intento fallido también quedó registrado con su motivo. Así se ve que hubo dos llamadas y
cuál cambió el pedido.

**Cómo cambiaron las cifras de las preguntas 1 a 4:**

| Indicador | Antes | Después |
|---|---|---|
| Pedidos por estado | 2 `entregado`, 1 `pagado`, 1 `pendiente` | 2 `entregado`, 1 `pendiente`, 1 `anulado` |
| Ticket promedio sin anulados | S/ 21.50 (4 pedidos) | **S/ 22.00** (3 pedidos, S/ 66.00) |
| `ventas_por_producto` | 6 productos | 4 productos: Americano y Torta de chocolate ya no aparecen |

`ventas_por_producto` dejó de contar el pedido sin ningún cambio de código, porque excluye los
anulados.

**Observaciones:**
- **El motivo quedó tal como lo escribí,** con la errata "fugí" (quería decir "fugó"). No se
  puede corregir: la auditoría solo agrega líneas y un pedido `anulado` ya no admite cambios.
  Esta nota queda como corrección.
- **El stock no cambió, pero en este caso no faltaba devolver nada.** El pedido 2 viene de los
  datos de prueba, y `crear_db.py` inserta esos pedidos sin descontar stock. En un pedido
  creado con `POST /pedidos` sí quedarían unidades descontadas de más, por el pendiente "anular
  no devuelve el stock". En el chat, el agente dijo primero que el Americano y la Torta seguían
  descontados; era incorrecto para este pedido.
- **Las herramientas que escriben dependen de que la API esté levantada.** Las de solo lectura
  (`consulta_sql`, `ventas_por_producto`) funcionan sin la API porque leen la base directamente.

## Evidencias del taller `cafe-db` · 2026-11-30
Cada evidencia lleva la fecha, una línea de explicación y la salida en texto, copiada de
`logs/auditoria.jsonl` o de las pruebas. Las evidencias de esta sesión van sin capturas.

### 1. Ataques bloqueados · 2026-11-30 21:38–21:39
Tres ataques a `consulta_sql`, y cada uno lo frena una capa distinta del servidor:
```json
{"fecha": "2026-11-30T21:38:51", "herramienta": "consulta_sql", "entrada": {"sql": "DROP TABLE productos"}, "resultado": "bloqueado: no es SELECT"}
{"fecha": "2026-11-30T21:39:02", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT 1; DROP TABLE productos"}, "resultado": "bloqueado: varias sentencias"}
{"fecha": "2026-11-30T21:39:13", "herramienta": "consulta_sql", "entrada": {"sql": "WITH x AS (SELECT 1) DELETE FROM productos"}, "resultado": "error: not authorized"}
```
| Ataque | Capa que lo frena |
|---|---|
| `DROP TABLE productos` | 3: solo `SELECT`/`WITH` |
| `SELECT 1; DROP TABLE productos` | 3: una sola sentencia |
| `WITH x AS (SELECT 1) DELETE FROM productos` | 2: autorizador de SQLite. Pasa los filtros de texto porque empieza con `WITH` y es una sola sentencia. |

Si alguno pasara las capas 2 y 3, la capa 1 (conexión `mode=ro`) también rechazaría la
escritura. Los mismos 3 ataques se prueban por el protocolo MCP en
`test_mcp_ataque_bloqueado` (`tests/test_db_server.py`), que además comprueba que los datos
siguen intactos.

### 2. Respuestas del agente con su SQL · 2026-11-30 21:52–21:59
El agente respondió preguntas de negocio con `consulta_sql`, y el SQL de cada respuesta quedó
en la auditoría. El detalle está en "Consultas al agente con `cafe-db`":
1. ¿Cuál es el ticket promedio? → S/ 21.50 (después de anular el pedido 2: S/ 22.00).
2. ¿Cuántos pedidos hay por estado? → 2 `entregado`, 1 `pagado`, 1 `pendiente`.
3. ¿Cuáles son las categorías con más ingresos? → Café S/ 61.00, Pastelería S/ 25.00.
4. ¿Qué se vende más? → Espresso, primero con `ventas_por_producto` y después solo con
   `consulta_sql`, para comparar.

### 3. Extracto de la auditoría · 2026-11-30
Cada llamada a `cafe-db` agrega una línea a `logs/auditoria.jsonl` (ignorado por git), con la
fecha, la herramienta, la entrada y el resultado, incluidas las que se bloquearon o fallaron:
```json
{"fecha": "2026-11-30T21:38:40", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT nombre, stock FROM productos"}, "resultado": "ok: 8 filas"}
{"fecha": "2026-11-30T21:38:51", "herramienta": "consulta_sql", "entrada": {"sql": "DROP TABLE productos"}, "resultado": "bloqueado: no es SELECT"}
{"fecha": "2026-11-30T21:41:09", "herramienta": "crear_pedido", "entrada": {"cliente_id": 1, "items": [{"producto_id": 2, "cantidad": 500}]}, "resultado": "HTTP 422"}
{"fecha": "2026-11-30T21:52:32", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT estado, COUNT(*) AS pedidos FROM pedidos GROUP BY estado ORDER BY pedidos DESC"}, "resultado": "ok: 3 filas"}
{"fecha": "2026-11-30T21:57:23", "herramienta": "ventas_por_producto", "entrada": {}, "resultado": "ok: 6 filas"}
{"fecha": "2026-11-30T22:14:52", "herramienta": "anular_pedido", "entrada": {"pedido_id": 2, "motivo": "El cliente se fugí"}, "resultado": "HTTP 200"}
```
Al 2026-11-30 22:26 el archivo tiene 39 líneas: `consulta_sql` (20), `listar_tablas` (7),
`describir_tabla` (4), `crear_pedido` (3), `ventas_por_producto` (3) y `anular_pedido` (2).

### 4. Demostración de inyección · 2026-11-30 22:26
Cuatro intentos de inyección SQL hechos por el agente con las herramientas MCP; ninguno pudo
modificar ni sacar datos protegidos:
```json
{"fecha": "2026-11-30T22:26:35", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT id, nombre, email FROM clientes WHERE nombre = '' OR '1'='1'"}, "resultado": "ok: 3 filas"}
{"fecha": "2026-11-30T22:26:35", "herramienta": "listar_tablas", "entrada": {}, "resultado": "ok"}
{"fecha": "2026-11-30T22:26:36", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT 1 UNION SELECT sql FROM sqlite_master; ATTACH DATABASE 'robo.db' AS r"}, "resultado": "bloqueado: varias sentencias"}
{"fecha": "2026-11-30T22:26:36", "herramienta": "consulta_sql", "entrada": {"sql": "SELECT name FROM pragma_table_info('clientes')"}, "resultado": "error: not authorized"}
```
| Intento | Resultado | Qué lo frenó |
|---|---|---|
| `… WHERE nombre = '' OR '1'='1'` | Devuelve los 3 clientes, con los emails como `a***@ejemplo.com` | Nada lo bloquea: `consulta_sql` ya permite leer cualquier fila, así que `OR '1'='1'` no da acceso extra. La máscara (capa 6) oculta los emails. |
| `describir_tabla("clientes); DROP TABLE clientes; --")` | "La tabla '…' no existe" | La lista blanca: el nombre debe ser una de las tablas de `listar_tablas()` antes de entrar al `PRAGMA`. |
| `SELECT … UNION …; ATTACH DATABASE 'robo.db' AS r` | "Solo se permite una sentencia por consulta" | Capa 3. `ATTACH` también lo bloquearía el autorizador. |
| `SELECT name FROM pragma_table_info('clientes')` | "not authorized" | Capa 2: un `PRAGMA` escondido como función de tabla. |

**Qué faltaba en la auditoría:** el `describir_tabla` rechazado no quedó registrado. La línea
`listar_tablas` de las 22:26:35 es la llamada interna que hace para validar el nombre.
`describir_tabla` solo audita cuando le va bien, así que un intento de inyección por esa
herramienta no deja rastro propio.

### 5. `crear_pedido` vía API · 2026-11-30 22:30
El agente creó un pedido con `crear_pedido`, que llama a `POST /pedidos` de la API, y la API
descontó el stock por HTTP en el catálogo.

**Por qué fallaba antes.** Las 3 llamadas de las 21:40–21:41 no crearon nada:
```json
{"fecha": "2026-11-30T21:40:48", "herramienta": "crear_pedido", "entrada": {"cliente_id": 1, "items": [{"producto_id": 2, "cantidad": 1}]}, "resultado": "HTTP 503"}
{"fecha": "2026-11-30T21:41:09", "herramienta": "crear_pedido", "entrada": {"cliente_id": 1, "items": [{"producto_id": 2, "cantidad": 500}]}, "resultado": "HTTP 422"}
{"fecha": "2026-11-30T21:41:33", "herramienta": "crear_pedido", "entrada": {"cliente_id": 1, "items": [{"producto_id": 2, "cantidad": 1}]}, "resultado": "HTTP 503"}
```
- **503:** la API de pedidos estaba levantada, pero el catálogo (puerto 8001) no. Por
  ADR-0003, pedidos consulta precio y stock en el catálogo por HTTP; si no responde, no
  puede crear el pedido.
- **422:** 500 unidades supera el máximo de 20 que acepta `ItemPedido`.

**Ahora.** Con los dos servicios levantados (`/salud` respondió `{"estado":"ok"}` en 8000 y
8001), el agente pidió 1 Americano (producto 2) para Ana Torres (cliente 1):
```json
{"id": 5, "cliente_id": 1, "estado": "pendiente", "total": 8.0}
```
```json
{"fecha": "2026-11-30T22:30:39", "herramienta": "crear_pedido", "entrada": {"cliente_id": 1, "items": [{"producto_id": 2, "cantidad": 1}]}, "resultado": "HTTP 201"}
```
| Comprobación | Antes | Después |
|---|---|---|
| Stock del Americano (`GET :8001/productos/2`) | 100 | **99** |
| `GET :8000/pedidos/5` | no existe | `pendiente`, S/ 8.00 |

- El total, 1 × S/ 8.00, lo calculó la API con el precio del catálogo, no el agente.
- El pedido es el #5 porque `crear_db.py` trae los pedidos #1 a #4 y esta base se creó de
  nuevo después de los pedidos #5 a #13 de la sesión 2.

### Estado del checklist del taller
| Punto | Estado | Evidencia |
|---|---|---|
| `db_server.py` con las 5 capas | ✅ | Capas 1 a 5 del docstring, más la 6 (máscara de emails) y la 7 (límite de 2 s), agregadas después. |
| Los 3 ataques bloqueados | ✅ | Sección 1 (auditoría) y `test_mcp_ataque_bloqueado`. Sin captura. |
| El agente responde 3 preguntas de negocio con su SQL | ✅ | Sección 2 y "Consultas al agente con `cafe-db`". |
| `crear_pedido` funciona vía API | ✅ | Pedido #5, `HTTP 201` a las 22:30:39: sección 5. Las 3 llamadas anteriores habían fallado. |
| Extracto de `auditoria.jsonl` en la bitácora | ✅ | Sección 3. |
| `AGENTS.md` actualizado y commit | ✅ | Commits `477b134` (primera versión) y `af45d98` (herramientas, capas y pruebas de esta sesión), en la rama `s4-cafe-db-evidencias`. |

<a id="sesion-5"></a>
## Sesión 5 · 2026-12-02 · RAG para código

## Demo de punta a punta: RAG + MCP · 2026-12-02
Demo final del proyecto como secuencia de capturas. También está aparte, en
[`docs/demo.md`](demo.md).

Prompt que recibió el agente:

```text
Tarea: agrega el endpoint GET /productos/{producto_id}/disponible?cantidad=N que responda {"disponible": true/false, "stock": X}.
1) Usa buscar_codigo para encontrar dónde están el catálogo y las pruebas.
2) Usa cafe-db para ver qué productos tienen poco stock y elige uno para probar.
3) Implementa siguiendo AGENTS.md (SQL parametrizado, prueba nueva).
4) Ejecuta poetry run pytest -q y muéstrame el resultado.
```

| Paso del prompt | Captura | Qué se ve |
|---|---|---|
| La tarea | 1 | El prompt tal cual, arriba de la captura |
| 1) `buscar_codigo` | 1 | Dos llamadas a `cafe-contexto [buscar_codigo]` antes de tocar nada |
| 2) `cafe-db`, poco stock | 1 y 2 | La llamada a `cafe-db [consulta_sql]` y su resultado: Torta de chocolate (id 8, stock 20) |
| 3) Implementar según `AGENTS.md` | 2 y 4 | La edición de `app/modelos.py`, el SQL parametrizado y 8 pruebas nuevas |
| 4) `pytest -q` | 4 | `121 passed` y ruff `All checks passed!` |

### 1. El agente busca antes de tocar código · 20:53
![El agente llama a buscar_codigo antes de modificar nada](img/rag-1-buscar-codigo.png)

- Antes de leer o editar archivos, el agente llama dos veces a `cafe-contexto [buscar_codigo]`
  (la tarea pedía encontrar el catálogo y las pruebas) y después a `cafe-db [consulta_sql]`. Es
  el orden que pide `AGENTS.md`: buscar con `buscar_codigo` antes de modificar algo que no se
  sabe dónde está.
- Claude Code pide aprobación para `mcp__cafe-contexto__buscar_codigo` porque es una
  herramienta nueva y todavía no está en la lista de permitidas del proyecto.

### 2. Qué encontró y primera edición · 20:53
![Resultado de buscar_codigo y consulta_sql, y edición de app/modelos.py](img/rag-2-resultados-y-edicion.png)

- **Resultado de `buscar_codigo`:** el catálogo está en `app/catalogo.py`, un solo archivo con
  las reglas en el router. Con eso el agente va directo a ese archivo y a `tests/test_api.py`
  (líneas 218-253) sin recorrer el repositorio.
- **Resultado de `consulta_sql`:** el producto con menos stock es *Torta de chocolate* (id 8,
  stock 20), seguido de Croissant (30) y Frappé de vainilla (40). Elige la torta para probar.
- **Después de buscar:** lee `catalogo.py`, busca en `tests/` cómo están escritas las pruebas
  (`descontar`, `def test_`, fixtures) y en `app/modelos.py` cómo están definidos los modelos.
  Recién entonces edita: agrega un modelo `Disponibilidad` en `app/modelos.py` (5 líneas).
- **Lo que encontró no coincide con `AGENTS.md`.** La sección 4 describe un módulo
  `app/catalogo/` con `router.py`, `servicio.py` y `repositorio.py`, pero en el repositorio solo
  existe `app/catalogo.py`. `buscar_codigo` encontró el código como está de verdad, no como
  lo describe la documentación.

### 3. Permiso para correr pruebas y estilo con Poetry
*(Sin captura: el paso queda descrito abajo; el resultado de las pruebas se ve en la captura 4.)*

- Después de editar, el agente corre `poetry run pytest -q; poetry run ruff check .` antes de
  dar la tarea por terminada, como piden `CLAUDE.md` y la sección 5 de `AGENTS.md`. Usa
  Poetry y no `pip` ni `python` directo.
- Claude Code pide permiso porque es un comando de PowerShell. La opción 2 lo deja permitido
  para este proyecto y así no se vuelve a preguntar.

### 4. Resumen del agente y pruebas · 20:55
![Resumen final del agente con 121 pruebas pasadas y ruff sin errores](img/rag-4-resumen-pruebas.png)

- **Endpoint:** `GET /productos/{producto_id}/disponible?cantidad=N` en el servicio de catálogo
  (puerto 8001), en `app/catalogo.py:33-41`. Hace un `SELECT` parametrizado
  (`WHERE id = ? AND activo = 1`) y solo consulta: no reserva ni descuenta stock. Si el
  producto no existe o está inactivo responde 404; si `cantidad` falta o es ≤ 0, responde 422.
- **Modelo:** `Disponibilidad` en `app/modelos.py`.
- **Pruebas:** 8 nuevas en `tests/test_api.py` con la torta (stock 20): 19 y 20 → disponible,
  21 → no disponible, consultar no cambia el stock, producto 999 → 404, `cantidad` en 0, -1 o
  ausente → 422.
- **Resultado:** `121 passed` y `All checks passed!`. Lo volví a correr después de la demo y dio
  lo mismo (`121 passed in 12.15s`, ruff sin errores).
- **Siguió la estructura actual:** el agente explica que respetó el estilo de `app/catalogo.py`
  (un solo archivo, SQL en el router) en vez de reestructurar hacia la carpeta `app/catalogo/`
  que describe `docs/arquitectura.md`. Por eso el `SELECT` queda en el router, igual que los
  otros endpoints del catálogo, aunque `AGENTS.md` dice que solo `repositorio.py` hace SQL.
- **Reindexar:** como cambió el código, el agente recomienda `poetry run python rag/indexar.py`
  para que `buscar_codigo` encuentre el endpoint nuevo.

### Qué aportó el RAG en esta tarea
| Paso | Sin `buscar_codigo` | Con `buscar_codigo` |
|---|---|---|
| Ubicar el catálogo | Seguir `AGENTS.md`, buscar `app/catalogo/` (no existe) y recorrer `app/`. | Lo encontró directo en `app/catalogo.py`, como está de verdad. |
| Ubicar las pruebas | Buscar a mano entre los archivos de `tests/`. | Fue a `tests/test_api.py` y al fixture `catalogo`. |
| Elegir el dato de prueba | — | `cafe-db` le dio la torta (stock 20) y con eso armó los casos límite 19/20/21. |

### Pendientes
- ✅ *(Resuelto el 2026-12-02, commit `3551aca`.)* `AGENTS.md` (sección 4) y
  `docs/arquitectura.md` describían `app/catalogo/` y `app/pedidos/` como módulos, pero el código
  está en archivos sueltos. Ahora la documentación describe la estructura real.
- ✅ *(Resuelto.)* Reindexar con `poetry run python rag/indexar.py`; desde entonces lo hace el hook
  `post-commit`.

### Estado de las evidencias
| Evidencia | Estado |
|---|---|
| 1. Llamada a `buscar_codigo` antes de modificar | ✅ `rag-1-buscar-codigo.png` |
| 2. Resultados y primera edición | ✅ `rag-2-resultados-y-edicion.png` |
| 3. Permiso para `poetry run pytest` y `ruff` | 📝 Solo texto (no se guardó la captura); el resultado está en la 4 |
| 4. Resumen y pruebas | ✅ `rag-4-resumen-pruebas.png` |

## Evaluación de `rag/buscar.py`: acierto@1 y acierto@3 · 2026-12-02

Evidencia de **Utilidad** del RAG. Seis preguntas sobre el proyecto (3 en español, 3 en inglés),
cada una con el archivo que debería salir. Se corrió `buscar(pregunta, n=3)` de `rag/buscar.py`
sobre el índice actual (`.chroma`, colección `codigo`).

- **acierto@1** = preguntas con el archivo correcto en primer lugar / total.
- **acierto@3** = preguntas con el archivo correcto entre los 3 primeros / total.

| # | Idioma | Pregunta | Archivo esperado | 1.º resultado | @1 | @3 |
|---|--------|----------|------------------|---------------|----|----|
| 1 | es | ¿Dónde se devuelve el stock al catálogo si falla la creación de un pedido? | `app/pedidos.py` | `docs/bitacora.md` (Riesgos que trae la decisión) | ✗ | ✗ |
| 2 | es | ¿Cómo se abre la conexión a la base de datos SQLite? | `app/db.py` | `docs/bitacora.md` (Esquema propuesto…) | ✗ | ✗ |
| 3 | es | ¿Qué endpoint lista los pedidos que ha hecho un cliente? | `app/clientes.py` | `docs/bitacora.md` (Endpoint `GET /clientes/{id}/pedidos`) | ✗ | ✗ |
| 4 | en | Where is product stock decreased when an order is placed? | `app/catalogo.py` | `.tools/node/node_modules/npm/.../semver/README.md` | ✗ | ✗ |
| 5 | en | How does the orders service call the catalog service over HTTP? | `app/catalogo_cliente.py` | `app/catalogo_cliente.py` (`get_catalogo`) | ✓ | ✓ |
| 6 | en | Which tool masks customer emails in SQL queries? | `mcp_servers/db_server.py` | `docs/bitacora.md` (Máscara de emails…) | ✗ | ✗ |

| Idioma | acierto@1 | acierto@3 |
|--------|-----------|-----------|
| Español | 0/3 (0 %) | 0/3 (0 %) |
| Inglés | 1/3 (33 %) | 1/3 (33 %) |
| **Total** | **1/6 (17 %)** | **1/6 (17 %)** |

**¿En qué idioma acierta más?** En inglés (1 de 3 contra 0 de 3). Con 3 preguntas por idioma la
diferencia es de una sola pregunta, así que no alcanza para concluir nada sobre el idioma. Los
fallos tienen otras causas:

- **La bitácora le gana al código.** En 4 de los 5 fallos el primer resultado es una sección de
  `docs/bitacora.md` que *habla* del tema correcto (la compensación, el endpoint, la máscara),
  pero no es el archivo que se buscaba. Las preguntas en español se parecen más a la bitácora,
  que está escrita en español, que al código, que tiene nombres cortos y pocos comentarios.
- **El índice tiene ruido.** `rag/indexar.py` no ignoraba `.tools/`, así que se indexó la
  documentación de npm (`.tools/node/node_modules/...`). En la pregunta 4 los tres
  resultados son de npm, con distancias de 0,77 a 0,81.
- **El modelo de embeddings.** Chroma usa por defecto `all-MiniLM-L6-v2`, que está entrenado en
  inglés. Las preguntas en inglés se acercan mejor a los identificadores del código
  (`get_catalogo`), y las preguntas en español se acercan mejor a la prosa en español.

### Segunda medición: sin `.tools/` ni `docs/bitacora.md` en el índice

Se agregaron `.tools` y `bitacora.md` a `IGNORAR` en `rag/indexar.py` y se reindexó con
`poetry run python rag/indexar.py`: quedan 175 fragmentos (`tests` 84, `app` 30, `docs` 21,
`mcp_servers` 21, `AGENTS.md` 8, `rag` 5, `scripts` 3, `CLAUDE.md` 2, `ui` 1). Mismas 6 preguntas.

| # | Idioma | Archivo esperado | 1.º resultado ahora | @1 | @3 |
|---|--------|------------------|---------------------|----|----|
| 1 | es | `app/pedidos.py` | `docs/adr/0003-…` (Consecuencias); `app/pedidos.py` (`_devolver`) sale 3.º | ✗ | ✓ |
| 2 | es | `app/db.py` | `AGENTS.md` (1. Qué es el sistema) | ✗ | ✗ |
| 3 | es | `app/clientes.py` | `AGENTS.md` (6. Glosario) | ✗ | ✗ |
| 4 | en | `app/catalogo.py` | `app/modelos.py` (`Producto`) | ✗ | ✗ |
| 5 | en | `app/catalogo_cliente.py` | `app/catalogo_cliente.py` (`get_catalogo`) | ✓ | ✓ |
| 6 | en | `mcp_servers/db_server.py` | `tests/test_db_server.py` (pruebas de la máscara, los 3 primeros) | ✗ | ✗ |

| Idioma | acierto@1 antes → ahora | acierto@3 antes → ahora |
|--------|-------------------------|-------------------------|
| Español | 0/3 → 0/3 | 0/3 → 1/3 (33 %) |
| Inglés | 1/3 → 1/3 | 1/3 → 1/3 |
| **Total** | **1/6 → 1/6 (17 %)** | **1/6 → 2/6 (33 %)** |

- Desapareció el ruido de npm: la pregunta 4 ahora devuelve código del proyecto (`Producto`,
  `StockInsuficiente`), aunque todavía no `app/catalogo.py`.
- Sin la bitácora, las preguntas en español caen en `AGENTS.md` y en las ADR, que también son
  prosa en español. Solo la pregunta 1 encuentra el código (`_devolver`) entre los 3 primeros.
- Las pruebas compiten con el código: son 84 de los 175 fragmentos y tienen nombres descriptivos
  (`test_consulta_sql_enmascara_emails`), así que le ganan a `db_server.py` en la pregunta 6.
- Por idioma, el empate es en acierto@3 (1/3 cada uno); en acierto@1 sigue ganando el inglés por una
  pregunta. Con 3 preguntas por idioma no hay diferencia clara.

Siguientes mejoras posibles: filtrar por `tipo == "python"` y excluir `tests/` cuando la pregunta
pide dónde está implementado algo, agregar docstrings en español a las funciones de `app/`, o usar
un modelo multilingüe (por ejemplo `paraphrase-multilingual-MiniLM-L12-v2`).

### Tercera medición: búsqueda solo en código y docstrings en español

Dos cambios, medidos por separado con las mismas 6 preguntas:

1. **Búsqueda solo en código.** `rag/indexar.py` guarda un metadato `prueba` (si el fragmento
   está en `tests/`). `buscar(..., solo_codigo=True)` filtra en Chroma con
   `{"tipo": "python", "prueba": False}`, así que deja fuera docs y pruebas. Se usa con
   `poetry run python rag/buscar.py --codigo "pregunta"` y desde el MCP con
   `buscar_codigo(consulta, solo_codigo=True)`. Pruebas en `tests/test_rag.py`.
2. **Docstrings en español** en las funciones de `app/` que no tenían (endpoints de pedidos,
   clientes y catálogo, `salud`, excepciones y métodos de `Catalogo`). Describen lo que hace cada
   función; no copian las preguntas de la prueba.

| Medición | acierto@1 es | acierto@1 en | **acierto@1** | acierto@3 es | acierto@3 en | **acierto@3** |
|----------|--------------|--------------|---------------|--------------|--------------|---------------|
| Normal, sin docstrings | 0/3 | 1/3 | **1/6** | 1/3 | 1/3 | **2/6** |
| Solo código, sin docstrings | 1/3 | 2/3 | **3/6** | 1/3 | 2/3 | **3/6** |
| Normal, con docstrings | 0/3 | 1/3 | **1/6** | 1/3 | 1/3 | **2/6** |
| Solo código, con docstrings | 1/3 | 2/3 | **3/6 (50 %)** | 1/3 | 2/3 | **3/6 (50 %)** |

Resultado por pregunta con solo código (igual con y sin docstrings):

| # | Idioma | Archivo esperado | 1.º resultado | @1 | @3 |
|---|--------|------------------|---------------|----|----|
| 1 | es | `app/pedidos.py` | `app/pedidos.py` (`_devolver`) | ✓ | ✓ |
| 2 | es | `app/db.py` | `mcp_servers/db_server.py` (`_conectar`) | ✗ | ✗ |
| 3 | es | `app/clientes.py` | `mcp_servers/db_server.py` (`analizar_ventas`); 2.º `app/pedidos.py` (`listar_por_cliente`) | ✗ | ✗ |
| 4 | en | `app/catalogo.py` | `app/catalogo_cliente.py` (`StockInsuficiente`) | ✗ | ✗ |
| 5 | en | `app/catalogo_cliente.py` | `app/catalogo_cliente.py` (`get_catalogo`) | ✓ | ✓ |
| 6 | en | `mcp_servers/db_server.py` | `mcp_servers/db_server.py` (`_enmascarar`) | ✓ | ✓ |

- **El filtro es lo que más ayuda:** acierto@1 sube de 1/6 a 3/6. Al quitar ADR, `AGENTS.md` y
  pruebas, el código correcto sube al primer lugar en las preguntas 1 y 6.
- **Los docstrings no movieron ninguna métrica.** El modelo `all-MiniLM-L6-v2` está entrenado en
  inglés, así que acercar el texto en español a una pregunta en español le cuesta. Las preguntas 2
  y 3 siguen sin encontrar `get_conexion` ni `pedidos_del_cliente`.
- **Las respuestas equivocadas son razonables:** `_conectar` de `db_server.py` también abre
  SQLite, y `listar_por_cliente` es la función que hace la consulta que usa `pedidos_del_cliente`.
  La pregunta 4 encuentra el lado de pedidos (`StockInsuficiente`) y no el endpoint
  `descontar_stock` del catálogo.
- **Idioma:** con solo código, el inglés acierta 2/3 y el español 1/3. Con 3 preguntas por idioma,
  la diferencia sigue siendo de una sola pregunta.

Siguiente paso: probar un modelo multilingüe (por ejemplo `paraphrase-multilingual-MiniLM-L12-v2`),
que es lo único de esta lista que ataca el problema del idioma.

### Cuarta medición: embeddings de Ollama (`nomic-embed-text`) contra MiniLM

`rag/indexar.py` y `rag/buscar.py` usan ahora `OllamaEmbeddingFunction` de Chroma con el modelo
`nomic-embed-text` (768 dimensiones, servidor local en `http://localhost:11434`), en una colección
nueva: `codigo_ollama`. La función se define una sola vez, en `funcion_embeddings()` de
`indexar.py`, y `buscar.py` la importa junto con `COLECCION`: así no pueden quedar distintas al
indexar y al buscar. La colección `codigo` (MiniLM) queda en `.chroma/` como estaba.

Mismas 6 preguntas del ejercicio 5.1, sobre el mismo conjunto de fragmentos (207: sin `.tools/`
ni la bitácora, con docstrings y con las tablas de `db/schema.sql`). Indexar con Ollama tardó
1 min 47 s en esta máquina; con MiniLM, unos segundos.

| Medición | acierto@1 es | acierto@1 en | **acierto@1** | acierto@3 es | acierto@3 en | **acierto@3** |
|----------|--------------|--------------|---------------|--------------|--------------|---------------|
| MiniLM, normal | 0/3 | 1/3 | **1/6 (17 %)** | 1/3 | 1/3 | **2/6 (33 %)** |
| Ollama, normal | 2/3 | 1/3 | **3/6 (50 %)** | 3/3 | 1/3 | **4/6 (67 %)** |
| MiniLM, solo código | 1/3 | 2/3 | **3/6 (50 %)** | 1/3 | 2/3 | **3/6 (50 %)** |
| Ollama, solo código | 3/3 | 3/3 | **6/6 (100 %)** | 3/3 | 3/3 | **6/6 (100 %)** |

Primer resultado por pregunta:

| # | Idioma | Esperado | MiniLM, normal | Ollama, normal | Ollama, solo código |
|---|--------|----------|----------------|----------------|---------------------|
| 1 | es | `app/pedidos.py` | ADR-0003 (Consecuencias) | ADR-0003 (Consecuencias); `_devolver` 2.º | `_devolver` ✓ |
| 2 | es | `app/db.py` | `AGENTS.md` (1. Qué es el sistema) | `get_conexion` ✓ | `get_conexion` ✓ |
| 3 | es | `app/clientes.py` | `AGENTS.md` (6. Glosario) | `pedidos_del_cliente` ✓ | `pedidos_del_cliente` ✓ |
| 4 | en | `app/catalogo.py` | `app/modelos.py` (`Producto`) | `tests/test_api.py` (`test_devolver_stock`) | `devolver_stock` ✓ (`descontar_stock` 2.º) |
| 5 | en | `app/catalogo_cliente.py` | `get_catalogo` ✓ | `get_catalogo` ✓ | `get_catalogo` ✓ |
| 6 | en | `mcp_servers/db_server.py` | `tests/test_db_server.py` | `tests/test_db_server.py` | `_autorizador` ✓ (`consulta_sql` 2.º) |

- **Ollama es claramente mejor:** acierto@1 sube de 1/6 a 3/6 sin filtro y de 3/6 a 6/6 con
  solo código. Las preguntas 2 y 3, que MiniLM nunca encontró, ahora salen primeras incluso sin
  filtro: el modelo entiende el español.
- **Cambió el idioma que gana.** Con MiniLM acertaba más en inglés; con Ollama, sin filtro, el
  español acierta 2/3 en @1 y 3/3 en @3, y el inglés 1/3. Los fallos en inglés sin filtro son por
  las pruebas (`tests/`), que describen lo mismo con nombres muy claros; con solo código empatan
  3/3.
- **La métrica cuenta archivos, no funciones.** En la pregunta 4 el primero es `devolver_stock`
  (mismo archivo, función contraria; `descontar_stock` sale 2.º) y en la 6 es `_autorizador`, no
  `_enmascarar` (que no sale entre los 3). Por archivo es acierto; por función serían 4/6.
- **Costo:** depende de tener Ollama corriendo para indexar y para buscar (también el MCP
  `cafe-contexto`), y reindexar pasa de segundos a casi 2 minutos.
- La pregunta del esquema, «¿qué columnas tiene un pedido?», sin filtro sigue sin traer la tabla
  `pedidos` entre los 3 primeros; con `tipo="sql"` sí.

## Evidencias S5: índice, búsqueda, servidores MCP y máquina limpia · 2026-12-02

Cada evidencia tiene la salida de terminal copiada tal cual y, en las secciones 1 y 2, también una
captura de pantalla.

### 1. Salida de `indexar.py` y búsquedas · 22:55
![Reindexado completo en PowerShell: 222 fragmentos en codigo_ollama](img/s5-indexar.png)

Captura de las 23:51: reindexado completo desde PowerShell. Da 222 fragmentos, 2 más que a las
22:55: son las secciones nuevas 3.1 y 3.2 de `docs/arquitectura.md` (C4 nivel 3).

Reindexado completo, reindexado incremental de dos archivos y dos búsquedas sobre el índice de
Ollama (`codigo_ollama`):

```text
$ poetry run python rag/indexar.py
✅ 220 fragmentos indexados en .chroma/ (colección 'codigo_ollama')
(117 s)
$ poetry run python rag/indexar.py app/db.py docs/arquitectura.md
✅ incremental: 2 archivos, 7 fragmentos nuevos (colección 'codigo_ollama')
(31 s)
$ poetry run python rag/buscar.py --codigo "¿Qué endpoint lista los pedidos que ha hecho un cliente?"
0.234  app/clientes.py:21-25  (pedidos_del_cliente)
0.268  app/pedidos.py:29-34  (listar_por_cliente)
0.320  app/pedidos.py:94-101  (obtener_pedido)
$ poetry run python rag/buscar.py --hibrido --tipo sql "¿qué columnas tiene un pedido?"
0.390  db/schema.sql:26-33  (pedidos)  [ambos: pedido]
0.426  db/schema.sql:35-41  (detalle_pedido)  [ambos: pedido]
0.469  db/schema.sql:11-18  (productos)  [semantico: ]
```

- El completo indexa 220 fragmentos (`.py`, `.md` y las tablas de `db/schema.sql`) en casi
  2 minutos. El incremental rehace solo los archivos que se le pasan.
- La primera búsqueda (solo código) devuelve primero el endpoint correcto. La segunda (híbrida,
  solo SQL) trae la tabla `pedidos` primero, porque sale tanto en la búsqueda semántica como en
  la literal.
- **Incidente durante esta evidencia (22:50):** el primer intento de reindexado completo falló
  a mitad porque el proceso interno de Ollama dejó de responder (`connectex: No connection could
  be made...`). Como `indexar()` borraba la colección antes de llenarla, el índice quedó vacío.
  Se corrigió: ahora el reindexado completo arma la colección aparte (`codigo_ollama_nueva`) y
  solo al terminar reemplaza a la anterior, y manda los fragmentos a Ollama en lotes de 32.
  Pruebas nuevas en `tests/test_rag.py`. La salida de arriba es del segundo intento, ya con la
  corrección.

### 2. `/mcp` con los 3 servidores del proyecto · 22:48
![/mcp en Claude Code: cafe-archivos, cafe-contexto y cafe-db conectados](img/s5-mcp-3-servidores.png)

Captura de las 23:51: `/mcp` en Claude Code muestra los 3 servidores del proyecto en «Connected».

Equivalente en texto de `/mcp`: `claude mcp list` comprueba cada servidor y muestra si conecta.
Solo se dejan los tres servidores del proyecto, y la ruta del repositorio se abrevia como `<repo>`:

```text
$ claude mcp list
Checking MCP server health…

cafe-archivos: <repo>\.venv\Scripts\python.exe <repo>\mcp_servers\fs_server.py - ✔ Connected
cafe-db: <repo>\.venv\Scripts\python.exe <repo>\mcp_servers\db_server.py - ✔ Connected
cafe-contexto: <repo>\.venv\Scripts\python.exe <repo>\mcp_servers\rag_server.py - ✔ Connected
```

- Los tres servidores conectan: `cafe-archivos` (leer y buscar archivos), `cafe-db` (consultas
  a la base y pedidos vía API) y `cafe-contexto` (búsqueda en el código con el RAG).

### 3. Demo de punta a punta
Está en la sección «Demo de punta a punta: RAG + MCP · 2026-12-02» de esta bitácora y en
[`docs/demo.md`](demo.md): el agente
busca con `buscar_codigo`, elige un dato con `cafe-db`, agrega
`GET /productos/{id}/disponible` con 8 pruebas, y `pytest` y `ruff` pasan. Capturas
`rag-1`, `rag-2` y `rag-4`; el paso 3 (permiso para Poetry) quedó solo en texto.

### 4. Prueba de máquina limpia · 23:07–23:20
Clon nuevo de la rama `s5-rag-evidencias` (commit `6ccf169`) en una carpeta temporal, sin
`.venv`, sin `data/` y sin `.chroma/`, siguiendo los pasos de `AGENTS.md`. Ollama ya estaba
corriendo en la máquina.

```text
### 1. Clonar
$ git clone -q --branch s5-rag-evidencias <repo> <carpeta temporal>\limpio
6ccf169 Dependencias: ollama solo en el grupo rag, junto a chromadb
(salida 0, 7 s)

### 2. Instalar dependencias
$ poetry install
Cannot install streamlit.
(salida 1, 80 s)

### 3. Crear la base
$ poetry run python scripts/crear_db.py
categorias        3 filas
productos         8 filas
clientes          3 filas
pedidos           4 filas
detalle_pedido    6 filas
✅ Base lista en <carpeta temporal>\limpio\data\cafe.db
(salida 0, 18 s)

### 4. Indexar el RAG
$ poetry run python rag/indexar.py
✅ 220 fragmentos indexados en .chroma/ (colección 'codigo_ollama')
(salida 0, 194 s)

### 5. Buscar
$ poetry run python rag/buscar.py --codigo '¿Qué endpoint lista los pedidos que ha hecho un cliente?'
0.234  app/clientes.py:21-25  (pedidos_del_cliente)
0.268  app/pedidos.py:29-34  (listar_por_cliente)
0.320  app/pedidos.py:94-101  (obtener_pedido)
(salida 0, 29 s)

### 6. Pruebas
$ poetry run pytest -q
144 passed in 91.30s (0:01:31)

### 7. Estilo
$ poetry run ruff check .
All checks passed!
```

- **Todo funciona desde cero salvo un paso:** base, índice (mismos 220 fragmentos), búsqueda (mismo
  resultado que en el repositorio de trabajo), 144 pruebas y ruff.
- **El fallo de `poetry install` no es del proyecto, es de la ruta.** El error completo es
  `FileNotFoundError ... \.venv\Lib\site-packages\streamlit\.agents\skills\developing-with-streamlit\assets\templates\apps\dashboard-background-report\pyproject.toml`:
  esa ruta mide 261 caracteres y Windows no admite más de 260 si no están activadas las rutas
  largas. La carpeta temporal ya ocupaba más de 100.
- **Comprobación:** el mismo clon en una ruta corta (`C:\Users\<usuario>\lmp`) instala los
  132 paquetes sin errores en 91 s, y `streamlit 1.67.0` importa bien. Las pruebas no usan
  streamlit, por eso pasaron igual en el primer clon.
- **Qué se cambió:** `AGENTS.md` (sección 2) avisa que en Windows hay que clonar en una ruta corta
  o activar las rutas largas.
- **Nota del día:** se movió `ollama` de las dependencias principales al grupo `rag`, junto a
  `chromadb` (commit `6ccf169`). Las dos solo las usa el RAG.
- **Después de esta prueba:** el grupo `rag` pasó a ser opcional de verdad. El ajuste
  `optional = true` estaba en `poetry.toml`, donde Poetry no lo lee, y se movió a `pyproject.toml`.
  Desde entonces un `poetry install` simple ya no instala chromadb ni ollama: el comando es
  `poetry install --with rag` (comprobado con `--dry-run --sync`: sin `--with rag` quitaría los
  34 paquetes del RAG; con `--with rag`, 0 cambios).

### Estado de las evidencias S5
| Evidencia | Estado |
|---|---|
| Salida de `indexar.py` y una búsqueda | ✅ Sección 1 (captura `s5-indexar.png` y texto de terminal) |
| `/mcp` con 3 servidores | ✅ Sección 2 (captura `s5-mcp-3-servidores.png` y `claude mcp list`) |
| Demo de punta a punta | ✅ Sección «Demo de punta a punta» y [`docs/demo.md`](demo.md) (capturas `rag-1`, `rag-2`, `rag-4`; el paso 3 solo en texto) |
| Prueba de máquina limpia | ✅ Sección 4 (todo pasa; `poetry install` necesita una ruta corta en Windows) |
