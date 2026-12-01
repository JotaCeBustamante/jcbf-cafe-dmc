"""Pruebas del servidor MCP cafe-archivos (mcp_servers/fs_server.py).

Llaman a las funciones directamente: el decorador @mcp.tool() las deja intactas.
- Rutas bloqueadas y permitidas: sobre la raíz real del proyecto. El bloqueo ocurre antes
  de abrir el archivo, así que .env y data/ nunca se leen.
- buscar_texto: sobre una carpeta temporal, para no depender del contenido del repositorio.
"""
import importlib.util
from pathlib import Path

import pytest
from mcp.server.mcpserver.exceptions import ToolError

_RUTA = Path(__file__).resolve().parent.parent / "mcp_servers" / "fs_server.py"
_spec = importlib.util.spec_from_file_location("fs_server", _RUTA)
fs_server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fs_server)


# --- Rutas bloqueadas y permitidas (raíz real del proyecto) ---------------------------

RUTA_ABSOLUTA = str(Path(fs_server.RAIZ.anchor) / "Windows" / "win.ini")  # C:\Windows\win.ini


@pytest.mark.parametrize(
    "ruta, motivo",
    [
        ("../x", "fuera del proyecto"),
        ("docs/../../x", "fuera del proyecto"),
        (RUTA_ABSOLUTA, "fuera del proyecto"),
        (".env", "protegido"),
        (".git/config", "protegido"),
        ("data/cafe.db", "protegido"),
    ],
)
def test_ruta_bloqueada(ruta, motivo):
    with pytest.raises(ToolError, match=f"Acceso denegado: .*{motivo}"):
        fs_server.leer_archivo(ruta)


def test_agents_md_permitido():
    assert fs_server._ruta_segura("AGENTS.md") == fs_server.RAIZ / "AGENTS.md"
    assert fs_server.leer_archivo("AGENTS.md").startswith("# AGENTS.md")


# --- Recurso adr://lista -------------------------------------------------------------

def test_recurso_lista_adr(tmp_path, monkeypatch):
    monkeypatch.setattr(fs_server, "RAIZ", tmp_path)
    adr = tmp_path / "docs" / "adr"
    adr.mkdir(parents=True)
    for nombre in ["0002-b.md", "0001-a.md", "README.md", "plantilla.md"]:
        (adr / nombre).write_text("x", encoding="utf-8")
    assert fs_server.lista_adr() == "0001-a.md\n0002-b.md"


# --- buscar_texto (carpeta temporal) -----------------------------------------------

@pytest.fixture
def raiz(tmp_path, monkeypatch):
    monkeypatch.setattr(fs_server, "RAIZ", tmp_path)
    return tmp_path


def _escribir(raiz: Path, relativa: str, texto: str) -> None:
    archivo = raiz / relativa
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(texto, encoding="utf-8")


def test_buscar_texto_formato_ruta_linea_texto(raiz):
    _escribir(raiz, "app/modulo.py", "import os\n    x = 'aguja'\n")
    _escribir(raiz, "docs/nota.md", "# Título\notra aguja aquí\n")
    assert fs_server.buscar_texto("aguja") == [
        "app/modulo.py:2: x = 'aguja'",
        "docs/nota.md:2: otra aguja aquí",
    ]


def test_buscar_texto_solo_py_y_md(raiz):
    _escribir(raiz, "config.toml", "aguja\n")
    _escribir(raiz, "notas.txt", "aguja\n")
    _escribir(raiz, "a.py", "aguja\n")
    assert fs_server.buscar_texto("aguja") == ["a.py:1: aguja"]


@pytest.mark.parametrize("bloqueada", [".venv", "data", ".git", "__pycache__", ".tools"])
def test_buscar_texto_no_entra_en_carpetas_bloqueadas(raiz, bloqueada):
    _escribir(raiz, f"{bloqueada}/secreto.py", "aguja\n")
    _escribir(raiz, f"sub/{bloqueada}/secreto.md", "aguja\n")
    assert fs_server.buscar_texto("aguja") == []


def test_buscar_texto_corta_en_30(raiz):
    _escribir(raiz, "muchas.md", "aguja\n" * 50)
    resultados = fs_server.buscar_texto("aguja")
    assert len(resultados) == 30
    assert resultados[-1] == "muchas.md:30: aguja"


def test_buscar_texto_patron_vacio(raiz):
    with pytest.raises(ToolError):
        fs_server.buscar_texto("   ")


# --- Anotaciones de las herramientas (lo que ve un cliente MCP en tools/list) --------

def _anotaciones() -> dict:
    import asyncio

    return {h.name: h.annotations for h in asyncio.run(fs_server.mcp.list_tools())}


@pytest.mark.parametrize(
    "herramienta", ["listar_archivos", "leer_archivo", "contar_lineas", "buscar_texto"]
)
def test_herramientas_de_lectura_marcadas_read_only(herramienta):
    assert _anotaciones()[herramienta].read_only_hint is True


def test_guardar_nota_marcada_escritura_no_destructiva():
    a = _anotaciones()["guardar_nota"]
    assert a.read_only_hint is False
    assert a.destructive_hint is False


# --- guardar_nota (carpeta temporal) -----------------------------------------------

def test_guardar_nota_escribe_en_docs_notas(raiz):
    assert fs_server.guardar_nota("idea-1", "Hola\ncafé") == "docs/notas/idea-1.md"
    assert (raiz / "docs" / "notas" / "idea-1.md").read_text(encoding="utf-8") == "Hola\ncafé"


@pytest.mark.parametrize(
    "nombre",
    [
        "", "a" * 41, "../x", "..", "docs/x", "sub\\x", "C:\\x", "/x",
        "nota.md", "Nota", "con espacio", "café", ".env", "x\n",
    ],
)
def test_guardar_nota_rechaza_nombres_invalidos(raiz, nombre):
    with pytest.raises(ToolError, match="Nombre inválido"):
        fs_server.guardar_nota(nombre, "texto")
    assert not (raiz / "docs").exists()


def test_guardar_nota_limite_de_caracteres(raiz):
    assert fs_server.guardar_nota("justo", "x" * 5_000) == "docs/notas/justo.md"
    with pytest.raises(ToolError, match="máximo es 5000"):
        fs_server.guardar_nota("pasada", "x" * 5_001)
    assert not (raiz / "docs" / "notas" / "pasada.md").exists()


def test_guardar_nota_no_sobrescribe(raiz):
    fs_server.guardar_nota("unica", "original")
    with pytest.raises(ToolError, match="Ya existe"):
        fs_server.guardar_nota("unica", "otra cosa")
    assert (raiz / "docs" / "notas" / "unica.md").read_text(encoding="utf-8") == "original"
