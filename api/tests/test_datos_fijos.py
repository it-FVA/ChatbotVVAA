"""(22/12) Datos fijos del chat: la planilla publicada (pestaña Datos) leída como CSV, con vencimiento por fila."""
import datetime

import pytest

import nucleo

HOY = datetime.date(2026, 12, 22)
CSV = (
    "Tema,Dato,Vence el,Fuente o nota\n"
    'Actividades,"Círculo de Gratitud, el segundo sábado de cada mes.",,"Web, leída el 22/12"\n'
    ",La Pausa de los Viernes a las 19:30 h.,,\n"
    "Eventos,La espiral de la vida. Domingo 15 de noviembre.,15/11/2026,ya pasó\n"
    "Eventos,Retiro de otoño. 14 de marzo.,14/03/2027,\n"
    "Eventos,Vence hoy y todavía vale.,22/12/2026,\n"
    "Eventos,,01/01/2030,fila sin dato\n"
    "Tienda,https://tienda.viviragradecidos.org/,fecha mal escrita,\n"
)


def test_agrupa_por_tema_y_saltea_lo_vencido():
    txt = nucleo._leer_datos_fijos_csv(CSV, hoy=HOY)
    assert txt == (
        "## Actividades\n- Círculo de Gratitud, el segundo sábado de cada mes.\n- La Pausa de los Viernes a las 19:30 h.\n\n"
        "## Eventos\n- Retiro de otoño. 14 de marzo.\n- Vence hoy y todavía vale.\n\n"
        "## Tienda\n- https://tienda.viviragradecidos.org/")
    assert "espiral" not in txt and "Web, leída" not in txt      # ni lo vencido ni la columna de notas llegan al bot


def test_el_dia_siguiente_vence():
    assert "Vence hoy" not in nucleo._leer_datos_fijos_csv(CSV, hoy=HOY + datetime.timedelta(days=1))


def test_columnas_por_nombre_no_por_posicion():
    txt = nucleo._leer_datos_fijos_csv("Vence el,Nota,DATO ,tema\n01/01/2020,x,viejo,A\n,x,vigente,A\n", hoy=HOY)
    assert txt == "## A\n- vigente"


def test_texto_libre_no_es_la_planilla():
    assert nucleo._leer_datos_fijos_csv("# Datos fijos\n\n- un dato, con coma\n", hoy=HOY) is None
    assert nucleo._leer_datos_fijos_csv("", hoy=HOY) is None


@pytest.mark.parametrize("texto, esperado", [
    ("15/03/2027", datetime.date(2027, 3, 15)), ("5-3-27", datetime.date(2027, 3, 5)),
    ("2027-03-15", datetime.date(2027, 3, 15)), ("3/15/2027", datetime.date(2027, 3, 15)),
    ("", None), ("marzo", None), ("31/02/2027", None)])
def test_fechas(texto, esperado):
    assert nucleo._fecha_ar(texto) == esperado


class _Resp:
    def __init__(self, cuerpo): self._c = cuerpo.encode("utf-8")
    def read(self): return self._c
    def __enter__(self): return self
    def __exit__(self, *a): return False


@pytest.fixture
def sin_cache(monkeypatch):
    monkeypatch.setitem(nucleo._DATOS_FIJOS_CACHE, "t", 0.0)
    monkeypatch.setitem(nucleo._DATOS_FIJOS_CACHE, "txt", "")
    monkeypatch.setenv("DATOS_FIJOS_URL", "https://planilla.invalid/datos.csv")


def _urlopen(monkeypatch, cuerpo=None, falla=False):
    import urllib.request
    def falso(url, timeout=0):
        if falla:
            raise OSError("sin red")
        return _Resp(cuerpo)
    monkeypatch.setattr(urllib.request, "urlopen", falso)


def test_la_planilla_entra_a_la_consigna(sin_cache, monkeypatch):
    _urlopen(monkeypatch, "Tema,Dato,Vence el\nEventos,Encuentro de prueba el 14 de marzo de 2099.,14/03/2099\n")
    assert nucleo.datos_fijos() == "## Eventos\n- Encuentro de prueba el 14 de marzo de 2099."
    assert "Encuentro de prueba el 14 de marzo de 2099." in nucleo.system_msg()


def test_si_la_planilla_no_responde_queda_el_archivo(sin_cache, monkeypatch):
    _urlopen(monkeypatch, falla=True)
    assert nucleo.datos_fijos().startswith("# Datos fijos de la Fundación")


def test_una_pagina_de_login_no_es_dato(sin_cache, monkeypatch):
    _urlopen(monkeypatch, "<!DOCTYPE html><html><body>Sign in</body></html>")
    assert "Sign in" not in nucleo.datos_fijos()
    assert nucleo.datos_fijos().startswith("# Datos fijos de la Fundación")


def test_una_url_de_texto_libre_sigue_valiendo(sin_cache, monkeypatch):
    _urlopen(monkeypatch, "Evento único, el 3 de mayo.\nOtro renglón.")
    assert nucleo.datos_fijos() == "Evento único, el 3 de mayo.\nOtro renglón."


def test_el_archivo_de_respaldo_no_tiene_eventos_vencidos():
    import os
    md = open(os.path.join(os.path.dirname(nucleo.__file__), "datos_fijos.md"), encoding="utf-8").read()
    assert "espiral" not in md.lower() and "Círculo de Gratitud" in md


def test_la_api_usa_la_planilla_aunque_el_panel_no_tenga_la_variable(monkeypatch):
    """El Blueprint de Render no sincroniza variables: sin DATOS_FIJOS_URL en el entorno, vale la de variables_entorno."""
    import os
    from api import config, variables_entorno
    url = next(v["valor"] for v in variables_entorno.VARIABLES if v["nombre"] == "DATOS_FIJOS_URL")
    assert url.startswith("https://docs.google.com/spreadsheets/d/") and "format=csv" in url
    assert config.DEFECTOS["DATOS_FIJOS_URL"] == url
    monkeypatch.delenv("DATOS_FIJOS_URL", raising=False)
    monkeypatch.setitem(config._CFG, "cargado", False)
    config.cargar()
    assert os.environ["DATOS_FIJOS_URL"] == url
    monkeypatch.setenv("DATOS_FIJOS_URL", "")       # y lo que ya esté definido (acá, vacío en las pruebas) no se pisa
    monkeypatch.setitem(config._CFG, "cargado", False)
    config.cargar()
    assert os.environ["DATOS_FIJOS_URL"] == ""
