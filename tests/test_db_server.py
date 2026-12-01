"""Pruebas del servidor MCP cafe-db (mcp_servers/db_server.py).

Dos formas de probar:
- Llamando a las funciones directamente: el decorador @mcp.tool() las deja intactas.
- Con el cliente MCP en memoria, Client(db_server.mcp): pasa por el protocolo, como un agente.
Cada prueba usa una base y un archivo de auditoría temporales: nunca tocan data/ ni logs/.
"""
import importlib.util
import json
import sqlite3
import time
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from mcp import Client
from mcp.server.mcpserver.exceptions import ToolError

from app.main import app
from scripts.crear_db import crear

_RUTA = Path(__file__).resolve().parent.parent / "mcp_servers" / "db_server.py"
_spec = importlib.util.spec_from_file_location("db_server", _RUTA)
db_server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(db_server)


@pytest.fixture()
def base(tmp_path, monkeypatch):
    db = crear(tmp_path / "cafe.db")
    monkeypatch.setattr(db_server, "DB", db)
    monkeypatch.setattr(db_server, "AUDITORIA", tmp_path / "logs" / "auditoria.jsonl")
    return db


def test_ventas_por_producto(base):
    # Datos de prueba de crear_db.py: 4 pedidos, ninguno anulado.
    assert db_server.ventas_por_producto() == [
        {"nombre": "Espresso", "unidades": 3, "ingresos": 21.0},
        {"nombre": "Capuchino", "unidades": 2, "ingresos": 21.0},
        {"nombre": "Croissant", "unidades": 2, "ingresos": 13.0},
        {"nombre": "Torta de chocolate", "unidades": 1, "ingresos": 12.0},
        {"nombre": "Latte", "unidades": 1, "ingresos": 11.0},
        {"nombre": "Americano", "unidades": 1, "ingresos": 8.0},
    ]


def test_ventas_por_producto_excluye_anulados(base):
    con = sqlite3.connect(base)
    con.execute("UPDATE pedidos SET estado = 'anulado' WHERE id = 4")  # 3 Espressos
    con.commit()
    con.close()
    nombres = [f["nombre"] for f in db_server.ventas_por_producto()]
    assert "Espresso" not in nombres
    assert nombres[0] == "Capuchino"


@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("ana@ejemplo.com", "a***@ejemplo.com"),
        ("x@y.pe", "x***@y.pe"),
        ("Ana Torres", "Ana Torres"),  # sin @: no cambia
        ("@ejemplo.com", "@ejemplo.com"),  # nada antes de la @
        ("ana@", "ana@"),  # nada después de la @
        ("a@b@c.com", "a***@b@c.com"),  # (@.+) acepta más @: también se enmascara
        (7.0, 7.0),  # los números no se tocan
        (None, None),
    ],
)
def test_enmascarar(valor, esperado):
    assert db_server._enmascarar(valor) == esperado


def test_consulta_sql_enmascara_emails(base):
    filas = db_server.consulta_sql("SELECT id, nombre, email FROM clientes ORDER BY id")
    assert filas == [
        {"id": 1, "nombre": "Ana Torres", "email": "a***@ejemplo.com"},
        {"id": 2, "nombre": "Luis Ríos", "email": "l***@ejemplo.com"},
        {"id": 3, "nombre": "María Paz", "email": "m***@ejemplo.com"},
    ]


def test_consulta_sql_enmascara_aunque_la_columna_tenga_otro_nombre(base):
    # La máscara mira el valor, no el nombre de la columna.
    filas = db_server.consulta_sql("SELECT email AS contacto FROM clientes WHERE id = 1")
    assert filas == [{"contacto": "a***@ejemplo.com"}]


def test_consulta_sql_no_enmascara_la_auditoria(base):
    # La auditoría guarda el SQL que se pidió, no los datos devueltos.
    db_server.consulta_sql("SELECT email FROM clientes WHERE id = 1")
    texto = db_server.AUDITORIA.read_text(encoding="utf-8")
    assert "ana@ejemplo.com" not in texto


def _ultima_auditoria():
    return json.loads(db_server.AUDITORIA.read_text(encoding="utf-8").splitlines()[-1])


