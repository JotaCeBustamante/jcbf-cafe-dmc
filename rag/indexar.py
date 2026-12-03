"""Indexa el código y la documentación del proyecto en Chroma (RAG para código).

Estrategia de fragmentación (chunking):
  - .py  → un fragmento por función o clase de primer nivel (usando ast).
  - .md  → un fragmento por sección (cada encabezado #, ##, ###).
  - .sql → un fragmento por CREATE TABLE (de CREATE TABLE hasta su ";"), con la tabla como nombre.
Cada fragmento guarda metadatos: ruta, tipo, nombre y líneas, para citar la fuente, y `prueba`
(si está en tests/), para que buscar.py pueda buscar solo en la implementación.

Embeddings: OllamaEmbeddingFunction de Chroma (modelo nomic-embed-text), colección
"codigo_ollama". buscar.py importa funcion_embeddings() y COLECCION de aquí, así que se usa la
misma función al indexar y al buscar. Requiere Ollama corriendo: `ollama pull nomic-embed-text`.
Variables opcionales: OLLAMA_URL (http://localhost:11434) y OLLAMA_EMBED_MODEL.

Uso:  poetry run python rag/indexar.py                    # completo
      poetry run python rag/indexar.py app/db.py docs/x.md  # incremental: solo esos archivos
      poetry run python rag/indexar.py --ultimo-commit      # incremental: lo del último commit
"""
import ast
import os
import re
import subprocess
import sys
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

RAIZ = Path(__file__).resolve().parent.parent
# Se compara con cada parte de la ruta, así que sirve tanto para carpetas como para archivos.
# .tools: node/npm local (ruido). bitacora.md: diario del curso; habla de todo y tapa al código.
IGNORAR = {".venv", ".git", "data", ".chroma", "logs", "__pycache__", ".pytest_cache", ".ruff_cache",
           ".tools", "bitacora.md"}
COLECCION = "codigo_ollama"  # "codigo" era la de la función por defecto (all-MiniLM-L6-v2)


def funcion_embeddings() -> OllamaEmbeddingFunction:
    """La función de embeddings del índice. Indexar y buscar deben usar exactamente esta."""
    return OllamaEmbeddingFunction(
        url=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
        model_name=os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
        timeout=300)  # al indexar se mandan todos los fragmentos en una sola llamada

# CREATE TABLE [IF NOT EXISTS] nombre ( ... );  → grupo "tabla"; termina en el primer ";"
RE_CREATE_TABLE = re.compile(
    r"^[ \t]*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[\"`\[]?(?P<tabla>\w+)[^;]*;",
    re.IGNORECASE | re.MULTILINE)


def fragmentos_python(ruta: Path) -> list[dict]:
    texto = ruta.read_text(encoding="utf-8")
    lineas = texto.splitlines()
    try:
        arbol = ast.parse(texto)
    except SyntaxError:
        return []
    salida = []
    for nodo in arbol.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            inicio = (nodo.decorator_list[0].lineno if nodo.decorator_list else nodo.lineno)
            codigo = "\n".join(lineas[inicio - 1 : nodo.end_lineno])
            salida.append({"texto": codigo, "nombre": nodo.name, "tipo": "python",
                           "inicio": inicio, "fin": nodo.end_lineno})
    if not salida and texto.strip():  # archivo sin funciones: se indexa completo
        salida.append({"texto": texto, "nombre": ruta.stem, "tipo": "python",
                       "inicio": 1, "fin": len(lineas)})
    return salida


def fragmentos_markdown(ruta: Path) -> list[dict]:
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    cortes = [i for i, l in enumerate(lineas) if re.match(r"^#{1,3} ", l)] or [0]
    if cortes[0] != 0:
        cortes.insert(0, 0)
    salida = []
    for a, b in zip(cortes, cortes[1:] + [len(lineas)]):
        bloque = "\n".join(lineas[a:b]).strip()
        if bloque:
            titulo = lineas[a].lstrip("# ").strip() or ruta.stem
            salida.append({"texto": bloque, "nombre": titulo, "tipo": "markdown",
                           "inicio": a + 1, "fin": b})
    return salida


def fragmentos_sql(ruta: Path) -> list[dict]:
    texto = ruta.read_text(encoding="utf-8")
    salida = []
    for m in RE_CREATE_TABLE.finditer(texto):
        inicio = texto.count("\n", 0, m.start()) + 1
        salida.append({"texto": m.group(0).strip(), "nombre": m.group("tabla"), "tipo": "sql",
                       "inicio": inicio, "fin": inicio + m.group(0).count("\n")})
    return salida


EXTENSIONES = {".py": fragmentos_python, ".md": fragmentos_markdown, ".sql": fragmentos_sql}
METADATOS = ("ruta", "nombre", "tipo", "inicio", "fin", "prueba")


