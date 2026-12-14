"""Plantillas de campaña (14/12): tabla `plantillas` (api/migraciones/20261214_2000_plantillas.sql). Solo acceso a la tabla; la
lógica (qué parámetros existen, cómo se aplican a una pieza) está en api/plantillas.py."""
import db as _db

COLS = "id,nombre,descripcion,proyecto_id,canales,parametros,variables,por_defecto,activa,creado_por,creado,actualizado"


def listar_plantillas(solo_activas=True, proyecto_id=None):
    filtros = {}
    if solo_activas:
        filtros["activa"] = ("is", True)
    if proyecto_id:
        filtros["proyecto_id"] = ("eq", proyecto_id)
    return _db.consulta("plantillas", filtros, COLS, order="nombre.asc")


def obtener_plantilla(pid):
    r = _db.consulta("plantillas", {"id": ("eq", pid)}, COLS)
    return r[0] if r else None


def crear_plantilla(fila):
    r = _db.insertar("plantillas", fila)
    return r[0] if r else None


def actualizar_plantilla(pid, cambios):
    cambios = dict(cambios, actualizado=_db._ahora_iso())
    r = _db.actualizar("plantillas", {"id": ("eq", pid)}, cambios)
    return r[0] if r else None


def plantillas_por_defecto_de(proyecto_id):
    """Las que están marcadas por defecto en esa campaña (debería ser una; al marcar otra se desmarca la anterior)."""
    return _db.consulta("plantillas", {"proyecto_id": ("eq", proyecto_id), "por_defecto": ("is", True), "activa": ("is", True)}, COLS)
