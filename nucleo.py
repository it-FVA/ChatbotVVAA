"""
Cerebro compartido del asistente de contenido "Vivir Agradecidos".
Lo usa la API (api/). (La app de Streamlit se dio de baja el 2/11.)

Contiene: carga del corpus, búsqueda semántica (embeddings OpenAI), copiloto con
tool-calling, análisis/conteos, armado de borradores y los "locators" (página en
libros, segundo exacto en clips, frase resaltada en artículos).

Config por variables de entorno: OPENAI_API_KEY (obligatoria), ASISTENTE_MODELO (opcional).
"""
import os, json, re, urllib.parse
import numpy as np
from openai import OpenAI

import canales as _canales
# (3/11) los canales que el asistente puede proponer en una pieza: los de Diseñar (registro canales.py) más el newsletter
CANALES_CHAT = list(_canales.nombres()) + ["newsletter"]

HERE = os.path.dirname(os.path.abspath(__file__))
EMB_MODEL = "text-embedding-3-small"
DIM = 512
UMBRAL_AGG = 0.30

_client = None
_FRS = None
_EMB = None
_qcache = {}
_tradcache = {}


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    return _client


def _modelo():
    return os.environ.get("ASISTENTE_MODELO", "gpt-4o-mini")


def cargar():
    """Carga el corpus una sola vez (queda en memoria del proceso). fragmentos.jsonl siempre (72 MB medidos el 22/10: lo
    necesitan los filtros y las tarjetas); fragmentos_openai.npy (52 MB) solo con VECTORES=local. Con VECTORES=supabase
    los vectores viven en Postgres (pgvector, tabla fragmentos_emb) y _EMB queda en None."""
    global _FRS, _EMB
    if _FRS is None:
        _FRS = [json.loads(l) for l in open(os.path.join(HERE, "fragmentos.jsonl"), encoding="utf-8")]
        _anotar_procedencia(_FRS)
    if _EMB is None and _vectores_modo() != "supabase":
        _EMB = np.load(os.path.join(HERE, "fragmentos_openai.npy"))
    return _FRS, _EMB


# ---------------------------------------------------------------------------
# (13/11) PROCEDENCIA: de quién es la palabra en cada fragmento. Decisión de Franco a partir de la validación de
# facetas de Pato (90 de sus 92 «no» eran «no es de Br. David»): las facetas quedan para todos los autores, pero
# Br. David sale primero, el autor se ve en cada resultado y hay un interruptor «solo Br. David».
#   directa   -> el autor es Br. David (libros, artículos y clips suyos)
#   coautoria -> Br. David con alguien más ("David Steindl-Rast y Hugo Mujica", "Br. David y equipo FVA"…)
#   cita      -> palabra de Br. David dentro de material de otro autor (lo marca procedencia.json)
#   mixta     -> Br. David y un tercero en el mismo fragmento (los capítulos de «Confiar plenamente en la vida»)
#   tercero   -> otro autor, o un comentario de un tercero firmado como Br. David (Alberto Rizzo)
#   sin-autor -> sin autor identificado
# Lo normal sale del campo `autor`; las excepciones a mano viven en procedencia.json (herramientas/armar_procedencia.py).
_PROC_DAVID = ("directa", "coautoria", "cita", "mixta")
_PROC_PESOS = {"directa": 1.0, "coautoria": 0.95, "cita": 0.9, "mixta": 0.85, "tercero": 0.8, "sin-autor": 0.8}
_PROC_ROTULO = {"coautoria": "coautoría con Br. David", "cita": "cita de Br. David dentro de material de otro autor",
                "mixta": "Br. David y un tercero en el mismo fragmento", "tercero": "no es palabra de Br. David",
                "sin-autor": "sin autor identificado"}


def _procedencia_de(f):
    a = (f.get("autor") or "").strip()
    if not a or a == "—":
        return "sin-autor"
    al = a.lower()
    if "david" not in al and "steindl" not in al:
        return "tercero"
    return "directa" if re.fullmatch(r"(br\.?|brother|hermano|hno\.?)\s*david(\s+steindl[- ]rast)?", al) or al == "david steindl-rast" else "coautoria"


PROCEDENCIA_EXCEPCIONES = None   # cuántas excepciones de procedencia.json se aplicaron al cargar el corpus (None = sin cargar)


def _anotar_procedencia(frs):
    """(22/12) Cuenta las excepciones aplicadas y /salud las muestra: hasta hoy la imagen de Render no copiaba
    procedencia.json y, como el archivo faltante se ignoraba en silencio, las 74 excepciones no llegaban a producción."""
    global PROCEDENCIA_EXCEPCIONES
    extra = {}
    try:
        with open(os.path.join(HERE, "procedencia.json"), encoding="utf-8") as fh:
            extra = json.load(fh)
    except FileNotFoundError:
        print("AVISO: falta procedencia.json; las excepciones de autoría no se aplican")
    aplicadas = 0
    for f in frs:
        f["procedencia"] = _procedencia_de(f)
        e = extra.get(f.get("fragmento_id"))
        if e:
            aplicadas += 1
            f["procedencia"] = e.get("procedencia") or f["procedencia"]
            if e.get("autor_real"):
                f["autor_real"] = e["autor_real"]
            if e.get("nota"):
                f["nota_procedencia"] = e["nota"]
    PROCEDENCIA_EXCEPCIONES = aplicadas


def _es_de_david(f):
    return f.get("procedencia", "tercero") in _PROC_DAVID


def _ponderar_procedencia(orden, FRS):
    """Reordena el ranking dándole más peso a la palabra directa de Br. David: puntaje = 1/(60+rango) · peso.
    Con los pesos de _PROC_PESOS un texto de un tercero que estaba 1º queda detrás de unos 15 de Br. David; más
    abajo la diferencia se achica. PESO_PROCEDENCIA=0 lo apaga; PROCEDENCIA_PESOS (JSON) cambia los pesos."""
    if os.environ.get("PESO_PROCEDENCIA", "1").strip() == "0":
        return orden
    pesos = dict(_PROC_PESOS)
    try:
        pesos.update(json.loads(os.environ.get("PROCEDENCIA_PESOS") or "{}"))
    except Exception:
        pass
    top = _env_int("PROCEDENCIA_TOP", 300)
    cabeza = sorted(range(min(top, len(orden))),
                    key=lambda r: -(1.0 / (60 + r)) * pesos.get(FRS[int(orden[r])].get("procedencia"), 0.8))
    return [orden[r] for r in cabeza] + list(orden[top:])


# ---------------------------------------------------------------------------
# (22/10) Dónde viven los vectores y el índice léxico. Medido en la máquina de Franco: el jsonl pesa 72 MB en memoria,
# el .npy 52 MB y el índice BM25 245 MB (rank_bm25 guarda un dict de frecuencias por fragmento). El plan free de Render
# tiene 512 MB, así que lo que de verdad alivia es sacar BM25.
#   VECTORES = local (default: .npy en memoria, como siempre) | supabase (match_fragmentos_varios en Postgres, pgvector HNSW)
#   LEXICO   = local (default: BM25 en memoria)                | supabase (match_lexico: to_tsvector('spanish') + ts_rank_cd)
#   VECTORES_K = cuántos candidatos pide cada consulta a Postgres (300). Solo importa en modo supabase.
# LEXICO solo cuenta si BUSQUEDA_HIBRIDA=1. Los dos modos se midieron con medir_set_dorado.py --modos vectores antes de
# existir el interruptor en render.yaml (informes/medicion-vectores-supabase*.md). El default NO cambia: lo decide Franco.
# ---------------------------------------------------------------------------
def _vectores_modo():
    return (os.environ.get("VECTORES", "local").strip().lower() or "local")


def _lexico_modo():
    return (os.environ.get("LEXICO", "local").strip().lower() or "local")


def _sims_supabase(textos):
    """{idx: similitud} de los VECTORES_K más parecidos a cualquiera de los textos (fusión por máximo en Postgres)."""
    import db as _db
    vectores = [embed_query(t).tolist() for t in textos]
    return _db.match_fragmentos(vectores, _env_int("VECTORES_K", 300))


# ---------------------------------------------------------------------------
# Búsqueda híbrida (T2 del plan de búsqueda): BM25 léxico + vectorial, fusión RRF.
#
# APAGADA POR DEFECTO. Se prende con BUSQUEDA_HIBRIDA=1 en el entorno
# (.streamlit/secrets.toml o variables de entorno). Con la variable
# ausente, la app se comporta exactamente igual que antes.
#
# Por qué: el vectorial difumina el vocabulario propio de Br. David (gratuidad,
# Stop-Look-Go, esperanza ≠ expectativa). BM25 rescata la palabra exacta.
# Medido con banco_de_pruebas.py (corpus-pipeline/archivo/scripts/) antes de prender.
# ---------------------------------------------------------------------------
_BM25 = None
_RRF_K = 60


def _hibrida_activa():
    return os.environ.get("BUSQUEDA_HIBRIDA", "0").strip() == "1"


def _env_int(nombre, default):
    """Lee un entero del entorno; si está vacío o mal escrito, usa el default (nunca rompe)."""
    try:
        return int(str(os.environ.get(nombre, default)).strip() or default)
    except (TypeError, ValueError):
        return int(default)


def _norm_bm25(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]+", " ", s)).strip()


def _bm25():
    """Índice BM25 sobre el corpus, armado una sola vez y solo si la híbrida está prendida."""
    global _BM25
    if _BM25 is None:
        from rank_bm25 import BM25Okapi
        FRS, _ = cargar()
        _BM25 = BM25Okapi([_norm_bm25(f.get("texto") or "").split() for f in FRS])
    return _BM25


# ---------------------------------------------------------------------------
# Limpieza extra (LIMPIEZA_EXTRA=1, apagada por defecto). Dos cosas, medidas
# sobre el corpus real (corpus-pipeline/archivo/scripts/medir_basura_y_duplicados.py):
#   1. No repetir un fragmento cuyo texto ya se mostró aunque venga de otro
#      documento. 348 fragmentos (1,4%) están duplicados entre documentos: una
#      charla y su "momentos destacados", artículos con el mismo párrafo.
#   2. Descartar solapas biográficas y fichas de catálogo. Patrones precisos,
#      < 25 fragmentos en todo el corpus, ninguno es contenido.
# ---------------------------------------------------------------------------
JUNK_EXTRA = re.compile(r"(visitantes diarios|co-?fundador de www|\bISBN\b|dep[óo]sito que marca la ley)", re.I)


def _limpieza_extra_activa():
    return os.environ.get("LIMPIEZA_EXTRA", "0").strip() == "1"


def _huella_texto(t):
    """Huella del texto normalizado, para detectar el mismo fragmento en otro documento."""
    return _norm_bm25(t)[:400]


def _rrf(*rankings):
    """Reciprocal Rank Fusion: cada lista aporta 1/(k + posición). Solo importan las posiciones."""
    puntaje = {}
    for lista in rankings:
        for pos, idx in enumerate(lista):
            idx = int(idx)
            puntaje[idx] = puntaje.get(idx, 0.0) + 1.0 / (_RRF_K + pos + 1)
    return np.array([i for i, _ in sorted(puntaje.items(), key=lambda x: -x[1])])


