# Arquitectura de CaféDMC

Stack: ver [ADR-0001](adr/0001-stack.md).

## 1. Contexto (C4 nivel 1)

```mermaid
flowchart LR
    cliente["Cliente<br/>(persona)"]
    dev["Desarrollador<br/>(persona)"]
    agente["Agente IA"]
    sistema["CaféDMC<br/>(sistema de pedidos)"]

    cliente -->|"Ve menú y hace pedidos"| sistema
    dev -->|"Desarrolla y prueba"| sistema
    dev -->|"Da instrucciones"| agente
    agente -->|"Lee, prueba y modifica"| sistema
```

## 2. Contenedores (C4 nivel 2)

Desde [ADR-0003](adr/0003-separar-catalogo-como-servicio.md), el catálogo corre como servicio
propio.

```mermaid
flowchart LR
    cliente["Cliente"]
    agente["Agente IA"]

    subgraph cafedmc["CaféDMC"]
        ui["Pantalla<br/>(Streamlit, :8501)"]
        api["API de pedidos y clientes<br/>(FastAPI, :8000)"]
        catalogo["Servicio de catálogo<br/>(FastAPI, :8001)"]
        db[("SQLite<br/>data/cafe.db")]
    end

    mcp["Servidores MCP"]

    cliente -->|"Usa"| ui
    ui -->|"HTTP/JSON: productos"| catalogo
    ui -->|"HTTP/JSON: pedidos y clientes"| api
    api -->|"HTTP/JSON: precio, stock,<br/>descontar y devolver"| catalogo
    api -->|"SQL: clientes, pedidos,<br/>detalle_pedido"| db
    catalogo -->|"SQL: productos, categorias"| db
    agente -->|"Consulta"| mcp
    mcp -.->|"Solo lectura"| db
    agente -->|"Escrituras HTTP"| api
    agente -->|"Escrituras HTTP"| catalogo
```

- El agente lee la base solo a través de MCP; todo cambio de datos pasa por los servicios.
- Los dos servicios comparten la misma SQLite, pero cada uno hace SQL solo sobre sus tablas.
  Pedidos no tiene transacción común con el stock: si un descuento falla, devuelve lo ya
  descontado (compensación, ver ADR-0003).

## 3. Componentes de la API (C4 nivel 3)

### 3.1 Estado actual

Dos procesos ([ADR-0003](adr/0003-separar-catalogo-como-servicio.md)) y un archivo por
contexto. Cada archivo tiene juntos el router, las reglas y el SQL de sus tablas.

```mermaid
flowchart TB
    ui["Pantalla Streamlit<br/>ui/streamlit_app.py"]

    subgraph apiProc["API de pedidos y clientes · puerto 8000"]
        main["main.py<br/>App FastAPI e include_router"]
        pedidos["pedidos.py<br/>/pedidos: crear, consultar, cambiar estado<br/>Reglas: TRANSICIONES y compensación"]
        clientes["clientes.py<br/>/clientes: datos y Mis pedidos"]
        catCliente["catalogo_cliente.py<br/>Cliente HTTP del catálogo"]
        modelosA["modelos.py<br/>Modelos Pydantic"]
        dbA["db.py<br/>Conexión SQLite por petición"]
    end

    subgraph catProc["Servicio de catálogo · puerto 8001"]
        catMain["catalogo_main.py<br/>App FastAPI"]
        catalogo["catalogo.py<br/>/productos: listar, disponible,<br/>descontar y devolver stock"]
        modelosC["modelos.py"]
        dbC["db.py"]
    end

    db[("SQLite<br/>data/cafe.db")]

    ui -->|"HTTP/JSON (CAFE_API)"| main
    ui -->|"HTTP/JSON (CAFE_CATALOGO_API)"| catMain
    main --> pedidos
    main --> clientes
    clientes -->|"listar_por_cliente"| pedidos
    pedidos --> catCliente
    catCliente -->|"HTTP: precio, descontar, devolver"| catMain
    catMain --> catalogo
    pedidos --> modelosA
    clientes --> modelosA
    catalogo --> modelosC
    pedidos -->|"SQL: pedidos, detalle_pedido"| dbA
    clientes -->|"SQL: clientes"| dbA
    catalogo -->|"SQL: productos, categorias"| dbC
    dbA --> db
    dbC --> db
```

