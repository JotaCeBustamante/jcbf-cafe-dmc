"""Búsqueda semántica en el índice del proyecto.

Uso:  poetry run python rag/buscar.py "dónde se valida el stock"
      poetry run python rag/buscar.py --codigo "dónde se valida el stock"   # sin docs ni tests
      poetry run python rag/buscar.py --tipo markdown "por qué se separó el catálogo"
      poetry run python rag/buscar.py --hibrido "StockInsuficiente al crear pedido"
"""
import re
import sys
from pathlib import Path

import chromadb

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))  # para importar rag.indexar también al correr este archivo directo
from rag.indexar import COLECCION, funcion_embeddings  # misma función que al indexar

# Solo código de implementación: fragmentos .py que no están en tests/
FILTRO_CODIGO = {"$and": [{"tipo": "python"}, {"prueba": False}]}
TIPOS = ("python", "markdown", "sql")  # valores del metadato "tipo" que escribe indexar.py


def filtro(tipo: str | None = None, solo_codigo: bool = False) -> dict | None:
    """Arma el where de Chroma. tipo: "python" (código), "markdown" (docs) o "sql" (tablas del
    esquema); None = todo."""
    if tipo is not None and tipo not in TIPOS:
        raise ValueError(f"tipo debe ser 'python', 'markdown' o 'sql', no {tipo!r}")
    if solo_codigo:
        if tipo not in (None, "python"):
            raise ValueError(f"solo_codigo busca en .py: no se puede combinar con tipo={tipo!r}")
        return FILTRO_CODIGO
    return {"tipo": tipo} if tipo else None


def buscar(consulta: str, n: int = 3, solo_codigo: bool = False,
           tipo: str | None = None) -> list[dict]:
    """Los n fragmentos más parecidos a la consulta.
    - tipo="python" busca solo en código (tests incluidos); "markdown", solo en docs; "sql",
      solo en las tablas del esquema (un fragmento por CREATE TABLE).
    - solo_codigo=True busca en código sin tests: para "¿dónde está implementado...?"."""
    where = filtro(tipo, solo_codigo)  # valida antes de abrir el índice
    r = _coleccion().query(query_texts=[consulta], n_results=n, where=where)
    return [
        {**meta, "distancia": round(dist, 3), "fragmento": doc}
        for meta, dist, doc in zip(r["metadatas"][0], r["distances"][0], r["documents"][0])
    ]


def _coleccion():
    cliente = chromadb.PersistentClient(path=str(RAIZ / ".chroma"))
    try:
        return cliente.get_collection(COLECCION, embedding_function=funcion_embeddings())
    except Exception as e:  # la colección no existe todavía
        raise RuntimeError("No hay índice. Ejecuta: poetry run python rag/indexar.py") from e


def palabras_clave(consulta: str) -> list[str]:
    """Palabras de 4 o más letras de la consulta, sin repetir y en su orden."""
    return list(dict.fromkeys(re.findall(r"[^\W\d_]{4,}", consulta)))


def _formas(palabra: str) -> list[str]:
    # $contains de Chroma distingue mayúsculas: se busca tal cual, en minúsculas y con
    # mayúscula inicial ("pedido" encuentra también "Pedido"; "StockInsuficiente", tal cual).
    return list(dict.fromkeys((palabra, palabra.lower(), palabra.capitalize())))


def buscar_hibrido(consulta: str, n: int = 3, solo_codigo: bool = False,
                   tipo: str | None = None) -> list[dict]:
    """Búsqueda semántica + coincidencia literal de palabras de 4 o más letras de la consulta.

    Orden: primero los fragmentos que salen en las dos búsquedas, después los solo semánticos
    (por distancia) y al final hasta n solo literales (los que contienen más palabras primero).
    Cada resultado lleva "origen" ("ambos", "semantico" o "exacto") y "coincidencias" (las
    palabras de la consulta que contiene). Los solo literales no tienen distancia (None).
    """
    where = filtro(tipo, solo_codigo)
    col = _coleccion()
    sem = col.query(query_texts=[consulta], n_results=n, where=where)
    palabras = palabras_clave(consulta)
    variantes = [f for p in palabras for f in _formas(p)]
    exactos = {}
    if variantes:
        condicion = ({"$contains": variantes[0]} if len(variantes) == 1
                     else {"$or": [{"$contains": v} for v in variantes]})
        r = col.get(where=where, where_document=condicion, include=["metadatas", "documents"])
        exactos = {i: (meta, doc) for i, meta, doc in zip(r["ids"], r["metadatas"], r["documents"])}

    def coincidencias(doc: str) -> list[str]:
        return [p for p in palabras if any(f in doc for f in _formas(p))]

    ambos, solo_sem = [], []
    for i, meta, dist, doc in zip(sem["ids"][0], sem["metadatas"][0], sem["distances"][0],
                                  sem["documents"][0]):
        h = {**meta, "distancia": round(dist, 3), "fragmento": doc,
             "origen": "ambos" if i in exactos else "semantico", "coincidencias": coincidencias(doc)}
        (ambos if i in exactos else solo_sem).append(h)
    vistos = set(sem["ids"][0])
    solo_exacto = [{**meta, "distancia": None, "fragmento": doc, "origen": "exacto",
                    "coincidencias": coincidencias(doc)}
                   for i, (meta, doc) in exactos.items() if i not in vistos]
    solo_exacto.sort(key=lambda h: -len(h["coincidencias"]))  # sort estable: los empates quedan en el orden de Chroma
    return ambos + solo_sem + solo_exacto[:n]


if __name__ == "__main__":
    args = sys.argv[1:]
    solo_codigo = "--codigo" in args
    hibrido = "--hibrido" in args
    args = [a for a in args if a not in ("--codigo", "--hibrido")]
    tipo = None
    if "--tipo" in args:
        i = args.index("--tipo")
        tipo = args[i + 1] if i + 1 < len(args) else ""
        del args[i:i + 2]
    if not args:
        sys.exit('Uso: poetry run python rag/buscar.py [--codigo] [--hibrido] [--tipo python|markdown|sql] "pregunta"')
    try:
        funcion = buscar_hibrido if hibrido else buscar
        hits = funcion(" ".join(args), solo_codigo=solo_codigo, tipo=tipo)
    except ValueError as e:
        sys.exit(str(e))
    for h in hits:
        dist = "  -  " if h["distancia"] is None else f"{h['distancia']:.3f}"
        extra = f"  [{h['origen']}: {', '.join(h['coincidencias'])}]" if hibrido else ""
        print(f"{dist}  {h['ruta']}:{h['inicio']}-{h['fin']}  ({h['nombre']}){extra}")