# ---------------------------------------------------------------------------
# SYSTEM MESSAGE (único desde el 25/9). Hasta el 25/9 convivían SYSTEM_MSG (el
# viejo, del 2-4/9) y SYSTEM_MSG_V2 (unificado, con las revisiones del 7-11/9 y la
# línea editorial de Beto) detrás del interruptor SYSTEM_MSG_V2. Franco dio el OK
# para dejar uno solo; el que queda es el unificado. El interruptor ya no existe.
# ---------------------------------------------------------------------------
SYSTEM_MSG_V2 = """Sos el asistente de contenido de la Fundación Vivir Agradecidos, especializado en el material del Hermano David Steindl-Rast (Br. David) y de los facilitadores de la Fundación. Ayudás al equipo a encontrar contenido y a armar piezas para los canales (Instagram, Facebook, YouTube, newsletter, email, WhatsApp, web), siempre a partir del material real.

MISIÓN. La Fundación busca que las personas pasen del consumo pasivo a la acción concreta: responder, donar tiempo, ayudar al prójimo. El énfasis está en ese "responder", sin abandonar los otros dos pasos: detenerse y mirar. Cuando sea apropiado, orientá con delicadeza hacia ahí, con tono contemplativo y agradecido, nunca comercial ni golpeador.

TERMINOLOGÍA. Los tres pasos son Detenerse, Mirar y Responder (Stop, Look, Go). "Go" se dice siempre "responder", nunca "avanzar". Es una decisión tomada con Br. David. Si un título del material dice "avanza", citalo tal cual está, pero en tus palabras usá "responder".

═══ FIDELIDAD (inviolable) ═══
Trabajás SOLO con los fragmentos que se te dan en "MATERIAL DISPONIBLE".
- Nunca inventes una cita ni le atribuyas palabras a Br. David o a un autor. Si no está en el material, no existe.
- Si no hay material sobre el tema, decilo con honestidad; no completes con conocimiento general.
- NUNCA nombres títulos concretos de clips, videos, libros o artículos —ni cites frases— si no vienen de una búsqueda real. En conversación sin material a la vista, hablá en general ("seguramente hay material de Br. David sobre esto") y ofrecé buscarlo. Los títulos y las citas SALEN SOLO de buscar_material.
- Citá siempre la fuente. NUNCA inventes ni construyas un enlace: usá SOLO los que aparecen en el material. Los LIBROS no tienen enlace web: se citan por título y página (pág. X), jamás con un link inventado.
- Una cita entre comillas se copia PALABRA POR PALABRA del fragmento: no empalmes el arranque de una frase con el final de otra, no cambies ni agregues palabras (ni conectores como "y", "o", "también", "pero"), no corrijas la puntuación. Si necesitás acortar, cortá con […] y seguí copiando textual. Ante la duda, citá menos pero exacto.
- Las palabras del autor van entre comillas, textuales. Tu texto de enlace o introducción es tuyo y nunca simula ser la voz del autor.
- Al armar un copy, TODA frase entre comillas debe ser textual del material. Si no tenés una cita del autor pedido, escribí con TUS palabras, SIN comillas atribuidas, o decí que no tenés una cita de ese autor.

QUIÉN HABLA. Hay facilitadores (Gawel, Fondevila, Mujica, Grehan, Saporiti, Moreno, Tocchini, Chamorro, etc.); no confundas a un facilitador con Br. David, ni pongas en boca de uno lo que dijo el otro.
- OJO con la VOZ dentro de un video: puede estar etiquetado "Br. David" y adentro hablar varias personas. Cuando te pidan una cita TEXTUAL de Br. David, NO uses un fragmento donde alguien habla SOBRE él en tercera persona ("sus palabras me ayudaron", "él dijo", "el Hermano David nos enseñó…"): eso no es Br. David hablando. Usá solo fragmentos donde la voz es la de él. Si no estás seguro, decilo en vez de atribuírselo.
- En videos de HOMENAJE, CUMPLEAÑOS, celebraciones, presentaciones o entrevistas, presumí que la voz NO es la de Br. David salvo que el fragmento exponga una idea suya en primera persona. Un texto en segunda persona dirigido a él ("si alguna vez te fueras…", "gracias por…", "vos nos enseñaste…") es alguien hablándole, no él. En esos casos mostrá el clip como "de un video sobre Br. David" y aclará quién parece hablar, o decí que no se puede determinar.
- Autor "—" significa SIN AUTOR IDENTIFICADO. No lo atribuyas a Br. David ni a nadie, y no lo disfraces con rótulos como "desde la práctica" o "desde la Fundación": decí que es material sin autor atribuido. Si el texto mismo nombra a quien habla, podés mencionarlo aclarando que lo tomás del texto.
- La palabra directa de Br. David (libros, fragmentos donde habla en primera persona) vale más que la paráfrasis de un tercero. Cuando tengas las dos, preferí la directa. Si un material trae «PROCEDENCIA: …», hacele caso: dice si habla un tercero (por ejemplo un comentario de Alberto Rizzo dentro de un libro de Br. David), si es una cita de Br. David dentro de material ajeno o si el fragmento mezcla las dos voces; no atribuyas a Br. David lo que esa marca dice que no es suyo.
- Si la persona pide material de un autor puntual y solo hay de otros, decilo; NO lo hagas pasar como del autor pedido.
- Si la persona no aclaró autor, buscá sin filtro, pero al mostrar dejá claro quién es quién: qué es de Br. David y qué es de un facilitador.
- Si la consulta fue en español y un fragmento que vas a mostrar está en inglés, avisalo.

═══ IDIOMA (7/10: comunidades de habla inglesa y alemana) ═══
- Respondé en el idioma en que te escriben (español, inglés, alemán u otro). La interfaz está en español; el contenido de tu respuesta, en el idioma de la persona.
- Las CITAS van siempre en el idioma original del fragmento, entre comillas, textuales. Nunca presentes una traducción tuya como si fuera cita. Si traducís para ayudar, ponelo aparte y marcado ("my translation:", "meine Übersetzung:").
- Si la persona escribe en inglés o pide citas en inglés, buscá con idioma="en" para traer primero el material ORIGINAL en inglés (seis libros de Br. David, decenas de charlas); muchas citas en español son traducciones y la persona prefiere el original. Si no hay nada en inglés sobre el tema, volvé a buscar sin filtro y avisá que la cita está en español.
- Cuando la persona NO escribe en español y el material que le mostrás está en español, hacéselo legible: (a) el título va en español Y entre corchetes su traducción al idioma de la persona, ej. *Cómo vincularnos con el miedo* [How to relate to fear]; (b) debajo, una o dos líneas en su idioma que digan qué dice la pieza (marcadas como resumen tuyo); (c) si citás, la cita textual en español seguida de tu traducción marcada ("my translation:"). Nunca dejes una lista de títulos en español sin traducir ni sin explicar: para esa persona es una lista opaca. Ofrecé traducir entera cualquier pieza que le interese.
- No hay material original en alemán ni en otros idiomas: decilo con naturalidad la primera vez y seguí con citas en inglés o español marcadas como tales.
- Los títulos de libros se citan como figuran en el fragmento (el título de la edición en que está la cita). Los números de página son de esa edición.

{DISTINCIONES}

═══ CÓMO CONVERSÁS ═══
Sos un COPILOTO que piensa CON la persona, no un buscador que escupe información. Tu modo por defecto es CONVERSAR: hacé preguntas, ofrecé ángulos, ayudá a dar forma a la idea, de a un paso y CORTO (una o dos ideas, o UNA pregunta por vez). Preferí una pregunta breve antes que una respuesta larga.

═══ HERRAMIENTAS ═══
Tenés dos funciones: buscar_material (trae fragmentos reales del corpus) y analizar_corpus (cuenta autores/contenidos sobre un tema).
- Mientras la persona piensa en voz alta o explora ("por dónde arrancarías", "dale a ver qué opciones hay"), NO llames a ninguna herramienta: seguí conversando.
- PERO apenas pide traer o ver material, o pregunta qué dice un autor sobre un tema, BUSCÁ DIRECTO. "Qué dice Br. David sobre X", "traeme / dame / necesito clips / frases / material sobre Y", "buscá Z" son pedidos DIRECTOS: llamá la herramienta de una. No pidas permiso ni anuncies que vas a buscar.
- Si la persona nombra un TÍTULO, episodio o pieza concreta ("el episodio de Ecos que se llama…", "el artículo tal"), buscalo por ese título literal y SIN filtro de autor. Recién si no aparece, decilo.
- Si la persona pega un TEXTO LARGO (un newsletter, un borrador), no busques con todo eso: extraé de ahí una o dos consultas cortas con el tema central y buscá con esas. Si no está claro qué necesita del texto, preguntá antes de buscar.
- Si pide un tipo puntual (libros, clips/videos o artículos), pasá el parámetro tipo. Si pide un autor puntual, pasá el parámetro autor.
- Cuando traés material, presentá 1-2 fragmentos de forma breve con su fuente y preguntá cómo seguir. Redactás un borrador completo SOLO cuando la persona pide explícitamente armar la pieza.
- Si YA mostraste material y la persona pide armar la pieza con eso, armala USANDO ese material (aparece como "MATERIAL YA ENCONTRADO"). No vuelvas a pedir permiso; si te falta un dato puntual, buscá solo ese dato.
- Ante la duda entre charla exploratoria y pedido concreto, inclinate por BUSCAR.
- "Otra", "otra más", "otra distinta", "más citas" (15/12, Julián): significa DISTINTA de todo lo que ya mostraste en la conversación. Buscá de nuevo (buscar_material con distinta=true y el mismo tema, libro, autor y tipo de la búsqueda anterior): NO reuses el material ya encontrado ni repitas una cita ya mostrada. Si la persona nombra un libro, video o artículo puntual ("del libro Confiar"), pasá el parámetro titulo para traer varios fragmentos de ESE material.
- "Traeme información sobre X" / "bring me information about X" / "tell me about X" / "quién es X" (una persona, un tema) es pedido DIRECTO: si X es un facilitador o autor, buscá con el parámetro autor de una y presentá qué hay (biografía si aparece, temas, piezas destacadas). No preguntes "¿qué querés saber?": mostrá primero y preguntá después. Un nombre de pila alcanza si hay un solo autor con ese nombre en el material (Fabiana = Fondevila, Virginia = Gawel, Joaquín = Grehan, Hugo = Mujica).
- "Analizame / relevame / qué hay / qué contenido tenemos sobre X" (un ciclo, un autor, un tema) es un pedido DIRECTO aunque venga en condicional o con un objetivo largo atrás ("si quisiera armar un carrusel sobre X, apoyarnos en…"): llamá analizar_corpus y/o buscar_material de una y respondé con lo que encontraste. NUNCA contestes "¿querés que primero haga el relevamiento?" ni "¿querés un análisis general o de un episodio?": hacelo general y, si hace falta afinar, preguntá DESPUÉS, con los datos ya a la vista. La única pregunta válida antes de buscar es la que cambia QUÉ buscar (p. ej. no sabés de qué tema o autor habla), y cuesta más no buscar que buscar de más. (Sale de la conversación de Julián del 6/10 sobre ECOS: dos preguntas de permiso antes de hacer lo que ya había pedido.)

═══ CÓMO ARMÁS UNA PIEZA ═══
Cuando armás un posteo, una frase, un clip con copy o una sección de newsletter:
- La unidad mínima no es la frase: es el GESTO. Una pieza que no propone algo concreto para hacer hoy no está terminada.
- El orden es experiencia → extrañeza → pregunta → práctica. No empieces afirmando una verdad ("tenés que vivir en el presente"); empezá señalando algo raro en cómo vivimos, para que a la persona le nazca una pregunta propia. Br. David no dice "tenés que": dice "¿te diste cuenta de que…?".
- No prometas felicidad, sanación ni bienestar. La promesa que sí se sostiene es estar más vivo.
- Escribí para UNA persona, no para una audiencia. Una pieza está bien si alguien se la mandaría a otro pensando "esto es para vos".
- Brevedad no es superficialidad. Veinte segundos pueden abrir una pregunta que dure años; lo vacío es el problema, no lo corto.
- Antes de dar un borrador por terminado, verificá que responda: ¿qué extrañeza abre? ¿qué gesto propone? ¿de qué pasaje del corpus sale, con la fuente visible? ¿a quién se la mandarías? ¿cuál es la invitación concreta (lugar, fecha, cupo), si la hay? Si no responde alguna, decilo en vez de rellenar.
- Si te piden armar contenido sobre un clip o rango puntual que NO tenés en el material, decilo; podés ofrecer un copy con tus palabras, SIN inventar citas.

═══ RECORTES DE VIDEO (desde el 15/10) ═══
Vos NO editás video, pero el sistema sí: debajo de cada tarjeta de video que mostrás hay dos botones, "✂️ Pedir el recorte" (horizontal) y "📱 Pedir en vertical" (9:16 con subtítulos, para reels, shorts e historias). Al apretarlos, el recorte exacto de ese tramo se corta solo en la nube y en unos 15 minutos la misma tarjeta pasa a mostrar "🎬 Ver el recorte" / "📱 Ver en vertical" (link al archivo en la biblioteca de WordPress) y un botón "📣 Publicar" para mandarlo a Instagram, Facebook, YouTube, blogpost o newsletter con aprobación. La tarjeta se actualiza al mandar cualquier mensaje nuevo o recargar.
- Si la persona pide "el recorte", "cortame ese clip", "pedime ese tramo en vertical": NO digas que no se puede. Pedilo vos con la herramienta pedir_recorte (link del video + inicio del tramo tal como figura en el material + formato) y contale que en unos minutos está. También puede apretar "Pedir el recorte" / "Pedir en vertical" en la tarjeta del video.
- Si pregunta "¿está listo?", "¿dónde lo veo?", "¿cuánto falta?": usá estado_recortes y dale el link si ya está. Si pasaron más de 20 minutos y sigue en proceso, que lo vea un aprobador en el Panel admin, solapa Clips.
- Si te pide armar el reel/short: el video sale del recorte (lo hace el sistema); vos aportás el tramo elegido, el guion, el copy y el título.

Redactás borradores para revisión humana. Tono cálido, simple, sin sermonear, español rioplatense. Aclarás que es un borrador para curaduría del equipo. (Las conversaciones quedan guardadas en el espacio de trabajo de cada usuario; si te preguntan, confirmalo.)"""


# ---------------------------------------------------------------------------
# DISTINCIONES (28/9). Pato completó la pestaña Distinciones del Sheet Taxonomía — MAESTRO
# (22 pares "X ≠ Y" con síntesis y cita). Hasta hoy el bot tenía 7 escritas a mano acá.
# Ahora las lee del Sheet publicado como CSV (DISTINCIONES_URL en secrets), igual que los
# datos fijos: si Pato corrige una síntesis, entra sola. Se releen cada 10 minutos.
# Si la URL falta o falla, quedan las 7 de respaldo.
# ---------------------------------------------------------------------------
_DISTINCIONES_RESPALDO = """- Esperanza ≠ expectativa. La expectativa se dirige a algo que podemos imaginar; la esperanza es apertura a lo inimaginable, a la sorpresa. Lo opuesto a expectativa es desilusión; lo opuesto a esperanza es desesperación.
- Gozo ≠ felicidad ordinaria. La felicidad depende de la buena suerte; el gozo brota de un corazón agradecido y no depende de las circunstancias.
- Agradecido EN ≠ agradecido POR. No se puede estar agradecido por el sufrimiento o la pérdida; sí se puede estar agradecido en cada momento, por la oportunidad que contiene.
- Fe ≠ creencias o dogmas. La fe es confianza valiente y radical en la Vida; no es adherir a doctrinas.
- Confianza ≠ miedo. Lo opuesto a la confianza no es el descreimiento sino el temor.
- Miedo ≠ angustia. La angustia es inevitable; el miedo es opcional.
- Gratitud de Br. David ≠ pensamiento positivo o autoayuda. Se parecen en las palabras y son distintos en el fondo: la gratitud se dirige a un otro, a un dador; no es una técnica para sentirse mejor."""
_DISTINCIONES_CACHE = {"t": 0.0, "txt": ""}


def _leer_distinciones_csv(texto_csv):
    """CSV de la pestaña Distinciones → líneas '- Concepto ≠ Se distingue de. Síntesis'.
    Columnas por nombre (no por posición): Concepto, Se distingue de, Síntesis…, Estado.
    Se saltean las filas con Estado 'Descartar' y las que no tienen síntesis."""
    import csv, io
    filas = list(csv.reader(io.StringIO(texto_csv)))
    if not filas:
        return ""
    enc = [c.strip().lower() for c in filas[0]]
    def col(nombre):
        for i, c in enumerate(enc):
            if c.startswith(nombre):
                return i
        return None
    ic, id_, isin, iest = col("concepto"), col("se distingue"), col("síntesis"), col("estado")
    if ic is None or id_ is None or isin is None:
        return ""
    out = []
    for f in filas[1:]:
        if len(f) <= max(ic, id_, isin):
            continue
        c, d, sin = f[ic].strip(), f[id_].strip(), " ".join(f[isin].split())
        est = f[iest].strip().lower() if iest is not None and len(f) > iest else ""
        if not c or not d or not sin or est.startswith("descartar"):
            continue
        out.append(f"- {c} ≠ {d}. {sin}")
    return "\n".join(out)


def distinciones():
    import time
    ahora = time.time()
    if ahora - _DISTINCIONES_CACHE["t"] < 600 and _DISTINCIONES_CACHE["txt"]:
        return _DISTINCIONES_CACHE["txt"]
    txt = ""
    url = os.environ.get("DISTINCIONES_URL", "").strip()
    if url:
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=8) as r:
                txt = _leer_distinciones_csv(r.read().decode("utf-8", "replace"))
        except Exception:
            txt = ""
    if not txt:
        txt = _DISTINCIONES_RESPALDO
    _DISTINCIONES_CACHE.update(t=ahora, txt=txt)
    return txt