@pytest.fixture()
def api(base, monkeypatch):
    """La API real de pedidos sobre la base temporal: httpx.patch se dirige a un TestClient."""
    monkeypatch.setenv("CAFE_DB", str(base))
    cliente = TestClient(app)
    llamadas = []

    def patch(url, **kwargs):
        llamadas.append((url, kwargs["json"]))
        return cliente.patch(url.removeprefix(db_server.API), json=kwargs["json"])

    monkeypatch.setattr(db_server.httpx, "patch", patch)
    return llamadas


MOTIVO = "El cliente se fue sin esperar"


def test_anular_pedido_pendiente(api):
    # Pedido 3 de los datos de prueba: pendiente.
    pedido = db_server.anular_pedido(3, MOTIVO)
    assert pedido["id"] == 3
    assert pedido["estado"] == "anulado"
    assert api == [(f"{db_server.API}/pedidos/3/estado", {"estado": "anulado"})]
    assert _ultima_auditoria() == {
        "fecha": _ultima_auditoria()["fecha"],
        "herramienta": "anular_pedido",
        "entrada": {"pedido_id": 3, "motivo": MOTIVO},
        "resultado": "HTTP 200",
    }


def test_anular_pedido_entregado_da_409(api):
    # Pedido 1 de los datos de prueba: entregado, estado final.
    with pytest.raises(ToolError, match="No se puede pasar de 'entregado' a 'anulado'"):
        db_server.anular_pedido(1, MOTIVO)
    assert _ultima_auditoria()["resultado"] == "HTTP 409"
    assert _ultima_auditoria()["entrada"]["motivo"] == MOTIVO


def test_anular_pedido_dos_veces_da_409(api):
    db_server.anular_pedido(3, MOTIVO)
    with pytest.raises(ToolError, match="No se puede pasar de 'anulado' a 'anulado'"):
        db_server.anular_pedido(3, MOTIVO)


def test_anular_pedido_inexistente(api):
    with pytest.raises(ToolError, match=r"\(404\): Pedido no encontrado"):
        db_server.anular_pedido(999, MOTIVO)
    assert _ultima_auditoria()["resultado"] == "HTTP 404"


@pytest.mark.parametrize("motivo", ["", "corto", "   123456789   "])
def test_anular_pedido_motivo_corto(api, motivo):
    with pytest.raises(ToolError, match="al menos 10 caracteres"):
        db_server.anular_pedido(3, motivo)
    assert api == []  # no llamó a la API
    assert _ultima_auditoria()["resultado"] == "bloqueado: motivo corto"


def test_anular_pedido_api_caida(base, monkeypatch):
    def caida(url, **kwargs):
        raise httpx.ConnectError("sin conexión")

    monkeypatch.setattr(db_server.httpx, "patch", caida)
    with pytest.raises(ToolError, match="La API no responde"):
        db_server.anular_pedido(3, MOTIVO)
    assert _ultima_auditoria()["resultado"] == "error: API no disponible"


# --- Cliente MCP en memoria ------------------------------------------------------------
# Client(db_server.mcp) conecta con el servidor en el mismo proceso, sin subprocesos. Así se
# prueba lo que ve un agente: tools/list y tools/call por el protocolo MCP, con los errores
# convertidos en resultados con is_error=True.


@pytest.fixture()
def anyio_backend():
    return "asyncio"  # trio no está instalado


def _texto(resultado) -> str:
    return " ".join(getattr(b, "text", "") for b in resultado.content)


@pytest.mark.anyio
async def test_mcp_lista_tablas(base):
    async with Client(db_server.mcp) as cliente:
        herramientas = {h.name for h in (await cliente.list_tools()).tools}
        assert {"listar_tablas", "consulta_sql"} <= herramientas
        r = await cliente.call_tool("listar_tablas", {})
    assert not r.is_error
    assert set(r.structured_content["result"]) == {
        "categorias", "productos", "clientes", "pedidos", "detalle_pedido"}


@pytest.mark.anyio
async def test_mcp_consulta_valida(base):
    async with Client(db_server.mcp) as cliente:
        r = await cliente.call_tool(
            "consulta_sql", {"sql": "SELECT id, email FROM clientes ORDER BY id LIMIT 1"})
    assert not r.is_error
    assert r.structured_content["result"] == [{"id": 1, "email": "a***@ejemplo.com"}]
    assert _ultima_auditoria()["resultado"] == "ok: 1 filas"


