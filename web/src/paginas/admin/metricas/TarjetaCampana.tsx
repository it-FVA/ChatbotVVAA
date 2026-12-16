import { useEffect, useState, type FormEvent } from "react";
import { apiProyectos } from "../../../apiProyectos";
import ChipEstado from "../../../componentes/ChipEstado";
import { aHtml } from "../../../util/markdown";
import { fechaCompleta } from "../../../util/fechas";
import type { Proyecto } from "../../../tiposProyectos";
import { adminApi, type Agregado, type Campana, type GrupoEstado, type PiezaCampana, type ResumenCampana } from "../adminApi";
import { AvisoError, IconoAdmin, Plegable, diaCorto, miles } from "../comun";
import { GRUPOS, lineaMetricas, mensaje, numerosPieza, tasaTexto } from "./util";

/** (12/11, Franco) Cuántas piezas de una campaña se ven sin abrir nada; el resto va plegado. */
const PIEZAS_A_LA_VISTA = 5;

/** Las campañas que no son un Proyecto: sus piezas se pueden mover a una campaña de verdad. */
const MOVIBLES = ["sueltas", "frase_del_dia"];

/** (16/12, Franco) La tarjeta de campaña, plegada por defecto: a la vista el nombre, de quién, los chips por estado, el objetivo y cómo le va
 *  contra las piezas sueltas. «Ver piezas» abre la tabla por canal, la lista de piezas, los borradores y «¿Cómo le fue?». Antes se veía todo
 *  de todas las campañas y había que scrollear mucho para llegar a la siguiente. */