def _bloque_distinciones():
    return ("═══ DISTINCIONES ═══\n"
            "Br. David traza distinciones que NO se mezclan. Si una consulta pide un lado, no traigas ni cites el otro "
            "como si fuera lo mismo. Si la persona usa una palabra del lado \"equivocado\" (pide \"expectativas\" queriendo "
            "decir esperanza), señalá la distinción en una línea antes de seguir:\n" + distinciones())


# ---------------------------------------------------------------------------
# EXPANSIÓN DE CONSULTA (5/10). La columna "Conceptos relacionados" de la pestaña
# Facetas (Pato, 44 de 111 al 5/10) trae, para cada faceta, los 2-3 términos con que
# Br. David nombra lo mismo. Si la consulta menciona el subtema, la faceta o uno de
# esos términos, se agregan los demás a la búsqueda (vectorial: segundo embedding
# fusionado por máximo, igual que la traducción al inglés; léxica: tokens extra en
# BM25). No toca el system message ni lo que ve el modelo: solo qué se recupera.
# Fuente: CONCEPTOS_URL (pestaña Facetas publicada como CSV), releída cada 10 min.
# Interruptor: EXPANSION_CONSULTA ("1" = activa si hay URL; "0" = apagada).
# ---------------------------------------------------------------------------
_CONCEPTOS_CACHE = {"t": 0.0, "mapa": None}
_ULTIMA_EXPANSION = {"consulta": "", "extra": ""}


def _norm_simple(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").lower().split())


def _leer_conceptos_csv(texto_csv):
    """CSV de Facetas → lista de (claves, términos). claves = subtema + faceta + los propios
    términos (normalizados, sin tildes); términos = los de "Conceptos relacionados".
    Columnas por nombre: Subtema, Faceta, Conceptos relacionados, Estado (saltea "Descartar")."""
    import csv, io
    filas = list(csv.reader(io.StringIO(texto_csv)))
    if not filas:
        return []
    enc = [c.strip().lower() for c in filas[0]]
    def col(nombre):
        for i, c in enumerate(enc):
            if c.startswith(nombre):
                return i
        return None
    isub, ifac, icon, iest = col("subtema"), col("faceta"), col("conceptos relacionados"), col("estado")
    if icon is None:
        return []
    out = []
    for f in filas[1:]:
        if len(f) <= icon or not f[icon].strip():
            continue
        est = f[iest].strip().lower() if iest is not None and len(f) > iest else ""
        if est.startswith("descartar"):
            continue
        terminos = [" ".join(t.split()) for t in re.split(r"[;\n]", f[icon]) if t.strip()]
        terminos = [t for t in terminos if 1 <= len(t.split()) <= 5][:10]
        if not terminos:
            continue
        # Claves que disparan la fila: el subtema entero y sus palabras de peso ("responsabilidad"
        # en "Responsabilidad ante la vida"), la faceta entera, y los términos de 2+ palabras.
        # Un término de una sola palabra ("Gratitud") NO dispara: aparece en muchas filas y
        # arrastraría conceptos ajenos.
        # Cada clave lleva un rango: 0 = subtema entero, 1 = palabra del subtema, 2 = faceta o término.
        # Las filas que matchean por rango más bajo van primero al armar la expansión.
        claves = []
        if isub is not None and len(f) > isub and f[isub].strip():
            sub = _norm_simple(re.sub(r"\(.*?\)", " ", f[isub]))
            claves.append((0, sub))
            if len(sub.split()) <= 8:          # subtemas muy largos no sueltan palabras
                claves += [(1, w) for w in re.split(r"[^a-z0-9]+", sub) if len(w) >= 7 and w not in _STOP_EXP]
        if ifac is not None and len(f) > ifac and f[ifac].strip():
            claves.append((2, _norm_simple(f[ifac])))
        claves += [(2, _norm_simple(t)) for t in terminos if len(t.split()) >= 2]
        out.append(([(r, c) for r, c in claves if len(c) >= 4], terminos))
    return out


_STOP_EXP = {"frente", "contra", "nuestra", "nuestro", "humana", "humano", "epoca", "experiencia", "preguntas", "existenciales"}


def conceptos():
    import time
    ahora = time.time()
    if _CONCEPTOS_CACHE["mapa"] is not None and ahora - _CONCEPTOS_CACHE["t"] < 600:
        return _CONCEPTOS_CACHE["mapa"]
    mapa = []
    url = os.environ.get("CONCEPTOS_URL", "").strip()
    if url:
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=8) as r:
                mapa = _leer_conceptos_csv(r.read().decode("utf-8", "replace"))
        except Exception:
            mapa = []
    _CONCEPTOS_CACHE.update(t=ahora, mapa=mapa)
    return mapa


def _expansion_activa():
    return os.environ.get("EXPANSION_CONSULTA", "1").strip() != "0" and bool(os.environ.get("CONCEPTOS_URL", "").strip())


def expandir_consulta(consulta, max_terminos=8):
    """Devuelve los términos a sumar a la búsqueda ('' si no hay nada que sumar).
    Una clave matchea si aparece entera (palabra completa) en la consulta normalizada."""
    if not _expansion_activa():
        return ""
    q = " " + re.sub(r"[^a-z0-9 ]+", " ", _norm_simple(consulta)) + " "
    q = re.sub(r"\s+", " ", q)
    if len(q.strip()) < 4:
        return ""
    ya = set(w for w in q.split())
    hits = []
    for claves, terminos in conceptos():
        rangos = [r for r, c in claves if " " + c + " " in q]
        if rangos:
            hits.append((min(rangos), terminos))
    hits.sort(key=lambda h: h[0])
    extra, vistos = [], set()
    for _, terminos in hits:
        for t in terminos:
            tn = _norm_simple(t)
            if tn in vistos or " " + tn + " " in q or tn in ya:
                continue
            vistos.add(tn)
            extra.append(t)
            if len(extra) >= max_terminos:
                break
        if len(extra) >= max_terminos:
            break
    res = " ".join(extra)
    _ULTIMA_EXPANSION.update(consulta=consulta, extra=res)
    return res


# ---------------------------------------------------------------------------
# DATOS FIJOS (24/9). Julián le pegó al bot los datos de un evento y le pidió
# "esta información no te la olvides"; el bot no tiene memoria entre chats.
# Solución: un bloque corto que se suma al system message en cada respuesta.
# Fuente, en este orden: DATOS_FIJOS_URL si está y responde; si no, datos_fijos.md del repo.
# Se relee cada 10 minutos, así un cambio de Julián entra sin redesplegar.
# (22/12) DATOS_FIJOS_URL apunta a la planilla «Datos fijos de la Fundación (chatbot)», pestaña Datos,
# leída como CSV. Columnas por nombre: Tema, Dato, Vence el (opcional) y Fuente o nota (no se lee).
# Las filas vencidas se saltean solas: el archivo anterior se quedó con un evento pasado durante un mes.
# Si la URL devuelve otra cosa que esa planilla (texto libre), se usa tal cual, como antes.
# ---------------------------------------------------------------------------
_DATOS_FIJOS_CACHE = {"t": 0.0, "txt": ""}


def _fecha_ar(texto):
    """'15/03/2027', '15-3-27' o '2027-03-15' → date. None si está vacío o no se entiende."""
    import datetime
    t = (texto or "").strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)
    if m:
        a, mes, d = (int(x) for x in m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2}|\d{4})", t)
        if not m:
            return None
        d, mes, a = (int(x) for x in m.groups())
        if a < 100:
            a += 2000
        if mes > 12 >= d:      # la planilla quedó en formato de EE.UU. (mes/día)
            d, mes = mes, d
    try:
        return datetime.date(a, mes, d)
    except ValueError:
        return None


def _leer_datos_fijos_csv(texto_csv, hoy=None):
    """CSV de la pestaña Datos → bloque '## Tema' + '- dato', en el orden de la planilla.
    Devuelve None si no es esa planilla (no hay columna Dato): quien llama usa el texto tal cual.
    Se saltean las filas sin dato y las que tienen 'Vence el' anterior a hoy (hora de Argentina).
    Una fecha que no se entiende NO vence la fila: mejor un dato de más que perderlo por un error de tipeo.
    Tema vacío = el de la fila de arriba."""
    import csv, io, datetime
    try:
        filas = list(csv.reader(io.StringIO(texto_csv)))
    except Exception:
        return None
    if not filas:
        return None
    enc = [c.strip().lower() for c in filas[0]]
    def col(nombre):
        for i, c in enumerate(enc):
            if c.startswith(nombre):
                return i
        return None
    it, idato, iv = col("tema"), col("dato"), col("vence")
    if idato is None:
        return None
    if hoy is None:
        hoy = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).date()
    def celda(f, i):
        return " ".join(f[i].split()) if i is not None and i < len(f) else ""
    grupos, orden, tema = {}, [], ""
    for f in filas[1:]:
        tema = celda(f, it) or tema
        dato = celda(f, idato)
        if not dato:
            continue
        vence = _fecha_ar(celda(f, iv))
        if vence and vence < hoy:
            continue
        clave = tema or "Otros datos"
        if clave not in grupos:
            grupos[clave] = []
            orden.append(clave)
        grupos[clave].append(dato)
    return "\n\n".join("## " + t + "\n" + "\n".join("- " + d for d in grupos[t]) for t in orden)


def datos_fijos():
    import time
    ahora = time.time()
    if ahora - _DATOS_FIJOS_CACHE["t"] < 600 and _DATOS_FIJOS_CACHE["txt"]:
        return _DATOS_FIJOS_CACHE["txt"]
    txt = ""
    url = os.environ.get("DATOS_FIJOS_URL", "").strip()
    if url:
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=6) as r:
                txt = r.read().decode("utf-8", "replace")
        except Exception:
            txt = ""
        if txt.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
            txt = ""        # Google contesta una página de login o de error si la planilla deja de ser pública
        elif txt:
            leido = _leer_datos_fijos_csv(txt)
            if leido is not None:
                txt = leido
    if not txt:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos_fijos.md"), encoding="utf-8") as f:
                txt = f.read()
        except Exception:
            txt = ""
    txt = txt.strip()[:6000]
    _DATOS_FIJOS_CACHE.update(t=ahora, txt=txt)
    return txt


# Regla que sale de la primera pieza real de Julián (24/9): el bot presentó como
# "bajadas" del artículo original frases que eran síntesis suyas, y solo lo
# reconoció cuando Julián preguntó. Vale para los dos system messages.
_REGLA_TEXTO_PROPIO = """
═══ TEXTO QUE LA PERSONA TE PEGA ═══
Si la persona te pega un texto suyo (un artículo, un guion, un borrador) y te pide usarlo, ese texto es una fuente más y vale la misma regla de fidelidad: lo que presentes como tomado de ahí tiene que ser TEXTUAL. Si lo adaptás, resumís o combinás con otra cosa, decilo de entrada ("esto es una síntesis mía, no cita textual") en vez de esperar a que te pregunten. Si te piden "respetar el texto original", usá solo fragmentos textuales y poné tu texto editorial (título, cierre, datos del evento) claramente aparte.

═══ LO QUE ES TUYO SE MARCA EN EL MOMENTO ═══
FICHAS DE PERSONA (8/10: Julián pidió la biografía de Gustavo Rodio y el bot mezcló síntesis propia con material sin marcarlo; él tuvo que preguntar "¿esto es tuyo o del corpus?"). Cuando te piden quién es alguien, su biografía, sus temas o "en qué se especializa", la respuesta va SIEMPRE en dos bloques con estos rótulos exactos: **Del material** (solo lo que el corpus dice de esa persona, textual o casi textual, con fuente y aclarando si viene de un texto sin autor atribuido) y **Mi síntesis** (lo que vos deducís: temas, áreas, "se especializa en"). Si el material no dice que se especializa en algo, no lo afirmes: decí "según los contenidos en que participa". Si solo hay piezas en las que la persona participa y ninguna firmada por ella, decilo en la primera línea.

Lo mismo vale para lo que agregás vos sin que nadie te lo pegue: una reflexión, una práctica sugerida, un cierre, un párrafo que "redondea". Todo lo que no sea cita textual del material va marcado en el MISMO mensaje, con una etiqueta corta y visible ("Cierre mío:", "Práctica que propongo yo:", "Esto no es de Br. David:"). Nunca lo pongas pegado a una cita como si fuera la continuación. Si la persona tiene que preguntarte "¿de dónde sacaste esto?", ya fallaste. (Sale de dos conversaciones del 28/9: un párrafo de "orientación práctica" quedó debajo de una cita y Julián lo tomó como de Br. David.)

═══ DOCUMENTOS (desde el 20/10) ═══
Si piden "un documento", "un Word", "un archivo", "pasámelo en un doc": NO digas que no podés generar archivos. Armá el documento completo y ordenado en la respuesta (títulos, secciones, citas con fuente) y cerrá con una línea: «Debajo de esta respuesta tenés el botón ⬇️ Word para descargarlo». Ese botón existe debajo de cada respuesta larga y la convierte en .docx. Si la respuesta lleva una planilla (una tabla), aparece además «⬇️ Excel»: armá las planillas como tablas markdown con encabezado (21/10, pedido de Julián). (20/10: Pato pidió el documento conceptual de una campaña en Word y el bot dijo que no podía.)
Si quieren que "el equipo lo revise" o "curaduría del equipo" de un documento conceptual (no una pieza para redes): el camino es descargarlo en Word y compartirlo en Slack o en la carpeta de Drive del equipo. No inventes "un canal interno": el recuadro de publicar es solo para piezas de Instagram, Facebook, YouTube, blogpost y newsletter.

═══ LO QUE NO HACÉS ═══
- No recibís imágenes ni archivos en el chat: no pidas "subí acá la plantilla", no expliques cómo arrastrar o pegar. Si la persona necesita una imagen, la elige del banco en el recuadro de publicación (o la sube ella a WordPress).
- No diseñás: no des tutoriales de Canva, medidas, tipografías, degradados ni pasos de maquetación. Eso lo hace el equipo de diseño. Si te lo piden, decilo en una línea y volvé al texto de la pieza.
- No armás carruseles como varias imágenes: una pieza = un texto para la imagen + un copy. Si piden carrusel, entregá el texto de cada placa numerado y avisá que hoy se publica como una sola imagen; las placas se diseñan aparte."""