| Componente | Responsabilidad |
|---|---|
| `main.py` / `catalogo_main.py` | Crean cada app FastAPI y registran sus routers; exponen `/salud`. |
| `pedidos.py` | Endpoints de pedidos, reglas de estado (`TRANSICIONES`) y compensación de stock. Dueño de `pedidos` y `detalle_pedido`. |
| `clientes.py` | Endpoints de clientes. Dueño de `clientes`. Para «Mis pedidos» usa `pedidos.listar_por_cliente`. |
| `catalogo.py` | Endpoints del catálogo, descuento atómico de stock y devolución. Dueño de `productos` y `categorias`. |
| `catalogo_cliente.py` | Llama al catálogo por HTTP y traduce sus errores (404, 409, caída) a excepciones. |
| `modelos.py` | Modelos Pydantic de entrada y salida. |
| `db.py` | Abre una conexión a SQLite por petición (ruta en `CAFE_DB`). |

Diferencias con el diseño objetivo (3.2), pendientes:
- Las reglas y el SQL están en el mismo archivo que el router; no hay `servicio.py` ni
  `repositorio.py`.
- `crear_pedido` (`pedidos.py`) consulta la tabla `clientes` para comprobar que el cliente existe.
  Esa tabla es de `clientes.py`.

### 3.2 Diseño objetivo (ADR-0002), todavía no implementado

Estructura acordada en [ADR-0002](adr/0002-estilo-arquitectura.md): un módulo por contexto con
cuatro capas. Desde [ADR-0003](adr/0003-separar-catalogo-como-servicio.md) el catálogo es otro
proceso, así que la flecha «API interna» de Pedidos a Catálogo se implementa como una llamada HTTP
(`catalogo_cliente.py`), y el pedido y el stock ya no comparten transacción.

```mermaid
flowchart TB
    ui["Pantalla Streamlit"]

    subgraph apiProc["API FastAPI (un proceso)"]
        main["main.py<br/>App FastAPI e include_router"]

        subgraph modCatalogo["Módulo Catálogo · app/catalogo/"]
            catRouter["router.py<br/>APIRouter /productos"]
            catSchemas["schemas.py<br/>Modelos Pydantic"]
            catService["servicio.py<br/>Reglas: precios y stock"]
            catRepo["repositorio.py<br/>SQL parametrizado"]
        end

        subgraph modPedidos["Módulo Pedidos · app/pedidos/"]
            pedRouter["router.py<br/>APIRouter /pedidos"]
            pedSchemas["schemas.py<br/>Modelos Pydantic"]
            pedService["servicio.py<br/>Reglas: estados del pedido"]
            pedRepo["repositorio.py<br/>SQL parametrizado"]
        end

        conexion["db.py<br/>Conexión y transacción SQLite"]
    end

    db[("SQLite")]

    ui -->|"HTTP/JSON"| main
    main --> catRouter
    main --> pedRouter
    catRouter -->|"valida y responde con"| catSchemas
    catRouter --> catService
    catService --> catRepo
    pedRouter -->|"valida y responde con"| pedSchemas
    pedRouter --> pedService
    pedService --> pedRepo
    pedService -->|"API interna: validar y descontar stock"| catService
    catRepo --> conexion
    pedRepo --> conexion
    conexion -->|"SQL"| db
```