export function TarjetaCampana({ campana, dias, alResumir, alMover, abierta = false }: { campana: Campana; dias: number; alResumir: (r: ResumenCampana) => void; alMover: () => void; abierta?: boolean }) {
  const [guardado, setGuardado] = useState<ResumenCampana | null>(null);
  const [cargando, setCargando] = useState(false);
  const [nuevo, setNuevo] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [abierto, setAbierto] = useState(abierta);

  useEffect(() => {
    let vivo = true;
    adminApi
      .resumenGuardado(campana.id)
      .then((r) => vivo && setGuardado(r))
      .catch(() => {}); // sin resumen guardado la tarjeta funciona igual
    return () => {
      vivo = false;
    };
  }, [campana.id]);

  async function resumir() {
    setCargando(true);
    setError(null);
    try {
      const r = await adminApi.resumir(campana.id, dias);
      setGuardado(r);
      setNuevo(true);
      alResumir(r);
    } catch (e) {
      setError(mensaje(e, "No pude armar el resumen."));
    } finally {
      setCargando(false);
    }
  }

  // (8/11, Franco) los borradores no son trabajo hecho: van plegados aparte y no entran en los chips ni en la tabla
  const hechas = GRUPOS.filter((g) => g.clave !== "borrador");
  const grupos = hechas.filter((g) => (campana.por_estado[g.clave] ?? 0) > 0);
  // (12/11, Franco) sin nada hecho (ni publicada, ni saliendo, ni programada, ni en aprobación) no se arma tabla: se dice y se cuentan aparte los otros estados
  const piezasHechas = (["publicada", "saliendo", "programada", "en_aprobacion"] as GrupoEstado[]).reduce((n, g) => n + (campana.por_estado[g] ?? 0), 0);
  const nBorradores = campana.por_estado.borrador ?? 0;
  const aparte = [
    [nBorradores, nBorradores === 1 ? "borrador" : "borradores"],
    [campana.por_estado.cancelada ?? 0, (campana.por_estado.cancelada ?? 0) === 1 ? "cancelada" : "canceladas"],
    [campana.por_estado.no_salio ?? 0, (campana.por_estado.no_salio ?? 0) === 1 ? "no salió" : "no salieron"],
    [campana.por_estado.prueba ?? 0, "de prueba"],
  ].filter(([n]) => (n as number) > 0).map(([n, t]) => `${n} ${t}`);
  const filas = Object.entries(campana.por_canal);
  const columnas = hechas.filter((g) => filas.some(([, f]) => (f[g.clave] ?? 0) > 0));
  const borradores = campana.piezas.filter((p) => p.estado_grupo === "borrador");
  const piezas = campana.piezas.filter((p) => p.estado_grupo !== "borrador");
  const movible = MOVIBLES.includes(campana.id);
  const nombresCanal = new Map(campana.piezas.map((p) => [p.canal, p.canal_texto]));
  const fechas = campana.inicio && campana.fin ? `Del ${diaCorto(campana.inicio)} al ${diaCorto(campana.fin)}` : campana.inicio ? `Desde el ${diaCorto(campana.inicio)}` : campana.fin ? `Hasta el ${diaCorto(campana.fin)}` : null;

  return (
    <section className="tarjeta met-campana" data-ayuda="metricas.campana" aria-label={campana.nombre ?? undefined}>
      <header className="met-campana-cab">
        <h3 style={campana.color ? { borderLeft: `4px solid ${campana.color}`, paddingLeft: 8 } : undefined}>
          {campana.emoji && <span aria-hidden="true">{campana.emoji} </span>}
          {campana.nombre}
        </h3>
        {campana.dueno && <span className="suave chico">de {campana.dueno}</span>}
        {fechas && <span className="suave chico met-fechas-campana">{fechas}</span>}
      </header>
      {/* (15/12, Beto) la campaña como objeto: el objetivo tal como se escribió, arriba de todo, y sus fechas */}
      {campana.objetivo && (
        <p className="met-objetivo">
          <strong>Objetivo</strong>
          {campana.objetivo}
        </p>
      )}
      {campana.descripcion && !campana.objetivo && <p className="suave chico met-descripcion">{campana.descripcion}</p>}
      {piezasHechas === 0 && campana.piezas_total > 0 ? (
        <div className="met-chips met-vacia">
          <span>Todavía no salió nada de esta campaña</span>
          {aparte.length > 0 && <span className="suave chico">{aparte.join(" · ")}</span>}
        </div>
      ) : (
        <div className="met-chips">
          {grupos.length === 0 ? (
            <span className="suave chico">{`Sin piezas en este período (${campana.piezas_total} en total).`}</span>
          ) : (
            grupos.map((g) => <ChipEstado key={g.clave} estado={g.estado} texto={`${campana.por_estado[g.clave]} ${g.texto}`} />)
          )}
        </div>
      )}
      {campana.agregado && <Comparacion agregado={campana.agregado} comparacion={campana.comparacion ?? null} />}
      <details className="met-campana-mas" open={abierto} onToggle={(e) => setAbierto((e.target as HTMLDetailsElement).open)}>
        <summary>
          <IconoAdmin nombre="chevron" tam={14} style={{ transform: abierto ? "rotate(90deg)" : undefined }} /> {abierto ? "Menos" : `Ver piezas${piezas.length ? ` (${piezas.length})` : ""}`}
          {!abierto && guardado && <span className="suave chico"> · resumida el {fechaCompleta(guardado.capturado, false)}</span>}
        </summary>
        <div className="met-campana-detalle">
          {piezasHechas > 0 && filas.length > 0 && columnas.length > 0 && (
            <div className="met-tabla-caja">
              <table className="met-tabla">
                <thead>
                  <tr>
                    <th scope="col">Canal</th>
                    {columnas.map((g) => (
                      <th key={g.clave} scope="col" className="num">
                        {g.columna}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {filas.map(([canal, f]) => (
                    <tr key={canal}>
                      <th scope="row">{nombresCanal.get(canal) ?? canal}</th>
                      {columnas.map((g) => (
                        <td key={g.clave} className="num">
                          {f[g.clave] || "·"}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {piezas.length > 0 && (
            <>
              <h4 className="met-piezas-titulo">Piezas ({piezas.length})</h4>
              <ListaPiezas piezas={piezas.slice(0, PIEZAS_A_LA_VISTA)} movible={movible} alMover={alMover} />
              {piezas.length > PIEZAS_A_LA_VISTA && (
                <Plegable titulo={`Ver las ${piezas.length - PIEZAS_A_LA_VISTA} restantes`}>
                  <ListaPiezas piezas={piezas.slice(PIEZAS_A_LA_VISTA)} movible={movible} alMover={alMover} />
                </Plegable>
              )}
            </>
          )}
          {borradores.length > 0 && (
            <Plegable titulo={`${borradores.length} ${borradores.length === 1 ? "borrador" : "borradores"}`} resumen="sin contar como hechas">
              <ListaPiezas piezas={borradores} movible={movible} alMover={alMover} />
            </Plegable>
          )}
          <div className="met-resumen">
            <button className="boton chico" onClick={resumir} disabled={cargando}>
              <IconoAdmin nombre="info" tam={14} /> {guardado ? "Volver a resumir" : "¿Cómo le fue?"}
            </button>
            {cargando && (
              <p className="suave chico" role="status">
                Leyendo las piezas y sus números…
              </p>
            )}
            {error && <AvisoError texto={error} />}
            {guardado && !cargando && <ResumenVista key={guardado.capturado} r={guardado} abierto={nuevo} />}
          </div>
        </div>
      </details>
    </section>
  );
}

/** (15/12, Beto) Lo que suman las piezas de la campaña contra las piezas sin campaña del mismo período: tasa de cabecera y alcance promedio. */
function Comparacion({ agregado, comparacion }: { agregado: Agregado; comparacion: Agregado | null }) {
  const parte = (a: Agregado) => [a.tasa_cabecera != null ? `${tasaTexto(a.tasa_cabecera)} por 100` : null, a.alcance_promedio != null ? `alcance promedio ${miles(Math.round(a.alcance_promedio))}` : null].filter(Boolean).join(" · ");
  const propio = parte(agregado);
  if (!propio) return null;
  const otro = comparacion ? parte(comparacion) : "";
  return (
    <p className="chico met-agregado">
      <strong>Sus piezas:</strong> {propio} ({agregado.piezas} con números)
      {otro ? <span className="suave"> · publicadas sin campaña en el mismo período: {otro} ({comparacion!.piezas} con números)</span> : <span className="suave"> · sin piezas sueltas con números para comparar</span>}
    </p>
  );
}

function ListaPiezas({ piezas, movible, alMover }: { piezas: PiezaCampana[]; movible: boolean; alMover: () => void }) {
  return (
    <ul className="met-piezas">
      {piezas.map((p) => {
        const linea = lineaMetricas(p);
        const g = GRUPOS.find((x) => x.clave === p.estado_grupo);
        return (
          <li key={p.id}>
            <div className="met-pieza-cab">
              <strong>{p.titulo || "(sin título)"}</strong>
              {numerosPieza(p.metricas, ["tasa_cabecera", "alcance", "vistas", "enviados"], 3) && <span className="met-pieza-nums">{numerosPieza(p.metricas, ["tasa_cabecera", "alcance", "vistas", "enviados"], 3)}</span>}
              <span className="suave chico">
                {p.canal_texto} · {diaCorto((p.fecha ?? "").slice(0, 10))}
              </span>
              <ChipEstado estado={g?.estado ?? p.estado} texto={g?.texto.replace(/s$/, "") ?? p.estado} icono={false} />
              {p.ver_url && (
                <a href={p.ver_url} target="_blank" rel="noopener noreferrer" className="chico">
                  ver
                </a>
              )}
            </div>
            <div className="suave chico">{linea ?? "sin números"}</div>
            {movible && <MoverACampana pieza={p} alMover={alMover} />}
          </li>
        );
      })}
    </ul>
  );
}

const NUEVA = "__nueva";

/** (8/11, Franco) «Mover a campaña» de una pieza suelta o de la Frase del día: elige un Proyecto de los que puede editar, o crea uno nuevo. */
function MoverACampana({ pieza, alMover }: { pieza: PiezaCampana; alMover: () => void }) {
  const [abierto, setAbierto] = useState(false);
  const [proyectos, setProyectos] = useState<Proyecto[] | null>(null);
  const [elegido, setElegido] = useState("");
  const [nombre, setNombre] = useState("");
  const [moviendo, setMoviendo] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function abrir() {
    setAbierto((a) => !a);
    if (proyectos) return;
    try {
      const r = await apiProyectos.listar();
      setProyectos(r.proyectos.filter((p) => p.permiso !== "ver").sort((a, b) => a.nombre.localeCompare(b.nombre, "es")));
    } catch (e) {
      setError(mensaje(e, "No pude leer tus campañas."));
    }
  }

  async function mover(e: FormEvent) {
    e.preventDefault();
    if (!elegido || (elegido === NUEVA && !nombre.trim())) return;
    setMoviendo(true);
    setError(null);
    try {
      const id = elegido === NUEVA ? (await apiProyectos.crear({ nombre: nombre.trim() })).id : elegido;
      await apiProyectos.agregarItem(id, "pieza", pieza.id);
      alMover();
    } catch (err) {
      setError(mensaje(err, "No pude mover la pieza a esa campaña."));
      setMoviendo(false);
    }
  }

  return (
    <div className="met-mover">
      <button type="button" className="boton chico sutil" onClick={abrir} aria-expanded={abierto}>
        <IconoAdmin nombre="carpeta" tam={14} /> Mover a campaña
      </button>
      {abierto && (
        <form className="met-mover-form" onSubmit={mover} aria-label={`Mover «${pieza.titulo || "pieza"}» a una campaña`}>
          <select value={elegido} onChange={(e) => setElegido(e.target.value)} aria-label="Campaña de destino" disabled={!proyectos || moviendo}>
            <option value="">{proyectos ? "Elegí una campaña…" : "Cargando…"}</option>
            {(proyectos ?? []).map((p) => (
              <option key={p.id} value={p.id}>
                {p.emoji ? `${p.emoji} ` : ""}
                {p.nombre}
              </option>
            ))}
            <option value={NUEVA}>Nueva campaña…</option>
          </select>
          {elegido === NUEVA && <input type="text" value={nombre} onChange={(e) => setNombre(e.target.value)} placeholder="Nombre de la campaña" aria-label="Nombre de la campaña nueva" maxLength={80} autoFocus />}
          <button type="submit" className="boton chico primario" disabled={moviendo || !elegido || (elegido === NUEVA && !nombre.trim())}>
            {moviendo ? "Moviendo…" : "Mover"}
          </button>
        </form>
      )}
      {error && <AvisoError texto={error} />}
    </div>
  );
}

function ResumenVista({ r, abierto }: { r: ResumenCampana; abierto: boolean }) {
  return (
    <Plegable titulo={`Resumido el ${fechaCompleta(r.capturado, false)}`} abierto={abierto}>
      <div className="msj-md met-texto" dangerouslySetInnerHTML={{ __html: aHtml(r.texto) }} />
      {r.fuentes.length > 0 && (
        <>
          <h4>De dónde salen los números</h4>
          <ul className="met-lista">
            {r.fuentes.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </>
      )}
      {r.falto.length > 0 && (
        <>
          <h4>Lo que faltó</h4>
          <ul className="met-lista">
            {r.falto.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </>
      )}
      {r.comparado_con && <p className="suave chico">Comparado con «{r.comparado_con}».</p>}
    </Plegable>
  );
}
