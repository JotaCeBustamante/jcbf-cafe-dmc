"""Pruebas del RAG de código (rag/indexar.py, rag/buscar.py y el servidor MCP cafe-contexto),
sin cargar el modelo de embeddings: la colección de Chroma se reemplaza por una falsa."""
import importlib.util
from pathlib import Path

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from rag import buscar as buscar_mod
from rag import indexar

_RUTA = Path(__file__).resolve().parent.parent / "mcp_servers" / "rag_server.py"
_spec = importlib.util.spec_from_file_location("rag_server", _RUTA)
rag_server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rag_server)


def test_recorrer_marca_pruebas_e_ignora_ruido():
    fragmentos = indexar.recorrer()
    rutas = {f["ruta"] for f in fragmentos}
    assert not any(r.startswith(".tools/") for r in rutas)
    assert "docs/bitacora.md" not in rutas
    for f in fragmentos:
        assert f["prueba"] == f["ruta"].startswith("tests/")
    assert any(f["prueba"] for f in fragmentos) and any(not f["prueba"] for f in fragmentos)


class _ColeccionFalsa:
    def __init__(self):
        self.where = "sin llamar"

    def query(self, query_texts, n_results, where=None):
        self.where = where
        return {"metadatas": [[{"ruta": "app/db.py", "nombre": "get_conexion", "tipo": "python",
                                "inicio": 1, "fin": 2, "prueba": False}]],
                "distances": [[0.1234]], "documents": [["def get_conexion(): ..."]]}


def _con_coleccion_falsa(monkeypatch) -> _ColeccionFalsa:
    col = _ColeccionFalsa()

    class ClienteFalso:
        def __init__(self, path):
            pass

        def get_collection(self, nombre, embedding_function=None):
            assert nombre == "codigo_ollama" and embedding_function.name() == "ollama"
            return col

    monkeypatch.setattr(buscar_mod.chromadb, "PersistentClient", ClienteFalso)
    return col


def test_buscar_sin_filtro(monkeypatch):
    col = _con_coleccion_falsa(monkeypatch)
    hits = buscar_mod.buscar("conexión a la base")
    assert col.where is None
    assert hits[0]["ruta"] == "app/db.py" and hits[0]["distancia"] == 0.123


def test_buscar_solo_codigo_deja_fuera_docs_y_tests(monkeypatch):
    col = _con_coleccion_falsa(monkeypatch)
    buscar_mod.buscar("conexión a la base", solo_codigo=True)
    assert col.where == {"$and": [{"tipo": "python"}, {"prueba": False}]}


@pytest.mark.parametrize("tipo", ["python", "markdown"])
def test_buscar_por_tipo(monkeypatch, tipo):
    col = _con_coleccion_falsa(monkeypatch)
    buscar_mod.buscar("stock", tipo=tipo)
    assert col.where == {"tipo": tipo}


def test_buscar_tipo_invalido_no_consulta(monkeypatch):
    col = _con_coleccion_falsa(monkeypatch)
    with pytest.raises(ValueError, match="'python', 'markdown' o 'sql'"):
        buscar_mod.buscar("stock", tipo="json")
    assert col.where == "sin llamar"


def test_solo_codigo_con_tipo():
    assert buscar_mod.filtro("python", solo_codigo=True) == buscar_mod.FILTRO_CODIGO
    with pytest.raises(ValueError):
        buscar_mod.filtro("markdown", solo_codigo=True)


def test_buscar_codigo_pasa_tipo_a_buscar(monkeypatch):
    col = _con_coleccion_falsa(monkeypatch)
    hits = rag_server.buscar_codigo("por qué se separó el catálogo", tipo="markdown")
    assert col.where == {"tipo": "markdown"}
    assert hits[0]["ruta"] == "app/db.py"


def test_buscar_codigo_tipo_invalido_es_toolerror(monkeypatch):
    _con_coleccion_falsa(monkeypatch)
    with pytest.raises(ToolError, match="'python', 'markdown' o 'sql'"):
        rag_server.buscar_codigo("stock", tipo="json")


# --- .sql: un fragmento por CREATE TABLE ------------------------------------------------