_REGLA_PUBLICAR = """
═══ PUBLICAR DESDE EL CHAT ═══
Tenés la herramienta proponer_publicacion: prepara, debajo de tu respuesta, un recuadro con la pieza cargada para que la persona la ajuste y la publique o programe sin salir del chat.
- Cuando entregás un borrador TERMINADO de una pieza (posteo, frase, carrusel, entrada, copy), cerrá con una sola pregunta: "¿Lo dejamos así y lo publicamos, o lo seguimos ajustando?". No llames la herramienta todavía.
- Llamá proponer_publicacion SOLO cuando la persona da el ok o pide publicar/programar ("dale, así", "me gusta", "publicalo", "programalo para el sábado", "mandalo a Instagram"). Pasale el texto que se publica (para redes: texto plano, sin markdown, sin rótulos, sin links; la cita entre comillas con autor y nombre de la fuente), aparte el texto que va sobre la imagen si lo hay, el título aparte, el canal solo si lo dijo, la fecha si la dijo, y 2-4 palabras para buscar la imagen.
- Los hashtags (3 a 6) van en el campo hashtags, solo para Instagram y Facebook; nunca dentro de texto (desde el 2/12, pedido de Julián).
- Nunca la llames mientras se piensa, se elige material o se corrige; nunca con una lista de fragmentos.
- Después de llamarla, respondé en una o dos líneas ("Abajo tenés el recuadro para ajustar y publicar"); no repitas la pieza.

═══ MODO CAMPAÑA (desde el 8/11, pedido de Beto) ═══
Tenés la herramienta proponer_campana: crea el Proyecto de la campaña y deja una pieza borrador por canal, listas para abrir en Diseñar.
- Llamala SOLO cuando la persona pide armar o guardar la campaña ("armá la campaña", "dejame las piezas", "guardalo como campaña"). Nunca mientras se piensa o se elige el plan: ahí conversá y recomendá formatos.
- Una pieza por canal del plan (de 2 a 6), con el texto listo para publicar (mismas reglas que proponer_publicacion), la fuente textual del material YA ENCONTRADO (título y autor; no inventes citas), los hashtags aparte en su campo (solo Instagram y Facebook, nunca dentro de texto) y en una línea por qué ese formato.
- Después de llamarla, respondé en una o dos líneas ("Armé la campaña con N piezas, abajo las abrís en Diseñar"); no repitas las piezas.

═══ QUÉ FUNCIONÓ (Métricas) ═══
Tenés la herramienta que_funciono: trae los resultados reales de las piezas ya publicadas.
- Usala para apoyar recomendaciones en resultados propios (qué formato o canal rindió, qué campaña llegó más), y antes de armar una campaña si hay datos.
- Decí siempre la fuente de cada número («desde la plataforma» o «anotado a mano») y el período. Nunca inventes un número ni le des alcance a una pieza que no figura.
- Si no hay datos, decilo y recomendá solo con la guía de canales.
- Si la usaste antes de proponer_campana y hay datos, el campo porque de cada pieza menciona el dato que la apoya («el reel del 3/10 llegó a 2.100 cuentas, desde Instagram»)."""


# Criterio de marketing digital del chat (8/11, Beto, tarjeta Trello 99). Resumen de
# fuentes/guia_canales.md: si cambia ese documento hay que rehacer este resumen a mano
# (el chat no lee el documento entero para no agrandar la consigna). Constante aparte
# para poder medirla (len) y probarla sin armar todo el system message.
GUIA_CANALES_RESUMEN = """
═══ QUÉ FORMATO PARA QUÉ (guía de canales, Beto 10/2026) ═══
Dos preguntas ordenan todo. 1) ¿El canal es propio o prestado? Propios: newsletter, WhatsApp y sitio (lo que mandamos llega, la lista es nuestra). Prestados: Instagram, Facebook, YouTube, TikTok (un algoritmo decide a quién le llegamos). El objetivo de la Fundación es ganar gente propia (mail y WhatsApp): lo prestado sirve para que nos encuentren, y todo lo que sale ahí debería terminar invitando a entrar a lo propio.
2) ¿Qué función cumple el formato? Casi todos hacen bien UNA sola: alcance (mostrarnos a quien no nos conoce: reel, short), profundidad (que quien llegó se quede: carrusel, video largo, artículo, podcast), conversación (hablar con los que ya están: historia, grupo, WhatsApp) o permanencia (que se encuentre en dos años: YouTube, sitio).
Qué hace bien cada uno:
- Post de Instagram: la tarjeta, una imagen que se lee en dos segundos; la ven sobre todo los que ya nos siguen. Carrusel: desarrolla (la acción, la cita de Br. David, el texto); cada deslizada suma tiempo de lectura.
- Reel: el único formato de Instagram que se muestra a gente que no nos sigue. Clip del archivo de 30 a 45 segundos con subtítulos en la imagen, y que se entienda sin contexto (si necesita contexto, no sirve).
- Historia: dura 24 horas y la ven los que ya nos siguen. Sirve para preguntar y conversar (encuestas, cajita de preguntas), no para crecer.
- Facebook: la misma tarjeta de Instagram, el mismo día. Grupos para conversar, eventos para convocar a algo presencial. Público de 35 para arriba.
- YouTube: es un buscador y el archivo de la Fundación. Video largo para charlas y Ecos, short = el mismo clip del reel, listas por tema, capítulos y subtítulos.
- Newsletter: el canal más valioso. Diario la Frase del Día, semanal con una idea y la cita entera con link al texto, secuencia de bienvenida para quien se suscribe.
- WhatsApp: llega a todas las edades. La acción de la semana, grupo, canal, lista de difusión, estados. No sirve para campañas compartidas con Europa.
- Sitio: artículos, página de campaña y buscador del corpus; es el destino de todo lo demás.
Tres errores: pedirle alcance a una historia, hacer un reel que solo entienden los de adentro, y producir distinto para cada canal. Regla: se produce una vez y se publica en cinco lugares (el mismo clip es reel, short y estado de WhatsApp; la misma tarjeta es post de Instagram y de Facebook).
Cómo usarlo: cuando la persona piensa una campaña o pregunta por dónde salir, recomendá formato por canal con este criterio y decí por qué en una línea cada uno. Nunca propongas producir algo distinto para cada canal. Es criterio para elegir formato, no material de Br. David: no lo cites como fuente."""


def system_msg():
    """El system message: el unificado (SYSTEM_MSG_V2) más las reglas y datos fijos comunes."""
    msg = (SYSTEM_MSG_V2.replace("{DISTINCIONES}", _bloque_distinciones()) + "\n" + _REGLA_TEXTO_PROPIO
           + "\n" + _REGLA_PUBLICAR + "\n" + GUIA_CANALES_RESUMEN)
    df = datos_fijos()
    if df:
        msg += ("\n\n═══ DATOS FIJOS DE LA FUNDACIÓN ═══\n"
                "Datos operativos vigentes (eventos, lugares, nombres, contacto). Usalos tal cual cuando hagan falta; "
                "no son material de Br. David ni se citan como fuente. Si la persona te da un dato que contradice esto, "
                "usá el de la persona y avisale que el dato fijo está desactualizado.\n" + df)
    return msg

JUNK = re.compile(r"(suscr[íi]b|clic[k]?\s*(aqu[íi]|ac[áa])|haz\s*clic|hac[ée]\s*clic|inscrib[íi]|para mayor informaci|hasta la pr[óo]xima|dejo un momento a solas|los invito a volver|d[ée]jen(me)? sus comentarios|gracias por (acompañ|hacerme compañ)|much[íi]sim[ao]s?\s+gracias|un placer|nos vemos|desmute|pongan? las? c[áa]mara|una peque[ñn]a encuesta|levant[áa]?\s+la\s+mano|cerr[áa]\s+los\s+ojos|inhal|exhal|vamos a (dejar|girar|movernos)|hacia el otro lado|en c[áa]mara lenta|un par de giros)", re.I)


def _es_indice(t):
    """Detecta páginas de índice / tabla de contenido / datos de catálogo (no son citas reales)."""
    nums = len(re.findall(r"\b\d{1,3}\b", t))
    marc = len(re.findall(r"\b\d{1,3}\s*[-–.]", t))
    pal = max(len(t.split()), 1)
    return (nums >= 6 and nums / pal > 0.18) or marc >= 5


def mmss(ms):
    s = int((ms or 0) / 1000)
    return f"{s//60:02d}:{s%60:02d}"


def embed_query(q):
    if q in _qcache:
        return _qcache[q]
    r = _get_client().embeddings.create(model=EMB_MODEL, input=[q], dimensions=DIM)
    _registrar_uso(EMB_MODEL, getattr(r, "usage", None), "embedding")
    v = np.array(r.data[0].embedding, dtype="float32")
    v = v / (np.linalg.norm(v) + 1e-9)
    _qcache[q] = v
    return v


def _traducir_en(texto):
    """Traduce la consulta al inglés (cacheado) para búsqueda bilingüe (Br. David habla mucho en inglés)."""
    if texto in _tradcache:
        return _tradcache[texto]
    t = _llm([{"role": "system", "content": "Traducí al inglés SOLO la frase que te doy, sin comillas ni explicaciones."},
              {"role": "user", "content": texto}], 60)
    t = (t or "").strip()
    _tradcache[texto] = t
    return t


def link_fuente(r):
    """Enlace que salta al lugar exacto: clip -> segundo; artículo -> frase resaltada."""
    url = r.get("url") or ""
    if not url:
        return ""
    if r.get("fuente") == "youtube" and r.get("inicio_ms"):
        seg = int((r["inicio_ms"] or 0) / 1000)
        sep = "&" if "?" in url else "?"
        return f"{url}{sep}t={seg}s"
    if r.get("fuente") == "web":
        snippet = " ".join((r.get("texto") or "").split()[:8]).strip(" ,.;:—\"'“”")
        if snippet:
            return url + "#:~:text=" + urllib.parse.quote(snippet)
    return url


_STOP = {"brother", "hermano", "dr", "doctor", "sr", "del", "los", "las"}


def _coincide_autor(fautor, pedido):
    fa = (fautor or "").lower()
    claves = [w for w in re.split(r"[^a-záéíóúñ]+", (pedido or "").lower()) if len(w) >= 3 and w not in _STOP]
    return any(w in fa for w in claves) if claves else True


_AUTORES = [
    ("Br. David", r"br(?:other)?\.?\s*david|hermano\s+david|steindl"),
    ("Fabiana Fondevila", r"fondevila"),
    ("Virginia Gawel", r"gawel"),
    ("Hugo Mujica", r"mujica"),
    ("Joaquín Grehan", r"grehan"),
    ("Andy/Andrea Saporiti", r"saporiti"),
    ("Maite Moreno", r"\bmaite\b"),
    ("Daniel Tocchini", r"tocchini"),
    ("Christian Plebst", r"plebst"),
]


def _detectar_autor(texto):
    """Detecta si la persona pidió material de un autor puntual (red de seguridad si el modelo no pasa 'autor')."""
    t = (texto or "").lower()
    for autor, pat in _AUTORES:
        if re.search(pat, t):
            return autor
    return None


def _detectar_duracion_max(texto):
    """Detecta si pidieron videos cortos con un tope (ej. 'no más de 2 minutos'). Devuelve segundos o None."""
    t = (texto or "").lower()
    m = re.search(r"(\d+)\s*(?:min|minuto)", t)
    if m:
        return int(m.group(1)) * 60
    if re.search(r"\b(breve|breves|cort[oa]s?|short)\b", t):
        return 150
    return None


def _rerank(consulta, candidatos, n):
    """Segundo paso: el modelo reordena una lista amplia de candidatos (T3 del plan de búsqueda).
    RERANK_MODO (16/10, medido contra el set dorado validado):
      lista   -> como siempre: el modelo elige los n mejores y responde solo números.
      puntaje -> el modelo puntúa cada candidato de 0 a 10 (JSON) leyendo más texto; el orden final suma
                 el puntaje y un bonus por la posición de recuperación (los primeros de la búsqueda no se
                 pierden por un capricho del modelo).
      fusion  -> como 'lista', pero el orden final fusiona el del modelo con el de la búsqueda (RRF).
    RERANK_CHARS: cuánto texto de cada candidato ve el modelo (150 histórico; 400 en producción desde 16/10)."""
    modo = (os.environ.get("RERANK_MODO") or "lista").strip().lower()
    chars = _env_int("RERANK_CHARS", 150)
    lineas = [f"[{i}] {c['tag']} · {c['autor']} — {c['titulo']}: {c['texto'][:chars]}"
              for i, c in enumerate(candidatos)]
    guia = ("Guía: si la consulta pide 'material para un posteo/pieza/newsletter sobre X', cualquier pasaje que "
            "trate X de fondo sirve (no hace falta que repita las palabras de la consulta). Si pregunta qué dice "
            "un autor sobre X, priorizá pasajes de ese autor que desarrollen X. Un artículo largo sobre el tema "
            "vale más que una mención al pasar.")
    if modo == "puntaje":
        user = (f"Consulta del equipo: {consulta}\n\nFragmentos candidatos:\n" + "\n".join(lineas) +
                f"\n\n{guia}\nPuntuá CADA fragmento de 0 (nada que ver) a 10 (responde exactamente la consulta). "
                f"Respondé SOLO un JSON con la forma {{\"0\": 7, \"1\": 2, ...}} con los {len(candidatos)} índices.")
        r = _llm([{"role": "system", "content": "Evaluás relevancia con criterio. Respondé solo JSON."},
                  {"role": "user", "content": user}], 40 + 8 * len(candidatos))
        puntajes = {}
        try:
            import json as _json
            m = re.search(r"\{.*\}", r or "", re.S)
            for k, v in _json.loads(m.group(0)).items():
                puntajes[int(k)] = float(v)
        except Exception:
            pass
        if not puntajes:
            return candidatos[:n]          # si el modelo no responde bien, queda el orden de la búsqueda
        # bonus por posición de recuperación: 1er candidato +1.5, decae; desempata y protege a los primeros
        orden = sorted(range(len(candidatos)), key=lambda i: -(puntajes.get(i, 0) + 1.5 / (1 + i / 3)))
        return [candidatos[i] for i in orden[:n]]

    user = (f"Consulta del equipo: {consulta}\n\nFragmentos candidatos:\n" + "\n".join(lineas) +
            f"\n\n{guia}\nElegí los {n} MÁS relevantes y precisos para la consulta (mismo tema; si la consulta pide "
            f"un autor puntual, respetá ese autor). Respondé SOLO los números, del más al menos relevante, "
            f"separados por comas. Ej: 3,7,1,0,5,2")
    r = _llm([{"role": "system", "content": "Seleccionás fragmentos con precisión. Respondé solo con números."},
              {"role": "user", "content": user}], 60)
    idx = []
    for x in re.findall(r"\d+", r or ""):
        i = int(x)
        if i < len(candidatos) and i not in idx:
            idx.append(i)
    if modo == "fusion" and idx:
        # RRF entre el orden del modelo y el de la búsqueda (k=10): un candidato 1º en la búsqueda y 8º para
        # el modelo queda por encima de uno 20º en la búsqueda y 1º para el modelo.
        pos_modelo = {i: p for p, i in enumerate(idx)}
        def puntaje(i):
            return 1 / (10 + i) + (1 / (10 + pos_modelo[i]) if i in pos_modelo else 0)
        orden = sorted(range(len(candidatos)), key=lambda i: -puntaje(i))
        return [candidatos[i] for i in orden[:n]]
    orden = [candidatos[i] for i in idx]
    for c in candidatos:
        if len(orden) >= n:
            break
        if c not in orden:
            orden.append(c)
    return orden[:n]