| Componente | Responsabilidad |
|---|---|
| `main.py` | Crea la app FastAPI y registra el router de cada módulo. |
| `router.py` | Endpoints HTTP del módulo. Recibe y devuelve modelos Pydantic; delega en el servicio. |
| `schemas.py` | Modelos Pydantic de entrada y salida (lo que ve el cliente HTTP). |
| `servicio.py` | Reglas de negocio del módulo. Es la única puerta de entrada para otros módulos. |
| `repositorio.py` | Acceso a datos con SQL parametrizado, solo sobre las tablas del módulo. |
| `db.py` | Abre la conexión a SQLite y maneja la transacción, compartida por los repositorios. |

Reglas de conexión (ver ADR-0002):
- Un router solo habla con el servicio de su módulo; nunca con un repositorio.
- Pedidos usa Catálogo solo a través de su interfaz (hoy, por HTTP con `catalogo_cliente.py`); nunca importa su repositorio ni lee sus tablas.
- ~~Crear, pagar o anular un pedido y su efecto en el stock ocurren en la misma transacción de `db.py`.~~
  Reemplazada por ADR-0003: el stock vive en otro servicio, así que no hay transacción común. Si algo
  falla después de descontar, Pedidos devuelve el stock (compensación).

## 4. Modelo de datos (diagrama ER)

Tablas de `db/schema.sql`. Cada contexto es dueño de sus tablas: solo su código hace SQL sobre
ellas (AGENTS.md §4).

```mermaid
erDiagram
    categorias ||--o{ productos : "agrupa"
    clientes ||--o{ pedidos : "hace"
    pedidos ||--|{ detalle_pedido : "tiene"
    productos ||--o{ detalle_pedido : "aparece en"

    categorias {
        INTEGER id PK
        TEXT nombre UK "NOT NULL"
    }
    productos {
        INTEGER id PK
        TEXT nombre UK "NOT NULL"
        INTEGER categoria_id FK "NOT NULL"
        REAL precio "CHECK > 0"
        INTEGER stock "DEFAULT 0, CHECK >= 0"
        INTEGER activo "DEFAULT 1, 0 o 1"
    }
    clientes {
        INTEGER id PK
        TEXT nombre "NOT NULL"
        TEXT email UK "NOT NULL"
    }
    pedidos {
        INTEGER id PK
        INTEGER cliente_id FK "NOT NULL"
        TEXT fecha "DEFAULT datetime now, UTC"
        TEXT estado "pendiente, pagado, entregado o anulado"
        REAL total "DEFAULT 0"
    }
    detalle_pedido {
        INTEGER id PK
        INTEGER pedido_id FK "ON DELETE CASCADE"
        INTEGER producto_id FK "NOT NULL"
        INTEGER cantidad "CHECK > 0"
        REAL precio_unitario "NOT NULL"
    }
```

| Tabla | Dueño | Índices además de la clave primaria |
|---|---|---|
| `categorias` | Catálogo (servicio :8001) | `nombre` (UNIQUE) |
| `productos` | Catálogo (servicio :8001) | `nombre` (UNIQUE), `idx_productos_categoria (categoria_id)` |
| `clientes` | Pedidos y clientes (:8000)\* | `email` (UNIQUE) |
| `pedidos` | Pedidos y clientes (:8000) | `idx_pedidos_cliente (cliente_id)`, `idx_pedidos_estado (estado)` |
| `detalle_pedido` | Pedidos y clientes (:8000) | `idx_detalle_pedido (pedido_id)` |

Notas:
- `detalle_pedido.producto_id` es la única clave foránea que cruza de un contexto a otro. Hoy
  funciona porque los dos servicios comparten la base; si el catálogo pasa a una base propia
  (paso 3 de ADR-0002), habrá que quitarla.
- `precio_unitario` guarda el precio del producto al momento del pedido, así un cambio de precio
  posterior no altera los pedidos ya hechos.
- \* `clientes` la consultan `app/clientes.py` y `app/pedidos.py`; falta dejar un solo dueño
  (ver la bitácora).