def test_fragmentos_sql_uno_por_create_table(tmp_path):
    sql = tmp_path / "esquema.sql"
    sql.write_text(
        "-- comentario\n"
        "CREATE TABLE IF NOT EXISTS uno (\n    id INTEGER PRIMARY KEY\n);\n"
        "\n"
        "create table dos (id INTEGER, x TEXT CHECK (x IN ('a', 'b')));\n"
        "CREATE INDEX idx_dos ON dos(x);\n", encoding="utf-8")
    frags = indexar.fragmentos_sql(sql)
    assert [(f["nombre"], f["tipo"], f["inicio"], f["fin"]) for f in frags] == [
        ("uno", "sql", 2, 4), ("dos", "sql", 6, 6)]
    assert frags[0]["texto"].endswith(");") and "CREATE INDEX" not in frags[1]["texto"]


def test_recorrer_indexa_las_tablas_del_esquema():
    tablas = {f["nombre"] for f in indexar.recorrer() if f["ruta"] == "db/schema.sql"}
    assert tablas == {"categorias", "productos", "clientes", "pedidos", "detalle_pedido"}


def test_buscar_codigo_tipo_sql(monkeypatch):
    col = _con_coleccion_falsa(monkeypatch)
    rag_server.buscar_codigo("columnas de un pedido", tipo="sql")
    assert col.where == {"tipo": "sql"}
    with pytest.raises(ValueError):
        buscar_mod.filtro("sql", solo_codigo=True)


# --- buscar_hibrido: Chroma real en memoria con embeddings falsos -----------------------

class _EmbeddingFalso:
    """Vector = cuenta de letras a-z: determinista y sin descargar el modelo."""

    def __call__(self, input):
        return [[float(t.lower().count(c)) + 0.01 for c in "abcdefghijklmnopqrstuvwxyz"]
                for t in input]

    @staticmethod
    def name():
        return "falso"

    def supported_spaces(self):
        return ["cosine", "l2", "ip"]

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        return _EmbeddingFalso()

    def is_legacy(self):
        return False

    def embed_query(self, input):
        return self(input)


@pytest.fixture
def coleccion_memoria(monkeypatch, request):
    import chromadb
    cliente = chromadb.EphemeralClient()
    nombre = f"t_{request.node.name}"[:60].replace("[", "_").replace("]", "_")
    col = cliente.create_collection(nombre, embedding_function=_EmbeddingFalso(),
                                    metadata={"hnsw:space": "cosine"})
    docs = {
        "a": ("aaab aaab aaab", "python"),                  # semántico, sin palabras literales
        "b": ("aaaa aaab pedido", "python"),                # semántico y literal
        "c": ("zzzz qqqq Pedido xxxx stock", "python"),     # solo literal, 2 palabras
        "d": ("zzzz qqqq pedido", "markdown"),              # solo literal, 1 palabra
        "e": ("yyyy", "python"),                            # nada
    }
    col.add(ids=list(docs), documents=[d for d, _ in docs.values()],
            metadatas=[{"ruta": f"{i}.txt", "nombre": i, "tipo": t, "inicio": 1, "fin": 1,
                        "prueba": False} for i, (_, t) in docs.items()])
    monkeypatch.setattr(buscar_mod, "_coleccion", lambda: col)
    yield col
    cliente.delete_collection(nombre)


def test_palabras_clave_cuatro_o_mas_letras():
    assert buscar_mod.palabras_clave("¿Qué columnas tiene un pedido? pedido 2024 a_b") == [
        "columnas", "tiene", "pedido"]


def test_hibrido_orden_ambos_semantico_exacto(coleccion_memoria):
    hits = buscar_mod.buscar_hibrido("aaaa pedido stock", n=2)
    assert [(h["nombre"], h["origen"]) for h in hits] == [
        ("b", "ambos"), ("a", "semantico"), ("c", "exacto"), ("d", "exacto")]
    assert hits[0]["coincidencias"] == ["aaaa", "pedido"]
    assert hits[2]["distancia"] is None and hits[2]["coincidencias"] == ["pedido", "stock"]


def test_hibrido_respeta_tipo_y_limita_exactos(coleccion_memoria):
    hits = buscar_mod.buscar_hibrido("aaaa pedido stock", n=1, tipo="markdown")
    assert [(h["nombre"], h["origen"]) for h in hits] == [("d", "ambos")]
    hits = buscar_mod.buscar_hibrido("aaaa pedido", n=1)
    assert [h["origen"] for h in hits].count("exacto") <= 1


def test_formas_cubren_mayuscula_inicial():
    assert buscar_mod._formas("pedido") == ["pedido", "Pedido"]
    assert buscar_mod._formas("StockInsuficiente") == [
        "StockInsuficiente", "stockinsuficiente", "Stockinsuficiente"]


def test_hibrido_sin_palabras_largas_es_solo_semantico(coleccion_memoria):
    hits = buscar_mod.buscar_hibrido("aaa y", n=2)
    assert [h["origen"] for h in hits] == ["semantico", "semantico"]