def indexable(rel: Path) -> bool:
    """Si un archivo (ruta relativa a la raíz) entra en el índice: extensión conocida y fuera de IGNORAR."""
    return rel.suffix in EXTENSIONES and not (IGNORAR & set(rel.parts))


def fragmentos_de(rel: Path) -> list[dict]:
    """Fragmentos de un archivo, con sus metadatos de ruta y `prueba`."""
    partes = EXTENSIONES[rel.suffix](RAIZ / rel)
    for p in partes:
        p["ruta"] = rel.as_posix()
        p["prueba"] = rel.parts[0] == "tests"  # para poder buscar solo en la implementación
    return partes


def recorrer() -> list[dict]:
    todos = []
    for ruta in sorted(RAIZ.rglob("*")):
        rel = ruta.relative_to(RAIZ)
        if indexable(rel) and ruta.is_file():
            todos.extend(fragmentos_de(rel))
    return todos


LOTE = 32  # fragmentos por llamada a Ollama: pedidos más chicos, menos riesgo de timeout


def _agregar(col, fragmentos: list[dict]) -> None:
    for i in range(0, len(fragmentos), LOTE):
        lote = fragmentos[i:i + LOTE]
        col.add(
            ids=[f"{f['ruta']}:{f['inicio']}" for f in lote],
            documents=[f"# {f['ruta']} · {f['nombre']}\n{f['texto']}" for f in lote],
            metadatas=[{k: f[k] for k in METADATOS} for f in lote],
        )


def indexar() -> int:
    """Reindexado completo, sin fragmentos huérfanos. Arma una colección nueva aparte y solo al
    terminar reemplaza a la anterior: si Ollama falla a mitad, el índice anterior sigue intacto."""
    fragmentos = recorrer()
    assert fragmentos, "No se encontraron archivos .py, .md ni .sql para indexar"
    cliente = chromadb.PersistentClient(path=str(RAIZ / ".chroma"))
    temporal = f"{COLECCION}_nueva"
    if temporal in [c.name for c in cliente.list_collections()]:
        cliente.delete_collection(temporal)  # restos de un intento anterior que falló
    col = cliente.create_collection(temporal, embedding_function=funcion_embeddings(),
                                    metadata={"hnsw:space": "cosine"})
    try:
        _agregar(col, fragmentos)
    except Exception:
        cliente.delete_collection(temporal)
        raise
    if COLECCION in [c.name for c in cliente.list_collections()]:
        cliente.delete_collection(COLECCION)
    col.modify(name=COLECCION)
    return len(fragmentos)


def indexar_archivos(rutas: list[str]) -> tuple[int, int]:
    """Reindexado incremental: por cada archivo, borra sus fragmentos y, si todavía existe y es
    indexable, agrega los nuevos (un archivo borrado solo pierde sus fragmentos).
    Devuelve (archivos reindexados, fragmentos agregados). Si no hay índice, o si cambió este
    mismo archivo (la fragmentación pudo cambiar), hace el reindexado completo."""
    rels = sorted({Path(r) for r in rutas if r.strip()})
    if Path("rag/indexar.py") in rels:
        return -1, indexar()
    cliente = chromadb.PersistentClient(path=str(RAIZ / ".chroma"))
    if COLECCION not in [c.name for c in cliente.list_collections()]:
        return -1, indexar()
    col = cliente.get_collection(COLECCION, embedding_function=funcion_embeddings())
    archivos = agregados = 0
    for rel in rels:
        if rel.suffix not in EXTENSIONES:
            continue
        col.delete(where={"ruta": rel.as_posix()})
        archivos += 1
        if indexable(rel) and (RAIZ / rel).is_file():
            nuevos = fragmentos_de(rel)
            _agregar(col, nuevos)
            agregados += len(nuevos)
    return archivos, agregados


def archivos_ultimo_commit() -> list[str]:
    """Archivos que cambió el último commit (incluye borrados y los dos lados de un renombre)."""
    salida = subprocess.run(["git", "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "HEAD"],
                            cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    return salida.splitlines()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        n = indexar()
        print(f"✅ {n} fragmentos indexados en .chroma/ (colección '{COLECCION}')", file=sys.stderr)
        sys.exit(0)
    rutas = archivos_ultimo_commit() if args == ["--ultimo-commit"] else args
    archivos, n = indexar_archivos(rutas)
    if archivos == -1:
        print(f"✅ reindexado completo: {n} fragmentos (colección '{COLECCION}')", file=sys.stderr)
    else:
        print(f"✅ incremental: {archivos} archivos, {n} fragmentos nuevos "
              f"(colección '{COLECCION}')", file=sys.stderr)