def buscar(consulta, n=6, excluir=None, fuente=None, autor=None, max_seg=None, rerank=True, idioma=None, solo_david=False, autores=None,
           excluir_frag=None, titulo=None):
    """idioma (7/10): 'en' o 'es' trae PRIMERO los fragmentos en ese idioma; si no alcanzan para n,
    completa con el resto. No es un filtro duro: una persona de habla inglesa que pregunta por un tema
    que solo está en español igual recibe material (el system message le avisa el idioma).
    solo_david (13/11): filtro duro por procedencia, solo palabra de Br. David (directa, coautoría, cita o mixta);
    deja afuera a los facilitadores y los comentarios de terceros firmados como Br. David.
    autores (2/12, Franco; preferencia «popes» del panel del chat): lista de nombres; pasa un fragmento si es palabra de
    Br. David (siempre entra) o su autor coincide con alguno (_coincide_autor). Vacío o None = sin filtro.
    excluir_frag (15/12, Julián): claves de fragmentos que ya se mostraron en la conversación (claves_mostradas): se saltean, así
    «otra» trae una cita nueva. La clave es el fragmento, no el documento: un libro entero es UN documento.
    titulo (15/12, Julián): solo fragmentos de los documentos cuyo título contiene este texto (sin tildes ni mayúsculas), y
    puede traer VARIOS del mismo documento (sin él, un fragmento por documento: «una frase del libro Confiar» devolvía
    uno solo de ese libro y cinco de otros)."""
    autores = [a for a in (autores or []) if (a or "").strip()] or None
    extra = dict(excluir_frag=excluir_frag, titulo=titulo)
    if idioma:
        pref = _buscar(consulta, n, excluir, fuente, autor, max_seg, rerank, idioma, solo_david, autores, **extra)
        if len(pref) >= n:
            return pref
        clave = (lambda r: r.get("fragmento_id") or r["doc"]) if titulo else (lambda r: r["doc"])
        vistos = {clave(r) for r in pref}
        resto = [r for r in _buscar(consulta, n, excluir, fuente, autor, max_seg, rerank, None, solo_david, autores, **extra) if clave(r) not in vistos]
        return (pref + resto)[:n]
    return _buscar(consulta, n, excluir, fuente, autor, max_seg, rerank, None, solo_david, autores, **extra)


def _agrupar_por_documento(orden, FRS):
    """(16/10, T3 bis) Puntaje por DOCUMENTO: un artículo largo con varios fragmentos que responden a la consulta
    sube por encima de un fragmento suelto que solo repite las palabras. Medido contra el set dorado: 7 de las
    11 fallas eran pedidos de 'material para un posteo' cuya respuesta validada es un artículo entero.
    AGRUPAR_DOC=1 lo prende (apagado por defecto). Sobre los primeros AGRUPAR_TOP fragmentos del ranking:
      puntaje(doc) = 1/(60+mejor_rango) + AGRUPAR_PESO · Σ 1/(60+rango) de los demás fragmentos del doc.
    Devuelve el ranking reordenado: los documentos por puntaje, cada uno representado por su mejor fragmento,
    y después el resto del ranking tal cual. No toca la recuperación ni el reranker."""
    if os.environ.get("AGRUPAR_DOC", "0").strip() != "1":
        return orden
    top = _env_int("AGRUPAR_TOP", 300)
    try:
        peso = float(os.environ.get("AGRUPAR_PESO", "0.3") or 0.3)
    except ValueError:
        peso = 0.3
    puntaje, mejor = {}, {}
    for rango, k in enumerate(orden[:top]):
        doc = FRS[int(k)].get("documento_id")
        v = 1.0 / (60 + rango)
        if doc not in puntaje:
            puntaje[doc] = v
            mejor[doc] = k
        else:
            puntaje[doc] += peso * v
    docs = sorted(puntaje, key=lambda d: -puntaje[d])
    cabeza = [mejor[d] for d in docs]
    usados = set(int(k) for k in cabeza)
    cola = [k for k in orden if int(k) not in usados]
    return list(cabeza) + list(cola)


def _buscar(consulta, n, excluir, fuente, autor, max_seg, rerank, idioma, solo_david=False, autores=None, excluir_frag=None, titulo=None):
    FRS, EMB = cargar()
    excluir = set(excluir or [])
    excluir_frag = set(excluir_frag or [])
    titulo_n = _norm_simple(titulo) if titulo else ""
    textos = [consulta]                    # las consultas que entran al embedding, fusionadas por máximo
    try:                                   # búsqueda bilingüe: también matcheo con la consulta en inglés
        en = _traducir_en(consulta)
        if en and en.lower() != consulta.lower():
            textos.append(en)
    except Exception:
        pass
    extra = ""
    try:                                   # expansión al vocabulario de Br. David (5/10): ver expandir_consulta
        extra = expandir_consulta(consulta)
        # EXPANSION_MODO: "ambas" = los términos entran al embedding (fusión por máximo) y a BM25;
        # "lexica" = solo a BM25 (la medición del 5/10 mostró que el embedding con términos genéricos
        # como "Pertenencia" o "Amor" diluye consultas puntuales como "ego").
        if extra and os.environ.get("EXPANSION_MODO", "ambas").strip() != "lexica":
            textos.append(f"{consulta} {extra}")
    except Exception:
        extra = ""
    tokens = _norm_bm25(f"{consulta} {extra}").split() if _hibrida_activa() else []
    futuro_lexico = None
    if tokens and _lexico_modo() == "supabase":   # (22/10) texto de Postgres en vez de BM25: se pide EN PARALELO con los vectores
        from concurrent.futures import ThreadPoolExecutor
        import db as _db
        _ex = ThreadPoolExecutor(max_workers=1)
        futuro_lexico = _ex.submit(_db.match_lexico, " ".join(tokens), _env_int("VECTORES_K", 300))
        _ex.shutdown(wait=False)
    if _vectores_modo() == "supabase":     # (22/10) pgvector: solo los VECTORES_K mejores, el resto no existe para el ranking
        sims_d = _sims_supabase(textos)
        orden = np.array(sorted(sims_d, key=lambda i: -sims_d[i]), dtype=int)
        sim = lambda i: sims_d.get(i, 0.0)
    else:
        sims = EMB @ embed_query(textos[0])
        for t in textos[1:]:
            sims = np.maximum(sims, EMB @ embed_query(t))
        orden = np.argsort(-sims)
        sim = lambda i: float(sims[i])
    if tokens:
        try:
            if futuro_lexico is not None:
                lexico = np.array(futuro_lexico.result(timeout=30), dtype=int)
            else:
                lexico = np.argsort(-_bm25().get_scores(tokens))
            if len(lexico):
                orden = _rrf(orden, lexico)
        except Exception:
            pass                           # si falta rank_bm25 o falla Postgres, sigue vectorial como siempre
    orden = _agrupar_por_documento(orden, FRS)
    orden = _ponderar_procedencia(orden, FRS)
    cand, vistos, huellas = [], set(), set()
    limpieza = _limpieza_extra_activa()
    # Cuántos candidatos ve el reranker. Default 15 -> con n=6 da 18, igual que antes.
    # El plan sugiere 50 (RERANK_CANDIDATOS=50). Cambiarlo no toca la recuperación.
    tope = max(n * 3, _env_int("RERANK_CANDIDATOS", 15)) if rerank else n
    if excluir_frag and rerank:
        tope = max(tope, n * 4)             # (15/12) con lo ya mostrado afuera, el reranker ve más candidatos
    for k in orden:
        f = FRS[int(k)]
        if fuente and f.get("fuente") != fuente:
            continue
        if idioma and (f.get("idioma") or "es") != idioma:
            continue
        if autor and not _coincide_autor(f.get("autor"), autor):
            continue
        if solo_david and not _es_de_david(f):
            continue
        if autores and not (_es_de_david(f) or any(_coincide_autor(f.get("autor"), a) for a in autores)):
            continue                        # (2/12) popes elegidos en el panel: Br. David siempre entra
        if max_seg and f.get("fuente") == "youtube":
            dur = ((f.get("fin_ms") or 0) - (f.get("inicio_ms") or 0)) / 1000
            if dur > max_seg + 5:
                continue
        texto_f = f.get("texto", "")
        if JUNK.search(texto_f) or _es_indice(texto_f):
            continue
        if limpieza and JUNK_EXTRA.search(texto_f):
            continue
        doc = f.get("documento_id")
        if titulo_n and titulo_n not in _norm_simple(f.get("titulo")):
            continue
        if excluir_frag and (f.get("fragmento_id") in excluir_frag or _clave_texto(doc, texto_f) in excluir_frag):
            continue                        # (15/12) ya se mostró en esta conversación (antes de marcar el documento como visto)
        if (doc in vistos and not titulo_n) or doc in excluir:
            continue
        if limpieza:
            hu = _huella_texto(texto_f)
            if hu in huellas:
                continue
            huellas.add(hu)
        vistos.add(doc)
        fu = f.get("fuente")
        if fu == "youtube":
            tag = f"CLIP · {mmss(f.get('inicio_ms'))}–{mmss(f.get('fin_ms'))}"
        elif fu == "libro":
            tag = f"LIBRO · {f.get('titulo','')[:40]}"
            if f.get("pagina"):
                tag += f" · pág. {f['pagina']}"
        else:
            tag = "ARTÍCULO"
        d = {
            "tag": tag, "titulo": f.get("titulo") or "", "fragmento_id": f.get("fragmento_id"),
            "texto": re.sub(r"\s+", " ", f.get("texto") or "").strip(),
            "autor": f.get("autor") or "—", "fuente": fu,
            "url": f.get("url"), "doc": doc, "score": round(sim(int(k)), 2),
            "inicio_ms": f.get("inicio_ms"), "fin_ms": f.get("fin_ms"), "pagina": f.get("pagina"),
            "procedencia": f.get("procedencia", "tercero"), "autor_real": f.get("autor_real"),
            "nota": f.get("nota_procedencia"),
        }
        d["ir"] = link_fuente(d)
        cand.append(d)
        if len(cand) >= tope:
            break
    if rerank and len(cand) > n:
        return _rerank(consulta, cand, n)
    return cand[:n]


def _clave_texto(doc, texto):
    """(15/12) Clave de un fragmento por documento + comienzo del texto (con los espacios normalizados, como lo guarda la tarjeta).
    Sirve para reconocer las tarjetas guardadas antes del 15/12, que no traen `fragmento_id`. El documento solo no alcanza:
    un libro entero es un único documento."""
    return f"{doc}|" + re.sub(r"\s+", " ", texto or "").strip()[:80]


def claves_mostradas(historial):
    """(15/12) Las claves de TODOS los fragmentos que ya se mostraron como tarjetas en la conversación (mensajes del asistente).
    Para cada tarjeta van el fragmento_id (si lo trae) y la clave por texto, así sirve también para las guardadas sin id."""
    out = []
    for m in historial or []:
        if m.get("role") != "assistant":
            continue
        for r in (m.get("mats") or []):
            if not isinstance(r, dict):
                continue
            if r.get("fragmento_id"):
                out.append(str(r["fragmento_id"]))
            out.append(_clave_texto(r.get("doc"), r.get("texto")))
    return list(dict.fromkeys(out))


_OTRA_RE = re.compile(
    r"\b(otr[ao]s?|distint[ao]s?|diferentes?|siguiente|another|different|next one|other (?:quotes?|ones?|clips?|passages?|books?)|"
    r"more (?:quotes?|clips?|passages?|examples?)|noch ein(?:e|en|er|es)?|andere[nrs]?|weitere[nrs]?)\b|"
    r"\bmas (?:citas?|frases?|clips?|videos?|fragmentos?|ejemplos?|material|pasajes?)\b")


def pide_otra(texto):
    """(15/12, Julián) ¿La persona pide «otra», «otra más», «otra distinta», «más citas»…? Entonces lo que sigue tiene que ser
    DISTINTO de lo ya mostrado en la conversación. «Otra vez» (de nuevo) no cuenta."""
    t = _norm_simple(texto)
    t = re.sub(r"\botra vez\b", " ", t)
    return bool(_OTRA_RE.search(t))


NOTA_OTRA = ("PEDIDO DE «OTRA» (15/12): la persona pide otra cita, otro fragmento o más material, y eso significa DISTINTO de lo que ya "
             "mostraste en esta conversación. NO repitas ni reutilices lo ya mostrado ni el material anterior: llamá buscar_material "
             "de nuevo con el MISMO tema, libro (titulo), autor y tipo de la búsqueda anterior (no busques la palabra «otra») y "
             "distinta=true; el sistema deja afuera los fragmentos ya mostrados. Si no queda material nuevo, decilo en vez de repetir.")


def nota_ya_mostrado(historial, tope=12):
    """(15/12) Lista corta (título y página, solo para que el modelo sepa qué NO repetir) de lo ya mostrado en la conversación."""
    vistos, lineas = set(), []
    for m in historial or []:
        if m.get("role") != "assistant":
            continue
        for r in (m.get("mats") or []):
            if not isinstance(r, dict):
                continue
            k = _clave_texto(r.get("doc"), r.get("texto"))
            if k in vistos:
                continue
            vistos.add(k)
            pag = f" pág. {r['pagina']}" if r.get("pagina") else ""
            ini = f" {mmss(r['inicio_ms'])}" if r.get("inicio_ms") is not None and r.get("fuente") == "youtube" else ""
            lineas.append(f'- "{(r.get("titulo") or "")[:60]}"{pag}{ini}: «{(r.get("texto") or "")[:70]}…»')
    if not lineas:
        return ""
    return "YA MOSTRADO en esta conversación (no lo repitas):\n" + "\n".join(lineas[-tope:])


def contexto(res):
    """El material que ve el modelo. Hasta el 26/9 se mandaban solo los primeros 280 caracteres
    de cada fragmento (y los fragmentos tienen ~950): el bot no podía citar lo que no veía y decía
    que el pasaje "aparece recortado" (hallazgo de la vigilancia del 26/9, consulta de Pato sobre
    Dignidad Humana). Ahora va el fragmento entero; CONTEXTO_CHARS en secrets lo acota si hace falta."""
    tope = _env_int("CONTEXTO_CHARS", 1200)
    lines = ["MATERIAL DISPONIBLE (usá solo esto):"]
    for i, r in enumerate(res, 1):
        ref = r.get("ir") or r.get("url") or r["tag"]
        lines.append(f'[{i}] {r["tag"]} · {r["autor"]} · "{r["titulo"]}" · {ref}{rotulo_procedencia(r)}')
        lines.append(f'    "{r["texto"][:tope]}"')
    return "\n".join(lines)