# --- Reindexado incremental (indexar_archivos), sobre una carpeta temporal ----------------

@pytest.fixture
def proyecto_temporal(monkeypatch, tmp_path, request):
    """Raíz temporal + Chroma en memoria con embeddings falsos; devuelve una función que
    lista los ids del índice."""
    import chromadb
    cliente = chromadb.EphemeralClient()
    nombre = f"inc_{request.node.name}"[:60]
    monkeypatch.setattr(indexar, "RAIZ", tmp_path)
    monkeypatch.setattr(indexar, "COLECCION", nombre)
    monkeypatch.setattr(indexar, "funcion_embeddings", _EmbeddingFalso)
    monkeypatch.setattr(indexar.chromadb, "PersistentClient", lambda path: cliente)

    def ids():
        return set(cliente.get_collection(nombre).get(include=[])["ids"])

    yield ids
    if nombre in [c.name for c in cliente.list_collections()]:
        cliente.delete_collection(nombre)


def _escribir(raiz, rel, texto):
    (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
    (raiz / rel).write_text(texto, encoding="utf-8")


def test_incremental_sin_indice_hace_completo(proyecto_temporal, tmp_path):
    _escribir(tmp_path, "a.py", "def f():\n    pass\n")
    assert indexar.indexar_archivos(["a.py"]) == (-1, 1)
    assert proyecto_temporal() == {"a.py:1"}


def test_incremental_cambia_agrega_y_borra(proyecto_temporal, tmp_path):
    _escribir(tmp_path, "a.py", "def f():\n    pass\n\n\ndef g():\n    pass\n")
    _escribir(tmp_path, "c.py", "def h():\n    pass\n")
    _escribir(tmp_path, "docs/x.md", "# X\ntexto\n")
    indexar.indexar()
    assert proyecto_temporal() == {"a.py:1", "a.py:5", "c.py:1", "docs/x.md:1"}

    _escribir(tmp_path, "a.py", "def solo():\n    pass\n")    # cambia: 2 fragmentos → 1
    _escribir(tmp_path, "b.md", "# B\n\n## B2\n")              # nuevo
    (tmp_path / "c.py").unlink()                               # borrado
    _escribir(tmp_path, "notas.txt", "no se indexa")
    archivos, agregados = indexar.indexar_archivos(["a.py", "b.md", "c.py", "notas.txt"])

    assert (archivos, agregados) == (3, 3)
    assert proyecto_temporal() == {"a.py:1", "b.md:1", "b.md:3", "docs/x.md:1"}
    assert proyecto_temporal() == {f"{f['ruta']}:{f['inicio']}" for f in indexar.recorrer()}


def test_incremental_respeta_ignorar(proyecto_temporal, tmp_path):
    _escribir(tmp_path, "a.py", "def f():\n    pass\n")
    indexar.indexar()
    _escribir(tmp_path, "docs/bitacora.md", "# Diario\n")
    assert indexar.indexar_archivos(["docs/bitacora.md"]) == (1, 0)
    assert proyecto_temporal() == {"a.py:1"}


def test_incremental_si_cambia_indexar_py_hace_completo(proyecto_temporal, tmp_path):
    _escribir(tmp_path, "a.py", "def f():\n    pass\n")
    indexar.indexar()
    _escribir(tmp_path, "rag/indexar.py", "def nueva():\n    pass\n")
    assert indexar.indexar_archivos(["rag/indexar.py"]) == (-1, 2)


def test_completo_que_falla_deja_el_indice_anterior(proyecto_temporal, tmp_path, monkeypatch):
    _escribir(tmp_path, "a.py", "def f():\n    pass\n")
    indexar.indexar()
    _escribir(tmp_path, "b.py", "def g():\n    pass\n")

    def ollama_caido(col, fragmentos):
        raise ConnectionError("Ollama no responde")

    monkeypatch.setattr(indexar, "_agregar", ollama_caido)
    with pytest.raises(ConnectionError):
        indexar.indexar()
    assert proyecto_temporal() == {"a.py:1"}  # sigue el índice anterior, completo


def test_completo_por_lotes(proyecto_temporal, tmp_path, monkeypatch):
    monkeypatch.setattr(indexar, "LOTE", 2)
    _escribir(tmp_path, "a.py", "".join(f"def f{i}():\n    pass\n\n\n" for i in range(5)))
    assert indexar.indexar() == 5
    assert proyecto_temporal() == {f"a.py:{1 + 4 * i}" for i in range(5)}
