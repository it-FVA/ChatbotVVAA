import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { definirAyuda } from "../../ayuda/registro";
import { EstadoVacio } from "../../componentes/Comunes";
import { hace } from "../../util/fechas";
import { mesesRecientes } from "./Dashboard";
import { adminApi, type Campanas, type CanalesMetricas, type PiezasTabla, type ResultadoActualizar } from "./adminApi";
import { AvisoError, Cargando, IconoAdmin, Metrica, Plegable, miles } from "./comun";
import { Asesor } from "./metricas/Asesor";
import { QueSalio } from "./metricas/QueSalio";
import { TablaPiezas } from "./metricas/TablaPiezas";
import { TarjetaCampana } from "./metricas/TarjetaCampana";
import { TarjetaCanal } from "./metricas/TarjetaCanal";
import { mensaje, textoActualizar, type Periodo, type Turno } from "./metricas/util";

// (8/11, Franco) Administración → Métricas: la app como centro de métricas de campañas (pedido de Beto). Contrato con la API: web/maquetas/metricas-contrato.md.
// Vive en Gestión (Aprobación), para quienes aprueban y admins. (16/12, Franco) Reordenada: un solo período arriba para toda la pantalla, el asesor
// compacto, «Qué salió» (cuántas piezas por canal y tipo, lo que pidió Beto) en una sola tabla, las tarjetas de canal chicas con el detalle plegado,
// las campañas plegadas y la tabla de piezas al final, plegada y sin la Frase del día por defecto. Cada bloque vive en metricas/.
definirAyuda("metricas", {
  titulo: "Métricas",
  que: "Cuánto salió, cuánto llegó cada canal y cómo le fue a cada campaña, con un solo período.",
  pasos: [
    { id: "periodo", texto: "Elegí el período una vez: vale para toda la pantalla." },
    { id: "actualizar", texto: "Trae los números de las plataformas al momento." },
    { id: "asesor", texto: "Arranca con un veredicto y lo que más importa. Preguntale: nombra piezas y dice de dónde salen los números." },
    { id: "canal", texto: "«Qué salió» cuenta las piezas por canal y tipo. Cada canal muestra tasa, números contra los 28 días anteriores y tendencia." },
    { id: "anotar", texto: "Lo que la plataforma no deja leer, cargalo a mano desde el detalle del canal." },
    { id: "campana", texto: "Cada campaña, plegada, muestra sus piezas y cómo le va contra las sueltas. Al final, la tabla de piezas con tasa y atributos." },
  ],
});

const PERIODOS = [7, 28, 90];
const ANCLAS: [string, string][] = [["resumen", "Resumen"], ["que-salio", "Qué salió"], ["como-llego", "Cómo llegó"], ["campanas", "Campañas"], ["piezas", "Piezas"]];