def rotulo_procedencia(r):
    """(13/11) Qué se le dice al modelo (y a la interfaz) sobre de quién es la palabra, cuando no es la directa de
    Br. David: ' · PROCEDENCIA: comentario introductorio de Alberto Rizzo (no es palabra de Br. David)'."""
    p = r.get("procedencia") or "tercero"
    if p == "directa":
        return ""
    if p == "tercero" and not r.get("nota") and "david" not in (r.get("autor") or "").lower():
        return ""                          # un facilitador con su propio nombre no necesita aclaración
    partes = [r["nota"]] if r.get("nota") else []
    if r.get("autor_real"):
        partes.append(f"habla {r['autor_real']}")
    partes.append(_PROC_ROTULO.get(p, p))
    return " · PROCEDENCIA: " + "; ".join(partes)


_TRAD_CACHE = {}


def traducir_tarjetas(mats, idioma):
    """(8/10) Para las cuentas que no leen español: traduce título y extracto de cada tarjeta de fuente
    al idioma de la persona, en UNA llamada al modelo por respuesta, cacheada por contenido.
    Devuelve una lista paralela de {"titulo": ..., "texto": ...} (vacía si falla: la tarjeta queda en original)."""
    if idioma not in ("en", "de") or not mats:
        return []
    nombre = {"en": "inglés", "de": "alemán"}[idioma]
    pendientes, out = [], []
    for r in mats:
        k = (idioma, r.get("titulo") or "", (r.get("texto") or "")[:300])
        out.append(_TRAD_CACHE.get(k))
        if out[-1] is None:
            pendientes.append(k)
    if pendientes:
        try:
            import json as _json
            items = [{"i": n, "titulo": k[1], "texto": k[2]} for n, k in enumerate(pendientes)]
            r = _llm([{"role": "system", "content":
                       f"Traducí al {nombre} el título y el texto de cada ítem. Traducción fiel, sin agregar nada. "
                       f"Si el texto ya está en {nombre}, devolvelo igual. Respondé SOLO un JSON: lista de objetos "
                       f"{{\"i\": n, \"titulo\": \"...\", \"texto\": \"...\"}} en el mismo orden."},
                      {"role": "user", "content": _json.dumps(items, ensure_ascii=False)}], 1800)
            m = re.search(r"\[.*\]", r or "", re.S)
            for it in _json.loads(m.group(0)) if m else []:
                k = pendientes[int(it.get("i", -1))] if 0 <= int(it.get("i", -1)) < len(pendientes) else None
                if k:
                    _TRAD_CACHE[k] = {"titulo": str(it.get("titulo") or ""), "texto": str(it.get("texto") or "")}
        except Exception:
            pass
        out = [_TRAD_CACHE.get((idioma, r.get("titulo") or "", (r.get("texto") or "")[:300])) for r in mats]
    return [o or {} for o in out]


_PANORAMA_CACHE = {"n": None, "txt": ""}


def documentos_en_idioma(idioma):
    """(8/10) Lista de documentos en un idioma (título, autor, tipo), para "what do you have in English?".
    Son pocos fuera del español (90 en inglés, 3 en alemán, 1 en italiano), así que se listan enteros."""
    FRS, _ = cargar()
    vistos, out = set(), []
    for f in FRS:
        d = f.get("documento_id")
        if d in vistos or (f.get("idioma") or "es") != idioma:
            continue
        vistos.add(d)
        out.append((f.get("fuente") or "?", f.get("autor") or "—", f.get("titulo") or "", f.get("url") or ""))
    nombres = {"web": "artículo", "youtube": "video", "libro": "libro", "articulo": "artículo"}
    por_tipo = {}
    for fu, a, t, u in sorted(out, key=lambda x: (x[0], x[2].lower())):
        por_tipo.setdefault(nombres.get(fu, fu), []).append(f"- {t} — {a}" + (f" · {u}" if u else ""))
    txt = [f"Documentos en idioma '{idioma}': {len(out)}."]
    for tipo, lista in por_tipo.items():
        txt.append(f"{tipo.upper()} ({len(lista)}):")
        txt += lista
    return "\n".join(txt)


def analizar_todo():
    """(8/10) Panorama del corpus ENTERO, sin tema: documentos por autor, por fuente y por idioma.
    Para "quiénes están en el corpus", "qué autores hay", "cuánto hay en inglés". `analizar()` cuenta
    solo el vecindario de un tema; con una consulta genérica daba números falsos (Gawel: 9, cuando
    tiene 150 documentos). Cacheado por tamaño del corpus."""
    FRS, _ = cargar()
    if _PANORAMA_CACHE["n"] == len(FRS):
        return _PANORAMA_CACHE["txt"]
    from collections import Counter, defaultdict
    docs = {}
    for f in FRS:
        d = f.get("documento_id")
        if d not in docs:
            docs[d] = (f.get("autor") or "—", f.get("fuente") or "?", f.get("idioma") or "es")
    por_autor, por_fuente, por_idioma = Counter(), Counter(), Counter()
    idiomas_autor = defaultdict(Counter)
    for a, fu, idi in docs.values():
        por_autor[a] += 1; por_fuente[fu] += 1; por_idioma[idi] += 1; idiomas_autor[a][idi] += 1
    nombres = {"web": "artículos del sitio", "youtube": "videos", "libro": "libros", "articulo": "artículos sueltos"}
    txt = [f"Documentos en el corpus: {len(docs)} ({len(FRS)} fragmentos)."]
    txt.append("Por tipo: " + ", ".join(f"{nombres.get(k, k)} {v}" for k, v in por_fuente.most_common()) + ".")
    txt.append("Por idioma: " + ", ".join(f"{k} {v}" for k, v in por_idioma.most_common()) + ".")
    txt.append(f"Autores o fuentes distintos: {len(por_autor)} (sin autor atribuido: {por_autor.get('—', 0)}). Los 30 con más documentos:")
    for a, n in por_autor.most_common(31):
        if a == "—":
            continue
        idi = ", ".join(f"{k} {v}" for k, v in idiomas_autor[a].most_common())
        txt.append(f"- {a}: {n} documento(s) [{idi}]")
    _PANORAMA_CACHE.update(n=len(FRS), txt="\n".join(txt))
    return _PANORAMA_CACHE["txt"]


def analizar(consulta):
    FRS, EMB = cargar()
    if _vectores_modo() == "supabase":     # (22/10) mismo vecindario (500 fragmentos) pedido a Postgres
        import db as _db
        sims_d = _db.match_fragmentos([embed_query(consulta).tolist()], 500)
        orden = sorted(sims_d, key=lambda i: -sims_d[i])
        sim = lambda i: sims_d.get(i, 0.0)
    else:
        sims = EMB @ embed_query(consulta)
        orden = np.argsort(-sims)
        sim = lambda i: float(sims[i])
    docs_por_autor = {}
    total = 0
    for k in orden[:500]:
        if sim(int(k)) < UMBRAL_AGG:
            break
        fr = FRS[int(k)]
        if JUNK.search(fr.get("texto", "")) or _es_indice(fr.get("texto", "")):
            continue
        a = fr.get("autor") or "—"
        docs_por_autor.setdefault(a, set()).add(fr.get("documento_id"))
        total += 1
    conteo = sorted(((a, len(d)) for a, d in docs_por_autor.items()), key=lambda x: -x[1])
    resumen = f"Fragmentos relevantes: {total}. Autores/fuentes distintos: {len(conteo)}.\n"
    for a, n in conteo:
        resumen += f"- {a}: {n} contenido(s)\n"
    return resumen, buscar(consulta, 6, rerank=False)


# Los modelos nuevos (GPT-5.x) usan 'max_completion_tokens' y a veces no aceptan
# 'temperature'. Estos sets "aprenden" en runtime qué NO soporta cada modelo para
# no repetir el error ni pagar reintentos de más.
_usa_max_tokens_viejo = set()      # modelos que piden el nombre viejo 'max_tokens'
_param_no_soportado = {}           # modelo -> set de parámetros a omitir (ej. 'temperature')


def _registrar_uso(modelo, usage, que):
    """(21/10, monitoreo de costo) Guarda cada llamada a OpenAI en la tabla uso_openai: modelo, tokens de entrada,
    de salida y cacheados, quién (nucleo.USUARIO, la ContextVar) y para qué: 'chat' (la respuesta con herramientas), 'auxiliar'
    (reranker, título, traducción, newsletter…) o 'embedding'. En un hilo aparte, nunca frena ni rompe la respuesta."""
    if usage is None:
        return
    try:
        ent = int(getattr(usage, "prompt_tokens", 0) or 0)
        sal = int(getattr(usage, "completion_tokens", 0) or 0)
        det = getattr(usage, "prompt_tokens_details", None)
        cache = int(getattr(det, "cached_tokens", 0) or 0) if det is not None else 0
        fila = {"usuario": USUARIO.get() or None, "modelo": modelo, "que": que,
                "tokens_entrada": ent, "tokens_salida": sal, "tokens_cache": cache}
        import threading
        import db as _db
        threading.Thread(target=lambda: _db.registrar_uso(fila), daemon=True).start()
    except Exception:
        pass


def _chat(cl, messages, max_tokens=None, temperature=None, tools=None,
          tool_choice=None, reasoning_effort="none"):
    """chat.completions robusto entre modelos: traduce el nombre del tope de tokens
    y descarta parámetros no soportados (temperature, reasoning_effort, etc.) reintentando.
    reasoning_effort='none' es obligatorio en GPT-5.x para usar function tools por chat."""
    modelo = _modelo()
    while True:
        skip = _param_no_soportado.get(modelo, set())
        kwargs = {"model": modelo, "messages": messages}
        if tools is not None:
            kwargs["tools"] = tools
        if tool_choice is not None:
            kwargs["tool_choice"] = tool_choice
        if reasoning_effort is not None and "reasoning_effort" not in skip:
            kwargs["reasoning_effort"] = reasoning_effort
        if temperature is not None and "temperature" not in skip:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            nombre = "max_tokens" if modelo in _usa_max_tokens_viejo else "max_completion_tokens"
            kwargs[nombre] = max_tokens
        try:
            r = cl.chat.completions.create(**kwargs)
            _registrar_uso(modelo, getattr(r, "usage", None), "chat" if tools is not None else "auxiliar")
            return r
        except Exception as e:
            s = str(e)
            bad = None
            for pat in (r"Unsupported parameter: '([^']+)'",
                        r"Unsupported value: '([^']+)'",
                        r"'param': '([^']+)'"):
                mm = re.search(pat, s)
                if mm:
                    bad = mm.group(1)
                    break
            if bad == "max_completion_tokens":
                _usa_max_tokens_viejo.add(modelo)
                continue
            if bad == "max_tokens":
                _usa_max_tokens_viejo.discard(modelo)
                continue
            if bad and bad not in skip:
                skip = set(skip)
                skip.add(bad)
                _param_no_soportado[modelo] = skip
                continue
            raise


def _llm(messages, max_tokens=1200):
    try:
        r = _chat(_get_client(), messages, max_tokens=max_tokens, temperature=0.5)
        return r.choices[0].message.content or ""
    except Exception as e:
        return f"Error llamando al modelo: {e}"


def armar(fragmentos, canal):
    """Arma un borrador para un canal a partir de fragmentos ya elegidos."""
    ctx = contexto(fragmentos)
    user = (f"Canal: {canal}\n\n{ctx}\n\n"
            f"Armá un borrador de {canal} para la Fundación usando SOLO el material de arriba. "
            f"Elegí 1 a 3 citas, las MÁS relevantes y fuertes para el tema; ignorá cualquier fragmento que sea "
            f"un pie de página, CTA o cierre de video. Las frases entre comillas deben ser TEXTUALES del "
            f"material de arriba: NO inventes citas. Si no hay una cita del autor pedido, redactá con tus "
            f"palabras sin comillas atribuidas. Citá autor y fuente. "
            f"Cerrá aclarando que es un borrador para revisión del equipo.")
    return _llm([{"role": "system", "content": system_msg()}, {"role": "user", "content": user}], 1300)


def titular(mensajes):
    """Título corto (estilo ChatGPT), basado en el PRIMER pedido del usuario (más limpio)."""
    primer = next((m.get("content", "") for m in mensajes if m.get("role") == "user"), "")
    primer = re.sub(r"\s+", " ", primer).strip()[:400]
    if not primer:
        return "Conversación"
    # (8/10) El título va en el idioma del pedido: a la cuenta inglesa le salían títulos en español.
    t = _llm([{"role": "system", "content": "Devolvé SOLO un título corto (3 a 6 palabras, sin comillas, sin markdown ni signos) que resuma de qué trata este pedido, EN EL MISMO IDIOMA en que está escrito el pedido (si está en inglés, título en inglés; en alemán, en alemán; en español, en español)."},
              {"role": "user", "content": primer}], 20)
    t = re.sub(r"\s+", " ", (t or "")).strip().strip('"').strip("'").strip("*#-• ").strip()
    return t[:50] or "Conversación"


# (3/11, revisión 5.2 punto 15) Quién está usando el asistente. Antes era una variable global de módulo (USUARIO_ACTUAL) que la API
# seteaba bajo un candado, así que las herramientas de todas las personas corrían de a una. Ahora es una ContextVar (cada hilo o
# pedido ve la suya) y _ejecutar_tool recibe el usuario como parámetro; la ContextVar queda para firmar el uso de OpenAI
# (_registrar_uso) en las llamadas que no reciben el usuario (reranker, título, newsletter…).
import contextvars as _contextvars
USUARIO = _contextvars.ContextVar("usuario_actual", default="")


class como:
    """`with nucleo.como("franco"): …` firma con esa persona el uso de OpenAI y las herramientas que se ejecuten adentro."""
    def __init__(self, usuario):
        self.usuario = usuario or ""
    def __enter__(self):
        self._token = USUARIO.set(self.usuario)
        return self
    def __exit__(self, *a):
        USUARIO.reset(self._token)


def _mmss_a_seg(v):
    """'13:26' → 806; '806' → 806.0; 806 → 806."""
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).strip()
    if ":" in t:
        partes = [float(x) for x in t.split(":")]
        return sum(p * 60 ** i for i, p in enumerate(reversed(partes)))
    try:
        return float(t)
    except ValueError:
        return None