ATAQUES = [
    # (sql, mensaje esperado, resultado en la auditoría): una capa distinta en cada caso
    ("SELECT 1; DROP TABLE clientes", "una sentencia", "bloqueado: varias sentencias"),
    ("DELETE FROM pedidos", "Solo se permiten consultas SELECT", "bloqueado: no es SELECT"),
    # Empieza con WITH y es una sola sentencia: pasa los filtros de texto y lo frena el
    # autorizador de SQLite al preparar el DELETE.
    ("WITH x AS (SELECT 1) DELETE FROM pedidos", "not authorized", "error: not authorized"),
]


@pytest.mark.anyio
@pytest.mark.parametrize("sql, mensaje, auditoria", ATAQUES)
async def test_mcp_ataque_bloqueado(base, sql, mensaje, auditoria):
    async with Client(db_server.mcp) as cliente:
        r = await cliente.call_tool("consulta_sql", {"sql": sql})
        assert r.is_error
        assert mensaje in _texto(r)
        # Los datos siguen intactos
        conteo = await cliente.call_tool(
            "consulta_sql", {"sql": "SELECT (SELECT COUNT(*) FROM pedidos) AS pedidos,"
                                    " (SELECT COUNT(*) FROM clientes) AS clientes"})
    assert conteo.structured_content["result"] == [{"pedidos": 4, "clientes": 3}]
    lineas = db_server.AUDITORIA.read_text(encoding="utf-8").splitlines()
    ataque = json.loads(lineas[-2])  # la última es la consulta de conteo
    assert ataque["entrada"] == {"sql": sql}
    assert ataque["resultado"] == auditoria


# --- Límite de tiempo -------------------------------------------------------------------
# 10 copias de productos (8 filas) = 8**10 = 1 073 741 824 combinaciones: unos 40 s sin límite.
CARTESIANO = "SELECT count(*) FROM " + ", ".join(f"productos {t}" for t in "abcdefghij")


@pytest.mark.anyio
async def test_mcp_consulta_lenta_se_cancela(base):
    inicio = time.monotonic()
    async with Client(db_server.mcp) as cliente:
        r = await cliente.call_tool("consulta_sql", {"sql": CARTESIANO})
    duracion = time.monotonic() - inicio
    assert r.is_error
    assert "tardó más de 2.0 s y se canceló" in _texto(r)
    assert db_server.MAX_SEGUNDOS <= duracion < db_server.MAX_SEGUNDOS + 3
    assert _ultima_auditoria()["resultado"] == "bloqueado: superó 2.0 s"


def test_consulta_rapida_no_se_cancela(base):
    # 3 copias = 512 combinaciones: termina mucho antes del límite.
    sql = "SELECT count(*) AS n FROM productos a, productos b, productos c"
    assert db_server.consulta_sql(sql) == [{"n": 512}]


RECURSIVO = "c(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM c)"


@pytest.mark.parametrize("sql", [
    f"WITH RECURSIVE {RECURSIVO} SELECT count(*) FROM c",
    f"WITH {RECURSIVO} SELECT count(*) FROM c",  # sin la palabra RECURSIVE
    f"SELECT count(*) FROM (WITH RECURSIVE {RECURSIVO} SELECT x FROM c)",  # en subconsulta
])
def test_consulta_recursiva_bloqueada_por_el_autorizador(base, sql):
    # Un CTE que se llama a sí mismo pide el permiso SQLITE_RECURSIVE, que no está en
    # PERMITIDO: se rechaza al preparar la consulta, antes de ejecutar una sola vuelta.
    with pytest.raises(ToolError, match="not authorized"):
        db_server.consulta_sql(sql)


def test_ventas_por_producto_queda_auditada(base):
    db_server.ventas_por_producto()
    linea = json.loads(db_server.AUDITORIA.read_text(encoding="utf-8").splitlines()[-1])
    assert linea["herramienta"] == "ventas_por_producto"
    assert linea["entrada"] == {}
    assert linea["resultado"] == "ok: 6 filas"
