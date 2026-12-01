"""Servidor MCP de ARCHIVOS: el agente puede listar y leer archivos del proyecto, y guardar notas.

Seguridad (privilegio mínimo):
  - Solo dentro de la carpeta raíz del proyecto (bloquea ../ y rutas absolutas).
  - Nunca entrega secretos ni carpetas internas (.env, .git, .venv, data/).
  - Lectura con tamaño máximo. La única escritura es guardar_nota: solo en docs/notas/,
    con nombre validado, sin sobrescribir y con un máximo de caracteres.
IMPORTANTE: en un servidor stdio NO uses print(): stdout es el canal del protocolo.
"""
import logging
import os
import re
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

RAIZ = Path(os.environ.get("FS_RAIZ", Path(__file__).resolve().parent.parent)).resolve()
BLOQUEADOS = {
    ".env", ".git", ".venv", "data", ".chroma", "logs", "__pycache__",
    ".tools", ".pytest_cache", ".ruff_cache",  # herramientas y cachés: no son del proyecto
}
MAX_BYTES = 100_000
SUFIJOS_BUSQUEDA = {".py", ".md"}
MAX_COINCIDENCIAS = 30  # para no inundar el contexto del agente
CARPETA_NOTAS = Path("docs") / "notas"
NOMBRE_NOTA = re.compile(r"^[a-z0-9-]{1,40}$")  # sin "/", "\\", ".." ni extensión
MAX_CARACTERES_NOTA = 5_000

LECTURA = ToolAnnotations(read_only_hint=True, open_world_hint=False)

logging.basicConfig(level=logging.INFO)  # los logs van a stderr, no a stdout
log = logging.getLogger("fs_server")

mcp = MCPServer("cafe-archivos", instructions="Lee archivos del proyecto CaféDMC y guarda notas en docs/notas/.")


def _ruta_segura(relativa: str) -> Path:
    """Convierte una ruta relativa en absoluta y verifica que siga dentro de RAIZ."""
    destino = (RAIZ / relativa).resolve()
    if not destino.is_relative_to(RAIZ):
        raise ToolError(f"Acceso denegado: '{relativa}' está fuera del proyecto")
    if BLOQUEADOS & set(destino.relative_to(RAIZ).parts):
        raise ToolError(f"Acceso denegado: '{relativa}' es una carpeta o archivo protegido")
    return destino


@mcp.tool(annotations=LECTURA)
def listar_archivos(carpeta: str = ".") -> list[str]:
    """Lista archivos y carpetas dentro de una carpeta del proyecto (ruta relativa)."""
    base = _ruta_segura(carpeta)
    if not base.is_dir():
        raise ToolError(f"'{carpeta}' no es una carpeta")
    log.info("listar_archivos %s", carpeta)
    return sorted(
        p.name + ("/" if p.is_dir() else "")
        for p in base.iterdir()
        if p.name not in BLOQUEADOS
    )


@mcp.tool(annotations=LECTURA)
def leer_archivo(ruta: str) -> str:
    """Devuelve el contenido de un archivo de texto del proyecto (ruta relativa)."""
    archivo = _ruta_segura(ruta)
    if not archivo.is_file():
        raise ToolError(f"'{ruta}' no existe o no es un archivo")
    if archivo.stat().st_size > MAX_BYTES:
        raise ToolError(f"'{ruta}' supera {MAX_BYTES} bytes; pide una parte más pequeña")
    log.info("leer_archivo %s", ruta)
    return archivo.read_text(encoding="utf-8", errors="replace")


@mcp.tool(annotations=LECTURA)
def contar_lineas(ruta: str) -> int:
    """Devuelve el número de líneas en un archivo de texto del proyecto (ruta relativa)."""
    archivo = _ruta_segura(ruta)
    if not archivo.is_file():
        raise ToolError(f"'{ruta}' no existe o no es un archivo")
    if archivo.stat().st_size > MAX_BYTES:
        raise ToolError(f"'{ruta}' supera {MAX_BYTES} bytes; pide una parte más pequeña")
    log.info("contar_lineas %s", ruta)
    return sum(1 for _ in archivo.open("r", encoding="utf-8", errors="replace"))


@mcp.tool(annotations=LECTURA)
def buscar_texto(patron: str) -> list[str]:
    """Busca un texto (sin regex, distingue mayúsculas) en los .py y .md del proyecto.

    Devuelve hasta MAX_COINCIDENCIAS líneas con la forma 'ruta:línea: texto'.
    """
    if not patron.strip():
        raise ToolError("El patrón no puede estar vacío")
    log.info("buscar_texto %r", patron)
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


@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=False,
        destructive_hint=False,  # crea archivos nuevos; nunca sobrescribe ni borra
        idempotent_hint=False,  # repetir la llamada no da lo mismo: la segunda falla
        open_world_hint=False,
    )
)
def guardar_nota(nombre: str, texto: str) -> str:
    """Guarda una nota nueva en docs/notas/<nombre>.md y devuelve su ruta relativa.

    nombre: solo minúsculas, dígitos y guiones (1 a 40), sin carpeta ni extensión.
    texto: como máximo 5 000 caracteres. No sobrescribe una nota que ya exista.
    """
    if not NOMBRE_NOTA.fullmatch(nombre):
        raise ToolError(
            f"Nombre inválido: '{nombre}'. Usa de 1 a 40 minúsculas, dígitos o guiones, sin extensión"
        )
    if len(texto) > MAX_CARACTERES_NOTA:
        raise ToolError(f"La nota tiene {len(texto)} caracteres; el máximo es {MAX_CARACTERES_NOTA}")
    relativa = (CARPETA_NOTAS / f"{nombre}.md").as_posix()
    archivo = _ruta_segura(relativa)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    try:
        with archivo.open("x", encoding="utf-8", newline="\n") as f:  # "x": falla si ya existe
            f.write(texto)
    except FileExistsError:
        raise ToolError(f"Ya existe '{relativa}'; elige otro nombre") from None
    log.info("guardar_nota %s", relativa)
    return relativa


@mcp.resource("adr://lista", mime_type="text/plain")
def lista_adr() -> str:
    """Nombres de las decisiones de arquitectura (ADR) de docs/adr, una por línea."""
    log.info("recurso adr://lista")
    carpeta = RAIZ / "docs" / "adr"
    return "\n".join(sorted(a.name for a in carpeta.glob("[0-9][0-9][0-9][0-9]-*.md")))


if __name__ == "__main__":
    import sys

    if "--http" in sys.argv:  # modo remoto: http://127.0.0.1:8765/mcp
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
    else:
        mcp.run()  # modo local: stdio