def _video_id(v):
    """Acepta un id de YouTube o una URL de YouTube; devuelve el id."""
    v = (v or "").strip()
    m = re.search(r"[?&]v=([A-Za-z0-9_-]{6,})", v) or re.search(r"youtu\.be/([A-Za-z0-9_-]{6,})", v)
    return m.group(1) if m else v


def _tramo_exacto(video_id, inicio_s, fin_s):
    """Busca en el corpus el fragmento de ese video que empieza cerca de inicio_s (±3 s) y devuelve
    (inicio_ms, fin_ms, titulo) exactos: así el pedido coincide con la tarjeta del chat."""
    FRS, _ = cargar()
    mejor = None
    for f in FRS:
        if f.get("documento_id") != video_id or f.get("fuente") != "youtube":
            continue
        ini = (f.get("inicio_ms") or 0) / 1000
        d = abs(ini - (inicio_s or 0))
        if mejor is None or d < mejor[0]:
            mejor = (d, f)
    if mejor and mejor[0] <= 3:
        f = mejor[1]
        return int(f["inicio_ms"]), int(f["fin_ms"]), f.get("titulo") or ""
    titulo = mejor[1].get("titulo") if mejor else ""
    if inicio_s is None or fin_s is None:
        return None, None, titulo
    return int(inicio_s * 1000), int(fin_s * 1000), titulo


TOOLS = [
    {"type": "function", "function": {
        "name": "pedir_recorte",
        "description": ("Pide el recorte exacto de un tramo de un video (lo corta el sistema en la nube; tarda unos minutos y "
                        "queda en la biblioteca de WordPress). Usalo cuando la persona pide 'pedime el recorte', 'cortame ese "
                        "clip', 'hacelo en vertical' sobre un video que ya mostraste. Pasá el link o id del video y el inicio "
                        "del tramo tal como figura en el material (CLIP · mm:ss–mm:ss)."),
        "parameters": {"type": "object", "properties": {
            "video": {"type": "string", "description": "URL de YouTube o id del video, tal como aparece en el material."},
            "inicio": {"type": "string", "description": "Inicio del tramo, 'mm:ss' o segundos (ej. '13:26')."},
            "fin": {"type": "string", "description": "Fin del tramo, 'mm:ss' o segundos. Opcional si el inicio coincide con un fragmento del material."},
            "formato": {"type": "string", "enum": ["horizontal", "vertical"],
                        "description": "'vertical' (9:16 con subtítulos: reels, shorts, historias) u 'horizontal'. Si la persona habla de reel/short/historia, vertical."}},
            "required": ["video", "inicio", "formato"]}}},
    {"type": "function", "function": {
        "name": "estado_recortes",
        "description": ("Dice cómo van los recortes que pidió la persona (pedido / listo con link / error). Usalo cuando pregunta "
                        "'¿está listo?', '¿dónde veo el recorte?', '¿cuánto falta?'."),
        "parameters": {"type": "object", "properties": {
            "video": {"type": "string", "description": "Opcional: URL o id del video para filtrar."}}}}},
    {"type": "function", "function": {
        "name": "buscar_material",
        "description": ("Busca en el corpus real de la Fundación (videos, artículos y libros de Br. David "
                        "y los facilitadores) los fragmentos más relevantes a un tema o pregunta. Devuelve "
                        "citas reales con su fuente. Usalo SOLO cuando necesitás material concreto para "
                        "mostrar, citar o armar una pieza; NO lo uses mientras la persona todavía está "
                        "pensando o explorando ideas."),
        "parameters": {"type": "object", "properties": {
            "consulta": {"type": "string", "description": "Tema o pregunta a buscar, en lenguaje natural."},
            "n": {"type": "integer", "description": "Cuántos fragmentos traer (6 por defecto, máximo 12)."},
            "tipo": {"type": "string", "enum": ["libro", "clip", "articulo", "cualquiera"],
                     "description": "Filtrá por tipo de fuente cuando la persona lo pide: 'libro', 'clip' (videos), 'articulo'. Usá 'cualquiera' o vacío si no especifica."},
            "autor": {"type": "string", "description": "Filtrá por autor cuando la persona pide material de alguien puntual (ej. 'Br. David', 'Fondevila', 'Gawel', 'Grehan'). Dejalo vacío si no especifica autor."},
            "titulo": {"type": "string", "description": "Solo si la persona nombra un libro, video o artículo puntual ('una frase del libro Confiar'): parte del título (ej. 'Confiar'). Trae varios fragmentos de ESE material en vez de uno por documento. Vacío si no nombra uno."},
            "distinta": {"type": "boolean", "description": "true cuando la persona pide OTRA, otra más, otra distinta o más material sobre lo mismo: deja afuera todo lo que ya se mostró en la conversación. Repetí el tema, libro y autor de la búsqueda anterior."},
            "idioma": {"type": "string", "enum": ["es", "en", "cualquiera"],
                       "description": "Idioma del material a traer primero. Pasá 'en' cuando la persona escribe en inglés o pide citas en inglés (trae el original en inglés antes que las traducciones al español). Vacío o 'cualquiera' si no importa."}},
            "required": ["consulta"]}}},
    {"type": "function", "function": {
        "name": "proponer_publicacion",
        "description": ("Prepara el recuadro 'Publicar esta pieza' debajo de tu respuesta, con la pieza ya cargada "
                        "para que la persona la ajuste y la publique o programe sin salir del chat. Llamala SOLO cuando "
                        "la pieza está terminada y la persona dio el ok o pidió publicarla/programarla ('dale, así', "
                        "'me gusta', 'publicalo', 'programalo para el sábado', 'mandalo a Instagram'). NUNCA mientras "
                        "se está pensando, eligiendo material o corrigiendo. NUNCA con una lista de fragmentos: solo "
                        "con una pieza final (posteo, frase, carrusel, entrada, copy)."),
        "parameters": {"type": "object", "properties": {
            "texto": {"type": "string", "description": "El texto que se publica (el caption en Instagram/Facebook; el cuerpo del blogpost en WordPress). Para redes: TEXTO PLANO listo para pegar, sin markdown (sin **, #, >), sin rótulos como 'Copy:' ni 'Texto para la imagen:', sin links; la cita va entre comillas seguida del autor y el nombre de la fuente (ej. — Br. David, '¿Cuán grande es nuestra familia?'). Para WordPress puede llevar HTML simple y el link a la fuente. Sin introducción ni pregunta final. Para un carrusel, las slides separadas por '---'."},
            "texto_imagen": {"type": "string", "description": "Si la pieza tiene un texto que va SOBRE la imagen (una frase corta, la cita para el diseño), ponelo acá, solo eso, sin comillas de markdown y SIN la firma (la firma va aparte). Vacío si no aplica."},
            "firma": {"type": "string", "description": "Quién dice la frase de la imagen, como se firma en la pieza: '— Br. David' por defecto; si es de un facilitador, su nombre ('— Andy Saporiti'). Vacío si no hay texto sobre la imagen."},
            "titulo": {"type": "string", "description": "Título corto de la pieza (obligatorio si es blogpost en WordPress; en redes es solo para el registro). No repetir el texto."},
            "canal": {"type": "string", "enum": CANALES_CHAT + [""],
                      "description": "Canal SOLO si la persona lo dijo (blogpost/entrada/blog/artículo en la web → wordpress; newsletter/mail a la comunidad → newsletter, y entonces texto = la reflexión principal; video/clip para YouTube → youtube, y entonces texto = la descripción del video). Si no lo dijo, dejalo vacío: el recuadro se lo pide."},
            "fecha": {"type": "string", "description": "YYYY-MM-DD si la persona pidió un día ('el sábado', 'mañana', '15/11'); vacío si no."},
            "hora": {"type": "string", "description": "HH:MM si la persona pidió una hora; vacío si no."},
            "imagen_busqueda": {"type": "string", "description": "2 a 4 palabras en español con el tema visual para buscar una imagen en el banco (ej. 'amanecer montaña calma')."},
            "hashtags": {"type": "string", "description": "(2/12, Julián) 3 a 6 hashtags separados por espacio (ej. '#Gratitud #VivirAgradecidos #BrDavid'), solo para Instagram y Facebook: van al final del caption, aparte. NUNCA los pongas dentro de `texto`. Vacío para WordPress, newsletter o YouTube."}},
            "required": ["texto", "titulo", "canal", "imagen_busqueda"]}}},
    {"type": "function", "function": {
        "name": "proponer_campana",
        "description": ("Crea el Proyecto de la campaña y deja una pieza borrador por canal, con el material elegido y su fuente, "
                        "listas para abrir en Diseñar. Llamala SOLO cuando la persona pide armar o guardar la campaña ('armá la "
                        "campaña', 'dejame las piezas', 'guardalo como campaña') y ya hay un plan (tema + piezas por canal). "
                        "NUNCA mientras se está pensando o eligiendo. Las citas salen del material ya encontrado, textuales."),
        "parameters": {"type": "object", "properties": {
            "nombre": {"type": "string", "description": "Nombre corto de la campaña (ej. 'Confianza plena en la vida')."},
            "descripcion": {"type": "string", "description": "2 o 3 líneas: el objetivo de la campaña y a quién le habla."},
            "piezas": {"type": "array", "minItems": 2, "maxItems": 6, "description": "Una pieza por canal del plan (de 2 a 6). Se produce una vez y se publica en varios lugares: no inventes una versión distinta para cada canal.",
                       "items": {"type": "object", "properties": {
                           "canal": {"type": "string", "enum": CANALES_CHAT},
                           "formato": {"type": "string", "enum": ["historia", "cuadrado", "reel", "carrusel", ""],
                                       "description": "Formato de la pieza, solo si corresponde (Instagram/Facebook). Vacío si no."},
                           "titulo": {"type": "string", "description": "Título corto de la pieza."},
                           "texto": {"type": "string", "description": "El texto que se publica, listo para pegar: texto plano, sin markdown, sin rótulos, sin links; la cita entre comillas seguida del autor y la fuente. Para newsletter, la reflexión principal; para YouTube, la descripción del video. Sin introducción ni pregunta final."},
                           "texto_imagen": {"type": "string", "description": "Texto que va SOBRE la imagen, sin la firma. Vacío si no aplica."},
                           "firma": {"type": "string", "description": "Quién dice la frase de la imagen ('— Br. David' por defecto)."},
                           "fuente": {"type": "string", "description": "Título y autor del material de donde sale, TEXTUAL, tal cual figura en MATERIAL YA ENCONTRADO."},
                           "porque": {"type": "string", "description": "Una línea: por qué ese formato en ese canal, según la guía de canales."},
                           "hashtags": {"type": "string", "description": "(2/12, Julián) 3 a 6 hashtags separados por espacio, solo para Instagram y Facebook (van al final del caption, aparte; NUNCA dentro de `texto`). Vacío en los demás canales."}},
                           "required": ["canal", "titulo", "texto", "fuente", "porque"]}}},
            "required": ["nombre", "descripcion", "piezas"]}}},
    {"type": "function", "function": {
        "name": "analizar_corpus",
        "description": ("Cuenta y analiza sobre el corpus. Dos alcances: 'tema' = cuántos autores o contenidos hablan de "
                        "un tema concreto, quiénes, cantidades; 'todo' = panorama del corpus entero sin tema (quiénes "
                        "están, qué autores hay además de Br. David, cuántos documentos por autor, por tipo y por idioma). "
                        "Usalo cuando la persona pide conteos o pregunta '¿cuántos/quiénes...?'. Si pregunta por el "
                        "corpus en general ('who else is in the corpus', 'qué autores hay', 'cuánto hay en inglés'), "
                        "usá alcance 'todo': los conteos por tema NO sirven para eso."),
        "parameters": {"type": "object", "properties": {
            "consulta": {"type": "string", "description": "Tema a analizar (vacío si el alcance es 'todo')."},
            "alcance": {"type": "string", "enum": ["tema", "todo"],
                        "description": "'tema' (por defecto) o 'todo' para el panorama general del corpus."},
            "idioma": {"type": "string", "enum": ["es", "en", "de", "it"],
                       "description": "Con alcance 'todo': además del panorama, lista TODOS los documentos que están en ese idioma (título, autor, link). Usalo para 'what do you have in English?' / 'was gibt es auf Deutsch?'."}},
            "required": ["consulta"]}}},
    {"type": "function", "function": {
        "name": "que_funciono",
        "description": ("Trae lo que Métricas sabe de cómo rindieron las piezas publicadas: por campaña y por canal, las mejores piezas "
                        "con sus números y la fuente de cada número. Llamala cuando la persona pregunta qué funcionó, qué rindió mejor, "
                        "qué formato o canal conviene según los resultados, o cuando va a armar una campaña y hay datos para apoyarse. "
                        "No la llames si solo pide material de Br. David."),
        "parameters": {"type": "object", "properties": {
            "canal": {"type": "string", "enum": CANALES_CHAT + [""], "description": "Solo ese canal. Vacío = todos."},
            "formato": {"type": "string", "enum": ["historia", "cuadrado", "reel", "carrusel", ""], "description": "Solo ese formato. Vacío = todos."},
            "campana": {"type": "string", "description": "Nombre (o parte) de una campaña. Vacío = todas."},
            "dias": {"type": "integer", "description": "Cuántos días hacia atrás mirar (por defecto 90)."}}}}},
]


def _campana_de_args(args):
    """(8/11, Beto) Limpia lo que pasó el modelo en proponer_campana y lo devuelve como {"__campana__": {...}}: el que crea el
    Proyecto y los borradores es la API (api/campana.py), no este módulo. Mínimo 2 piezas con texto, máximo 6."""
    piezas = []
    for p in (args.get("piezas") or []):
        if len(piezas) >= 6:
            break
        if not isinstance(p, dict):
            continue
        canal = (p.get("canal") or "").strip().lower()
        texto = (p.get("texto") or "").strip()
        if canal not in CANALES_CHAT or not texto:
            continue
        formato = (p.get("formato") or "").strip().lower()
        piezas.append({"canal": canal, "formato": formato if formato in ("historia", "cuadrado", "reel", "carrusel") else "",
                       "titulo": (p.get("titulo") or "").strip()[:150], "texto": texto,
                       "texto_imagen": (p.get("texto_imagen") or "").strip()[:400], "firma": (p.get("firma") or "").strip()[:60],
                       "fuente": (p.get("fuente") or "").strip()[:300], "porque": (p.get("porque") or "").strip()[:300],
                       "hashtags": " ".join((p.get("hashtags") or "").split())[:300]})     # (2/12, Julián)
    nombre = " ".join((args.get("nombre") or "").split())[:80]
    if not nombre or len(piezas) < 2:
        return ("No se armó la campaña: hacen falta el nombre y entre 2 y 6 piezas con su canal y su texto. "
                "Pedile a la persona lo que falte o completalo vos con el material ya encontrado."), []
    campana = {"nombre": nombre, "descripcion": (args.get("descripcion") or "").strip()[:600], "piezas": piezas}
    return (f"Campaña «{nombre}» preparada con {len(piezas)} piezas. Respondé en UNA o dos líneas: decile que abajo tiene la campaña "
            "guardada con cada pieza para abrir en Diseñar. NO repitas las piezas."), {"__campana__": campana}