export default function Metricas() {
  const [periodo, setPeriodo] = useState<Periodo>({ dias: 90 });
  const meses = useMemo(() => mesesRecientes(6), []);
  const [canales, setCanales] = useState<CanalesMetricas | null>(null);
  const [errorCanales, setErrorCanales] = useState<string | null>(null);
  const [campanas, setCampanas] = useState<Campanas | null>(null);
  const [errorCampanas, setErrorCampanas] = useState<string | null>(null);
  const [tabla, setTabla] = useState<PiezasTabla | null>(null); // (15/12, Beto) la tabla de piezas, con el mismo período que las campañas
  const [errorTabla, setErrorTabla] = useState<string | null>(null);
  const [recarga, setRecarga] = useState(0); // sube al mover una pieza a otra campaña: vuelve a pedir las campañas
  const [actualizando, setActualizando] = useState(false);
  const [resultado, setResultado] = useState<ResultadoActualizar | null>(null);
  const [errorActualizar, setErrorActualizar] = useState<string | null>(null);
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null); // (8/11) lo que dejó volver de WordPress.com (?wordpress=ok|error&motivo=)
  const [busqueda, setBusqueda] = useSearchParams();
  const [charla, setCharla] = useState<Turno[]>([]);
  const agregarCharla = useCallback((...t: Turno[]) => setCharla((c) => [...c, ...t]), []);

  // (14/12, Beto) las tarjetas se vuelven a pedir con el período elegido: «Qué salió» lo sigue
  const cargarCanales = useCallback(async () => {
    try {
      setCanales(await adminApi.canalesMetricas(periodo.dias, periodo.mes));
      setErrorCanales(null);
    } catch (e) {
      setErrorCanales(mensaje(e, "No pude leer los canales."));
    }
  }, [periodo.dias, periodo.mes]);

  useEffect(() => {
    cargarCanales();
  }, [cargarCanales]);

  // (8/11, Franco) Al volver de WordPress.com la API redirige acá con ?wordpress=ok o ?wordpress=error&motivo=…: se avisa y se limpia la dirección.
  useEffect(() => {
    const w = busqueda.get("wordpress");
    if (!w) return;
    setAviso(w === "ok" ? { ok: true, texto: "WordPress.com conectado: tocá Actualizar." } : { ok: false, texto: busqueda.get("motivo") || "No pude conectar con WordPress.com." });
    const resto = new URLSearchParams(busqueda);
    resto.delete("wordpress");
    resto.delete("motivo");
    setBusqueda(resto, { replace: true });
  }, [busqueda, setBusqueda]);

  async function desconectarSitio() {
    if (!window.confirm("¿Desconectar el sitio de WordPress.com? Dejan de leerse sus estadísticas hasta que lo vuelvas a conectar.")) return;
    try {
      await adminApi.desconectarWordpress();
      setAviso({ ok: true, texto: "Sitio desconectado de WordPress.com." });
      await cargarCanales();
    } catch (e) {
      setAviso({ ok: false, texto: mensaje(e, "No pude desconectar el sitio.") });
    }
  }

  useEffect(() => {
    let vivo = true;
    adminApi
      .campanas(periodo.dias, periodo.mes)
      .then((c) => {
        if (!vivo) return;
        setCampanas(c);
        setErrorCampanas(null);
      })
      .catch((e) => vivo && setErrorCampanas(mensaje(e, "No pude leer las campañas.")));
    return () => {
      vivo = false;
    };
  }, [periodo, recarga]);

  useEffect(() => {
    let vivo = true;
    setTabla(null);
    adminApi
      .piezasMetricas(periodo.dias, periodo.mes)
      .then((t) => {
        if (!vivo) return;
        setTabla(t);
        setErrorTabla(null);
      })
      .catch((e) => vivo && setErrorTabla(mensaje(e, "No pude leer las piezas.")));
    return () => {
      vivo = false;
    };
  }, [periodo, recarga]);

  async function actualizar() {
    setActualizando(true);
    setErrorActualizar(null);
    try {
      setResultado(await adminApi.actualizarMetricas());
      await cargarCanales();
    } catch (e) {
      setErrorActualizar(mensaje(e, "No pude actualizar."));
    } finally {
      setActualizando(false);
    }
  }

  // (21/12, Beto) al cambiar de período se vacía todo lo que depende de él: si no, quedaban a la vista los números del período anterior
  // mientras cargaba el nuevo («¿78 piezas en 7 días?»). Mientras falte alguno, la barra dice que está cargando.
  function elegirPeriodo(p: Periodo) {
    setCampanas(null);
    setCanales(null);
    setTabla(null);
    setPeriodo(p);
  }
  const cargandoPeriodo = !canales || !campanas;

  const dias = campanas?.periodo.dias ?? periodo.dias ?? 90;
  const periodoTexto = canales?.periodo?.texto ?? campanas?.periodo.texto ?? (periodo.dias ? `últimos ${periodo.dias} días` : null);
  const lista = campanas ? [...campanas.campanas, ...(campanas.sueltas.piezas_total > 0 ? [campanas.sueltas] : [])] : [];
  const t = campanas?.totales;
  const nPiezas = tabla?.piezas.length;

  return (
    <>
      <div className="met-barra" data-ayuda="metricas.periodo">
        <div className="acciones periodo" role="group" aria-label="Período">
          <span className="suave chico">Período</span>
          {PERIODOS.map((d) => (
            <button key={d} className={"boton chico" + (periodo.dias === d ? " activo" : "")} onClick={() => elegirPeriodo({ dias: d })} aria-pressed={periodo.dias === d}>
              {d} días
            </button>
          ))}
          <select value={periodo.mes ?? ""} onChange={(e) => elegirPeriodo(e.target.value ? { mes: e.target.value } : { dias: 90 })} aria-label="Un mes">
            <option value="">un mes…</option>
            {meses.map((m) => (
              <option key={m.mes} value={m.mes}>
                {m.texto}
              </option>
            ))}
          </select>
          {cargandoPeriodo && !errorCanales && !errorCampanas && (
            <span className="suave chico met-cargando" role="status" aria-live="polite">
              Cargando el período…
            </span>
          )}
        </div>
        <nav className="met-anclas" aria-label="Partes de la pantalla">
          {ANCLAS.map(([id, texto]) => (
            <a key={id} href={`#${id}`}>
              {texto}
            </a>
          ))}
        </nav>
        <div className="acciones">
          <span className="suave chico">Última lectura {canales ? (canales.actualizado ? hace(canales.actualizado) : "nunca") : "…"}</span>
          <button className="boton chico" onClick={actualizar} disabled={actualizando} data-ayuda="metricas.actualizar">
            <IconoAdmin nombre="regenerar" tam={14} /> {actualizando ? "Leyendo…" : "Actualizar desde las plataformas"}
          </button>
        </div>
      </div>
      {errorActualizar && <AvisoError texto={errorActualizar} />}
      {aviso && (aviso.ok ? (
        <div className="aviso met-resultado" role="status">
          <IconoAdmin nombre="info" tam={18} />
          <span>{aviso.texto}</span>
        </div>
      ) : (
        <AvisoError texto={aviso.texto} />
      ))}
      {resultado && (
        <div className="aviso met-resultado" role="status">
          <IconoAdmin nombre="info" tam={18} />
          <span>
            {textoActualizar("Instagram", resultado.instagram)}. {textoActualizar("Facebook", resultado.facebook)}. {textoActualizar("YouTube", resultado.youtube)}.{resultado.sitio ? ` ${textoActualizar("Sitio web", resultado.sitio)}.` : ""}{resultado.mail ? ` ${textoActualizar("Mail", resultado.mail)}.` : ""}{resultado.google_ads ? ` ${resultado.google_ads.ok ? "Google Ads: cuenta leída" : textoActualizar("Google Ads", resultado.google_ads)}.` : ""}
          </span>
        </div>
      )}

      <Asesor dias={periodo.dias ?? 90} charla={charla} agregar={agregarCharla} />

      {campanas && t && (
        <div className="metricas met-totales">
          <Metrica etiqueta="Piezas hechas" valor={miles(t.piezas)} detalle={campanas.periodo.texto} />
          <Metrica etiqueta="Publicadas" valor={miles(t.publicada)} />
          <Metrica etiqueta="Programadas" valor={miles(t.programada)} />
          <Metrica etiqueta="En aprobación" valor={miles(t.en_aprobacion)} detalle={t.prueba > 0 || t.borrador > 0 ? `Aparte: ${t.prueba} en prueba, ${t.borrador} ${t.borrador === 1 ? "borrador" : "borradores"}.` : undefined} />
        </div>
      )}

      <QueSalio canales={canales} periodoTexto={periodoTexto} />

      <div className="seccion-cabecera" id="como-llego">
        <h2>
          <IconoAdmin nombre="grafico" /> ¿Cuánto llegó?
        </h2>
        <span className="suave chico">Cada canal contra sus 28 días anteriores.</span>
      </div>
      {errorCanales && <AvisoError texto={errorCanales} />}
      {!canales && !errorCanales ? (
        <Cargando filas={3} />
      ) : (
        canales && (
          <div className="met-canales">
            {canales.canales.map((c) => (
              <TarjetaCanal key={c.clave} canal={c} alGuardar={cargarCanales} alDesconectar={desconectarSitio} />
            ))}
          </div>
        )
      )}

      <div className="seccion-cabecera met-hicimos" id="campanas">
        <h2>
          <IconoAdmin nombre="megafono" /> Campañas
        </h2>
        {periodoTexto && <span className="suave chico">{periodoTexto}</span>}
      </div>
      {errorCampanas && <AvisoError texto={errorCampanas} />}
      {!campanas && !errorCampanas && <Cargando filas={4} />}
      {campanas &&
        (lista.length === 0 ? (
          <EstadoVacio icono="carpeta" titulo="No hay campañas con piezas en este período" texto="Probá con un período más largo, o armá piezas desde Diseñar." />
        ) : (
          lista.map((c) => (
            <TarjetaCampana
              key={c.id}
              campana={c}
              dias={dias}
              alMover={() => setRecarga((n) => n + 1)}
              alResumir={(r) => agregarCharla({ rol: "usuario", texto: `¿Cómo le fue a ${c.nombre}?` }, { rol: "asesor", texto: r.texto, fuentes: r.fuentes, falto: r.falto, capturado: r.capturado })}
            />
          ))
        ))}

      <section className="met-piezas-seccion" id="piezas" aria-label="Piezas una por una">
        <Plegable titulo={`Piezas una por una${nPiezas != null ? ` (${nPiezas})` : ""}`} resumen={periodoTexto ? `${periodoTexto} · tasa y atributos de cada pieza, para mirar cortes` : undefined}>
          <TablaPiezas datos={tabla} error={errorTabla} />
        </Plegable>
      </section>
    </>
  );
}
