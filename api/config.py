"""Configuración de la API.

Regla: la API es independiente del hosting. Todo se lee de VARIABLES DE ENTORNO con los mismos nombres
que ya usaban los secrets (histórico: Streamlit, dado de baja el 2/11) (OPENAI_API_KEY, SUPABASE_URL, …).

En local, si existe `.streamlit/secrets.toml` (o el archivo que indique FVA_SECRETS), se carga al entorno
sin pisar lo que ya esté definido (lo hace secretos.py, el mismo cargador de la cola y los scripts). FVA_SECRETS="-"
desactiva esa carga (lo usan los tests).

La tabla [idiomas] de secrets no cabe en una variable simple: en el servidor se pasa como JSON en IDIOMAS_JSON
({"gratefulness": "en"}). Los usuarios y sus roles viven SOLO en la tabla `usuarios` de Supabase (3/11).
"""
import os, json

import secretos   # noqa: E402  (api/__init__ pone la raíz del repo en sys.path): el único cargador de secretos locales
from . import variables_entorno

# Valores por defecto (interruptores del buscador; ver ARQUITECTURA-BUSCADOR.md)
DEFECTOS = {
    "ASISTENTE_MODELO": "gpt-4o-mini",
    "BUSQUEDA_HIBRIDA": "0", "LIMPIEZA_EXTRA": "0",
    "RERANK_CANDIDATOS": "15", "RERANK_CHARS": "150", "CONTEXTO_CHARS": "1200",
    "DISTINCIONES_URL": "", "CONCEPTOS_URL": "", "EXPANSION_CONSULTA": "1",
    # (22/12) La planilla de datos fijos del chat: su dirección no es secreta y está en variables_entorno. Si el panel de
    # Render no la tiene cargada vale esa (el Blueprint no sincroniza las variables); lo que se cargue en el panel gana.
    "DATOS_FIJOS_URL": next((v["valor"] for v in variables_entorno.VARIABLES if v["nombre"] == "DATOS_FIJOS_URL"), "") or "",
}

# (7/10) Idioma por usuario: comunidades inglesa y alemana de Br. David (_IDIOMAS_DEFAULT)
_IDIOMAS_DEFAULT = {"gratefulness": "en", "dankbarleben": "de"}

_CFG = {"idiomas": {}, "cargado": False, "secrets": None}


def cargar():
    """Carga una sola vez. Devuelve el dict de configuración (idiomas)."""
    if _CFG["cargado"]:
        return _CFG
    tablas = secretos.cargar_al_entorno()
    if tablas or os.path.exists(secretos.ruta()):
        _CFG["secrets"] = secretos.ruta()
    for k, d in DEFECTOS.items():
        os.environ.setdefault(k, d)
    idiomas = {str(k): str(v).lower() for k, v in (tablas.get("idiomas") or {}).items()}
    idiomas.update({str(k): str(v).lower() for k, v in json.loads(os.environ.get("IDIOMAS_JSON") or "{}").items()})
    _CFG.update(idiomas=idiomas, cargado=True)
    return _CFG


def idioma(usuario):
    """'es' | 'en' | 'de', [idiomas] en secrets, si no el default por cuenta, si no español."""
    i = cargar()["idiomas"].get(usuario, _IDIOMAS_DEFAULT.get(usuario, "es"))
    return i if i in ("es", "en", "de") else "es"


def dominio_fva():
    """Dominio de la Fundación para el login con Google (DOMINIO_FVA, ej. viviragradecidos.org). Vacío = solo la lista."""
    return os.environ.get("DOMINIO_FVA", "").strip().lower().lstrip("@")