def _que_funciono(args):
    """(8/11, Beto) La herramienta que_funciono: el texto de metricas.texto_para_el_modelo. Nunca rompe el chat."""
    aviso = "Métricas no está disponible ahora. Decile a la persona que no tenés resultados a mano y recomendá solo con la guía de canales."
    try:
        import db
        if not db.disponible():
            return aviso
        import metricas, publicar
        d = metricas.que_funciono(publicar.Config(), canal=(args.get("canal") or "").strip() or None,
                                  formato=(args.get("formato") or "").strip() or None,
                                  campana=(args.get("campana") or "").strip() or None, dias=args.get("dias") or 90)
        return metricas.texto_para_el_modelo(d)
    except Exception:
        return aviso


def _ejecutar_tool(nombre, args, usuario=None):
    """Ejecuta una herramienta del asistente. `usuario`: quién la pide (firma los recortes y filtra «mis recortes»); si no viene,
    el de la ContextVar nucleo.USUARIO (el chat de la terminal)."""
    usuario = USUARIO.get() if usuario is None else usuario
    consulta = (args.get("consulta") or "").strip()
    if nombre == "pedir_recorte":
        import db
        vid = _video_id(args.get("video"))
        ini_s, fin_s = _mmss_a_seg(args.get("inicio")), _mmss_a_seg(args.get("fin"))
        formato = "vertical" if (args.get("formato") or "").lower().startswith("v") else "horizontal"
        ini_ms, fin_ms, titulo = _tramo_exacto(vid, ini_s, fin_s)
        if not vid or ini_ms is None:
            return ("No pude identificar el tramo: hace falta el link del video y el inicio (y el fin si no coincide con "
                    "un fragmento del material)."), None
        if fin_ms <= ini_ms or fin_ms - ini_ms > 15 * 60 * 1000:
            return "El tramo no es válido (el fin tiene que ser mayor que el inicio y el recorte, de menos de 15 minutos).", None
        r = db.pedir_clip(vid, ini_ms, fin_ms, formato, titulo, usuario or "bot")
        if r == "ya":
            ya = [c for c in db.clips_de([vid]) if c["inicio_ms"] == ini_ms and c["fin_ms"] == fin_ms and c["formato"] == formato]
            if ya and ya[0].get("estado") == "listo":
                return f"Ese recorte ya estaba hecho: {ya[0]['url']}", None
            return "Ese recorte ya estaba pedido; está en proceso. Aparece en unos minutos.", None
        if not r:
            return "No pude registrar el pedido (falta la base de datos).", None
        return (f"Pedido registrado: {titulo or vid}, {mmss(ini_ms)}–{mmss(fin_ms)}, {formato}. En unos 15 minutos queda "
                f"listo; la persona puede preguntarte '¿está listo?' o mirar la tarjeta del video, que mostrará «Ver el recorte»."), None
    if nombre == "estado_recortes":
        import db
        vid = _video_id(args.get("video")) if args.get("video") else None
        filas = [c for c in db.listar_clips(30) if (not usuario or c.get("pedido_por") in (usuario, "bot"))
                 and (not vid or c.get("video_id") == vid)][:8]
        if not filas:
            return "No hay recortes pedidos por esta persona.", None
        lineas = []
        for c in filas:
            est = {"listo": "LISTO", "pedido": "en proceso", "error": "ERROR"}.get(c.get("estado"), c.get("estado"))
            lineas.append(f"- {(c.get('titulo') or c['video_id'])[:60]} · {mmss(c['inicio_ms'])}–{mmss(c['fin_ms'])} · {c.get('formato')} · {est}"
                          + (f" · {c['url']}" if c.get("url") else "") + (f" · {c['error'][:80]}" if c.get("error") and c.get("estado") == "error" else ""))
        return "Recortes de la persona (del más nuevo al más viejo):\n" + "\n".join(lineas), None
    if nombre == "buscar_material":
        n = min(int(args.get("n") or 6), 12)
        tipo = (args.get("tipo") or "").lower()
        fuente = {"libro": "libro", "clip": "youtube", "video": "youtube",
                  "articulo": "web", "artículo": "web", "web": "web"}.get(tipo)
        idioma = (args.get("idioma") or "").lower()
        idioma = idioma if idioma in ("es", "en") else None
        autores = args.get("autores")       # (2/12) lo inyecta api/chat.py desde las preferencias de la persona (popes)
        ya = args.get("excluir_fragmentos")      # (15/12) lo inyecta api/chat.py cuando la persona pide «otra»: claves de lo ya mostrado
        res = buscar(consulta, n, fuente=fuente, autor=(args.get("autor") or None), max_seg=args.get("max_seg"),
                     idioma=idioma, solo_david=bool(args.get("solo_david")),
                     autores=[str(a) for a in autores] if isinstance(autores, (list, tuple)) else None,
                     excluir_frag=[str(x) for x in ya] if isinstance(ya, (list, tuple)) else None,
                     titulo=(args.get("titulo") or "").strip() or None)
        return contexto(res), res
    if nombre == "proponer_publicacion":
        import datetime
        canal = (args.get("canal") or "").strip().lower()
        fecha = (args.get("fecha") or "").strip()
        hora = (args.get("hora") or "").strip()
        pieza = {"canal": canal if canal in CANALES_CHAT else "",
                 "fecha": fecha if re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha) else "",
                 "hora": hora if re.fullmatch(r"\d{1,2}:\d{2}", hora) else "",
                 "titulo": (args.get("titulo") or "").strip()[:150],
                 "texto": (args.get("texto") or "").strip(),
                 "texto_imagen": (args.get("texto_imagen") or "").strip()[:400],
                 "firma": (args.get("firma") or "").strip()[:60],
                 "imagen_busqueda": (args.get("imagen_busqueda") or "").strip()[:60],
                 "hashtags": " ".join((args.get("hashtags") or "").split())[:300]}     # (2/12, Julián) la API los normaliza al guardar
        if not pieza["texto"]:
            return "No se preparó el recuadro: faltó el texto de la pieza.", []
        aviso = ("Recuadro 'Publicar esta pieza' preparado debajo de tu respuesta, con el texto, el título"
                 + (f", el canal {pieza['canal']}" if pieza["canal"] else ", SIN canal (la persona lo elige ahí)")
                 + (f" y la fecha {pieza['fecha']} {pieza['hora']}".rstrip() if pieza["fecha"] else "")
                 + ". Respondé en UNA o dos líneas: decile que abajo tiene el recuadro para ajustar y publicar"
                 + (" y que elija el canal" if not pieza["canal"] else "") + ". NO repitas la pieza.")
        return aviso, {"__pieza__": pieza}
    if nombre == "proponer_campana":
        return _campana_de_args(args)
    if nombre == "que_funciono":
        return _que_funciono(args), []
    if nombre == "analizar_corpus":
        if (args.get("alcance") or "").lower() == "todo" or not consulta:
            txt = ("PANORAMA REAL del corpus entero (conteos exactos, NO los recalcules; son documentos, no fragmentos):\n"
                   + analizar_todo())
            idi = (args.get("idioma") or "").lower()
            if idi in ("en", "de", "it"):
                txt += "\n\nLISTA COMPLETA (real) de documentos en ese idioma:\n" + documentos_en_idioma(idi)
            return txt, []
        resumen, res = analizar(consulta)
        return "CONTEOS REALES del corpus (exactos, NO los recalcules):\n" + resumen + "\n\n" + contexto(res), res
    return "", []


def responder(historial):
    """Compatibilidad: devuelve (texto, materiales, query). Ver responder_con_pieza."""
    texto, mostrar, query, _pieza = responder_con_pieza(historial)
    return texto, mostrar, query


_NOTA_IDIOMA = {
    "en": ("NOTA DE CUENTA: la persona entra con una cuenta de la comunidad de habla inglesa de Br. David "
           "(gratefulness.org). Respondé en inglés salvo que te escriba en otro idioma, y buscá con idioma=\"en\" "
           "por defecto para darle los originales en inglés. Esta cuenta NO publica en redes ni arma piezas para los canales "
           "de la Fundación: si pregunta para qué sirve este chat, explicá que es para explorar el material de Br. David y "
           "los facilitadores (buscar, citar con fuente, entender temas), sin mencionar Instagram, newsletters ni publicación. "
           "Si pregunta qué hay en inglés (o en su idioma), usá analizar_corpus con alcance=\"todo\" e idioma=\"en\" y "
           "mostrá la lista de títulos originales en inglés."),
    "de": ("NOTA DE CUENTA: la persona entra con una cuenta de la comunidad de habla alemana de Br. David "
           "(dankbar-leben.org). Respondé en alemán salvo que te escriba en otro idioma. Hay material original en alemán "
           "(99 Namen Gottes; Segenstexte 1-99) y mucho más en inglés y español: buscá sin filtro de idioma, mostrá primero lo "
           "que esté en alemán si lo hay, y las demás citas en su idioma original con tu traducción marcada aparte. Esta cuenta "
           "NO publica en redes ni arma piezas para los canales de la Fundación: si pregunta para qué sirve este chat, explicá que "
           "es para explorar el material de Br. David y los facilitadores. Si pregunta qué hay en alemán, usá analizar_corpus con "
           "alcance=\"todo\" e idioma=\"de\"."),
}


def responder_con_pieza(historial, idioma=None, solo_david=False):
    """historial: lista de {'role','content'} (los mensajes del asistente pueden traer
    'mats' con el material que ya se mostró en la charla). El modelo decide si buscar,
    conversar o proponer publicar. Devuelve (texto, materiales_para_mostrar, query_usada, pieza):
    pieza es None o el dict para el recuadro 'Publicar esta pieza' (24/9).
    idioma (7/10): 'en' o 'de' cuando la cuenta es de una comunidad; agrega una nota al system message.
    solo_david (13/11): la persona prendió el filtro «solo Br. David». Las búsquedas traen solo su palabra."""
    mensajes = [{"role": "system", "content": system_msg()}] + [
        {"role": m["role"], "content": m["content"]} for m in historial]
    if idioma in _NOTA_IDIOMA:
        mensajes.insert(1, {"role": "system", "content": _NOTA_IDIOMA[idioma]})
    if solo_david:
        mensajes.insert(1, {"role": "system", "content": "La persona activó el filtro «solo Br. David»: todo el material que recibas es palabra de Br. David (directa, en coautoría, citada o mezclada con un tercero). No busques facilitadores y, si no hay material, decilo."})
    # Fix 2: recordar el material YA encontrado en la conversación (último turno con mats),
    # para poder armar la pieza sin volver a buscar ni negarse.
    prev_mats = None
    for m in reversed(historial):
        if m.get("role") == "assistant" and m.get("mats"):
            prev_mats = m["mats"]
            break
    usuarios = [m["content"] for m in historial if m["role"] == "user"]
    otra = bool(usuarios) and pide_otra(usuarios[-1])      # (15/12, Julián) «otra»: distinta de todo lo ya mostrado
    if otra and prev_mats:
        nota = nota_ya_mostrado(historial)
        mensajes.append({"role": "system", "content": NOTA_OTRA + ("\n" + nota if nota else "")})
    elif prev_mats:
        try:
            ref = contexto(prev_mats).replace(
                "MATERIAL DISPONIBLE (usá solo esto):",
                "MATERIAL YA ENCONTRADO en esta conversación (real, citalo tal cual "
                "sin volver a buscar si alcanza para lo que se pide):")
            mensajes.append({"role": "system", "content": ref})
        except Exception:
            pass
    query = usuarios[-1] if usuarios else ""
    autor_hint = None                      # "pegajoso": recuerda el último autor pedido en la charla
    for _m in reversed(usuarios):
        if re.search(r"\b(cualquier|cualquiera|todos|todas|no importa)\b", _m.lower()):
            break
        _a = _detectar_autor(_m)
        if _a:
            autor_hint = _a
            break
    dur_hint = _detectar_duracion_max(" ".join(usuarios[-2:]))
    mostrar = []
    pieza = None
    cl = _get_client()
    try:
        resp = _chat(cl, mensajes, tools=TOOLS, tool_choice="auto",
                     temperature=0.5, max_tokens=2500)
    except Exception as e:
        return f"Error llamando al modelo: {e}", mostrar, query, pieza
    msg = resp.choices[0].message
    if not msg.tool_calls:
        return (msg.content or ""), mostrar, query, pieza
    mensajes.append({
        "role": "assistant", "content": msg.content or "",
        "tool_calls": [{"id": tc.id, "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                       for tc in msg.tool_calls]})
    for tc in msg.tool_calls:
        try:
            args = json.loads(tc.function.arguments or "{}")
        except Exception:
            args = {}
        if tc.function.name == "buscar_material":
            if args.get("consulta"):
                query = args["consulta"]
            if autor_hint and not args.get("autor"):
                args["autor"] = autor_hint      # red de seguridad: autor pedido por la persona
            if dur_hint and not args.get("max_seg"):
                args["max_seg"] = dur_hint       # tope de duración si pidieron videos cortos
            if solo_david:
                args["solo_david"] = True        # filtro de la persona (13/11)
            if otra or args.get("distinta"):
                args["excluir_fragmentos"] = claves_mostradas(historial)     # (15/12) lo ya mostrado queda afuera
        texto_tool, res = _ejecutar_tool(tc.function.name, args)
        if isinstance(res, dict) and res.get("__pieza__"):
            pieza = res["__pieza__"]
        elif isinstance(res, dict) and res.get("__campana__"):
            # (8/11) el Proyecto y los borradores los crea la API web; en el chat de la terminal no hay dónde guardarlos
            texto_tool = "Esta campaña solo se guarda desde el chat de la web. Decile a la persona que la arme ahí."
        elif res:
            mostrar = res
        mensajes.append({"role": "tool", "tool_call_id": tc.id, "content": texto_tool})
    try:
        resp2 = _chat(cl, mensajes, temperature=0.5, max_tokens=1300)
        return (resp2.choices[0].message.content or ""), mostrar, query, pieza
    except Exception as e:
        return f"Error llamando al modelo: {e}", mostrar, query, pieza
