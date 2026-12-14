// Mis publicaciones (22/10, fase 3) : solapas por estado con conteos, tarjetas con canal, estado,
// fechas, miniatura, quién aprobó/rechazó y la nota, y las acciones Retomar (borradores), Eliminar (lo eliminable), Ver resultado
// (el posteo, la entrada o el borrador de WordPress) y Descargar HTML (newsletter).
// (2/12, Julián) «Retirar»: una pieza que espera aprobación o ya está aprobada y programada se baja antes de que salga, sin pasar por
// Aprobación. Queda cancelada (solapa Rechazadas) y desde ahí se edita o se elimina con los botones de siempre.
import Carrusel from "../componentes/Carrusel";
import Cabecera from "../componentes/Cabecera";
import ChipEstado, { textoEstado } from "../componentes/ChipEstado";
import { definirAyuda } from "../ayuda/registro";
import { fechaCreacion, fechaLegible } from "../util/fechas";
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ErrorApi } from "../api";
import { apiPublicar } from "../apiPublicar";
import { etiquetaCanal, NOMBRE_TIPO_INSTAGRAM, tipoInstagram, type MisPublicaciones, type Publicacion, type TipoInstagram } from "../tiposPublicar";
import type { CanalInfo } from "../tipos";
import { useSesion } from "../App";
import { nombreCanal } from "../util/publicar";
import { Icono, type NombreIcono } from "../componentes/Iconos";
import Modal from "../componentes/Modal";
import { EstadoVacio, PublicacionEsqueleto } from "../componentes/Comunes";
import { useToast } from "../componentes/Toasts";
import MoverA from "../componentes/proyectos/MoverA";
import { apiProyectos } from "../apiProyectos";
import { etiqueta, useProyectos } from "../componentes/proyectos/ProyectosContexto";
import "../publicar.css";

const ORDEN = ["Todas", "Pendientes", "Aprobadas", "Publicadas", "Borradores", "Rechazadas", "Pruebas", "Del equipo"];
// (2/11, Franco) filtro por tipo de pieza: canal + formato (historia / posteo de Instagram, Facebook, blogpost, YouTube, newsletter…).
// (3/11) Los nombres salen del registro de la API (yo.canales); el formato de Instagram se agrega acá.
function tipoDe(p: Publicacion): string {
  const t = tipoInstagram(p);
  return t ? `instagram:${t}` : p.canal; // (5/11) Instagram es Posteo, Reel o Historia
}
function nombreTipo(canales: CanalInfo[], t: string): string {
  const [canal, formato] = t.split(":");
  const nombre = nombreCanal(canales, canal);
  if (canal === "instagram") return `${nombre} · ${NOMBRE_TIPO_INSTAGRAM[(formato as TipoInstagram) || "posteo"] ?? formato}`;
  return nombre;
}

// (5/11, Franco) Ayuda de esta pantalla: de acá sale la guía interactiva («¿Cómo se usa?»). Cada id es un data-ayuda="publicaciones.<id>" en el JSX.
definirAyuda("publicaciones", {
  titulo: "Mis publicaciones",
  que: "Todo lo que diseñaste, con su estado: borrador (todavía no la mandaste), a aprobar, aprobada (espera su fecha), publicada o rechazada.",
  pasos: [
    { id: "solapas", texto: "Elegí la solapa del estado." },
    { id: "retomar", texto: "Con un borrador, «Retomar» para seguir. Si la rechazaron, leé la nota y tocá «Editar»: corregila y volvé a mandarla a aprobación." },
    { id: "eliminar", texto: "«Eliminar» borra lo que ya no sirve. Si una pieza a aprobar o ya aprobada no tiene que salir, «Retirar» la baja: vuelve a Rechazadas y desde ahí la podés editar o eliminar." },
    { id: "nueva", texto: "«Diseñar una pieza» arma una nueva." },
  ],
});

export default function Publicaciones() {
  const { avisar } = useToast();
  const canales = useSesion().yo?.canales || [];
  const [datos, setDatos] = useState<MisPublicaciones | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [solapa, setSolapa] = useState("Todas");
  const [tipo, setTipo] = useState("");
  const [equipo, setEquipo] = useState<MisPublicaciones | null>(null);
  const [aEliminar, setAEliminar] = useState<Publicacion | null>(null);
  const [aRetirar, setARetirar] = useState<Publicacion | null>(null); // (2/12, Julián) confirmación de «Retirar»
  const [retirando, setRetirando] = useState(false);

  const cargar = useCallback(async () => {
    try {
      setDatos(await apiPublicar.mias());
      setError(null);
    } catch (e) {
      setError(e instanceof ErrorApi ? e.message : "No pude leer tus piezas.");
      setDatos({ piezas: [], grupos: {}, solapas: {}, eliminables: [] });
    }
  }, []);
  useEffect(() => {
    cargar();
  }, [cargar]);

  useEffect(() => {
    if (solapa === "Del equipo" && equipo === null) apiPublicar.delEquipo().then(setEquipo).catch(() => setEquipo({ piezas: [], grupos: {}, solapas: {}, eliminables: [] }));
  }, [solapa, equipo]);
  const ids = datos?.solapas[solapa] ?? [];
  const base = solapa === "Del equipo" ? equipo?.piezas ?? null : datos ? datos.piezas.filter((p) => solapa === "Todas" || ids.includes(p.id)) : null;
  const piezas = base ? base.filter((p) => !tipo || tipoDe(p) === tipo) : null;
  const tipos = Array.from(new Set((solapa === "Del equipo" ? equipo?.piezas ?? [] : datos?.piezas ?? []).map(tipoDe)));

  async function eliminar(p: Publicacion) {
    try {
      await apiPublicar.eliminar(p.id);
      avisar("Pieza eliminada.");
      setAEliminar(null);
      cargar();
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude eliminar la pieza.", "error");
    }
  }

  // (2/12, Julián) retirar: la pieza queda cancelada y pasa a Rechazadas, donde aparecen «Editar» y «Eliminar»
  async function retirar(p: Publicacion) {
    setRetirando(true);
    try {
      await apiPublicar.retirar(p.id);
      avisar("Pieza retirada: ya no va a salir. La encontrás en Rechazadas para editarla o eliminarla.");
      setARetirar(null);
      cargar();
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude retirar la pieza.", "error");
    } finally {
      setRetirando(false);
    }
  }

  return (
    <div className="pagina publicaciones">
      <Cabecera
        titulo="Mis publicaciones"
        subtitulo="Todo lo que diseñaste: en revisión, programado, publicado, borradores y pruebas."
        ayuda="publicaciones"
        acciones={
          <Link to="/publicar" className="boton primario" data-ayuda="publicaciones.nueva">
            <Icono nombre="mas" tam={16} /> Diseñar una pieza
          </Link>
        }
      />
      <div className="solapas pub-solapas" data-ayuda="publicaciones.solapas" role="tablist" aria-label="Estado de las piezas">
        {ORDEN.map((n) => {
          const cant = n === "Del equipo" ? (equipo ? equipo.piezas.length : null) : datos ? (n === "Todas" ? datos.piezas.length : (datos.solapas[n] || []).length) : null;
          return (
            <button key={n} role="tab" aria-selected={solapa === n} className={"solapa" + (solapa === n ? " activa" : "")} onClick={() => setSolapa(n)}>
              {n} {cant !== null && <span className="solapa-conteo">{cant}</span>}
            </button>
          );
        })}
      </div>
      <div className="pub-filtro-tipo chico">
        <label>
          Tipo{" "}
          <select value={tipo} onChange={(e) => setTipo(e.target.value)} aria-label="Filtrar por tipo de pieza">
            <option value="">todos</option>
            {tipos.map((t) => (
              <option key={t} value={t}>
                {nombreTipo(canales, t)}
              </option>
            ))}
          </select>
        </label>
        {solapa === "Del equipo" && <span className="suave">Lo que el resto del equipo mandó a aprobar, tiene aprobado o ya publicó, más lo que compartieron con «Compartir». Se ven y se guardan en un proyecto; no se retoman ni se borran.</span>}
      </div>
      {error && (
        <div className="aviso error">
          {error}{" "}
          <button type="button" className="boton chico" onClick={cargar}>
            Reintentar
          </button>
        </div>
      )}
      {piezas === null && (
        <div className="lista" aria-busy="true">
          {[1, 2, 3].map((i) => (
            <PublicacionEsqueleto key={i} />
          ))}
        </div>
      )}
      {piezas && piezas.length === 0 && !error && (
        <EstadoVacio
          titulo={solapa === "Todas" ? "Todavía no mandaste ninguna pieza" : "Nada acá por ahora"}
          texto={solapa === "Todas" ? "Las piezas nacen en el chat (el bot propone una y la mandás) o desde «Nueva pieza»." : "Cuando una pieza pase a este estado, va a aparecer acá."}
          accion={
            solapa === "Todas" ? (
              <Link className="boton primario" to="/chat">
                <Icono nombre="chat" /> Ir al chat
              </Link>
            ) : undefined
          }
        />
      )}
      <div className="lista">{piezas?.map((p) => <TarjetaPublicacion key={p.id} p={p} mostrarUsuario={solapa === "Del equipo"} onEliminar={() => setAEliminar(p)} onRetirar={() => setARetirar(p)} onCambio={cargar} />)}</div>
      {aRetirar && <ModalRetirar p={aRetirar} ocupado={retirando} onCerrar={() => setARetirar(null)} onConfirmar={() => retirar(aRetirar)} />}
      {aEliminar && (
        <Modal titulo="¿Eliminar esta pieza?" onCerrar={() => setAEliminar(null)} peligro>
          <p>
            <strong>{aEliminar.titulo || (aEliminar.texto || "").slice(0, 80) || aEliminar.canal_texto}</strong>
            <br />
            <span className="suave">
              {etiquetaCanal(aEliminar)} · {textoEstado(aEliminar.estado, aEliminar.estado_texto)}
            </span>
          </p>
          <p className="suave">Se borra del registro. No se puede deshacer.</p>
          <div className="acciones" style={{ justifyContent: "flex-end" }}>
            <button className="boton" onClick={() => setAEliminar(null)}>
              Cancelar
            </button>
            <button className="boton peligro" onClick={() => eliminar(aEliminar)}>
              <Icono nombre="tacho" /> Sí, eliminar
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}

/** (2/12, Julián) Confirmación de «Retirar»: la pieza deja de estar programada o a aprobar y pasa a cancelada (Rechazadas). */
export function ModalRetirar({ p, ocupado, onCerrar, onConfirmar }: { p: Publicacion; ocupado: boolean; onCerrar: () => void; onConfirmar: () => void }) {
  return (
    <Modal titulo="¿Retirar esta pieza?" onCerrar={onCerrar}>
      <p>
        <strong>{p.titulo || (p.texto || "").slice(0, 80) || p.canal_texto}</strong>
        <br />
        <span className="suave">
          {etiquetaCanal(p)} · {textoEstado(p.estado, p.estado_texto)}
          {p.fecha_programada ? ` · salía el ${fechaLegible(p.fecha_programada)}` : ""}
        </span>
      </p>
      <p className="suave">{p.estado === "a_aprobar" ? "Deja de esperar aprobación." : "Deja de estar programada: no va a salir."} Vuelve a Rechazadas, desde ahí la podés editar o eliminar.</p>
      <div className="acciones" style={{ justifyContent: "flex-end" }}>
        <button type="button" className="boton" onClick={onCerrar} disabled={ocupado}>
          Cancelar
        </button>
        <button type="button" className="boton peligro" onClick={onConfirmar} disabled={ocupado}>
          <Icono nombre="deshacer" /> {ocupado ? "Retirando…" : "Sí, retirar"}
        </button>
      </div>
    </Modal>
  );
}

export function descargarHtml(p: Publicacion) {
  const blob = new Blob([p.texto || ""], { type: "text/html;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `newsletter-${String(p.creado || "").slice(0, 10)}.html`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 10000);
}

/** Una pieza del registro, con o sin quién la hizo y con las acciones que se le pasen. */
export function TarjetaPublicacion({ p, mostrarUsuario = false, onEliminar, onRetirar, onCambio, acciones }: { p: Publicacion; mostrarUsuario?: boolean; onEliminar?: () => void; onRetirar?: () => void; onCambio?: () => void; acciones?: React.ReactNode }) {
  const esNewsletter = p.canal === "newsletter";
  // (2/11, Franco) «Compartir» como en Mis recortes: la dueña la muestra en «Del equipo» de las demás
  const [compartiendo, setCompartiendo] = useState(false);
  async function compartir() {
    setCompartiendo(true);
    try {
      const r = await apiPublicar.compartir(p.id, !p.compartido);
      avisar(r.compartido ? "Compartida con el equipo: aparece en «Del equipo» de las demás personas." : "Ya no está compartida.");
      onCambio?.();
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude cambiar el compartido.", "error");
    } finally {
      setCompartiendo(false);
    }
  }
  // (22/10, Franco: "la misma lógica para todo") «Guardar en un proyecto», igual que en Mis recortes: la carpeta donde está y el modal para elegir otra.
  const { avisar } = useToast();
  const proyectos = useProyectos();
  const canales = useSesion().yo?.canales || [];
  const carpeta = proyectos.carpetaDe("pieza", p.id);
  const [aProyecto, setAProyecto] = useState(false);
  return (
    <article className="tarjeta publicacion" aria-label={p.titulo || p.canal_texto}>
      <div className="publicacion-mini">
        {p.video_url ? <video src={p.video_url} preload="metadata" muted playsInline controls /> : (p.imagenes?.length ?? 0) >= 2 ? <Carrusel imagenes={p.imagenes!} nombre="Fotos del carrusel" /> : p.imagen_url ? <img src={p.imagen_url} alt="" loading="lazy" /> : <div className="mini-vacia" />}
      </div>
      <div className="publicacion-cuerpo">
        <div className="publicacion-meta">
          <ChipEstado estado={p.estado} texto={p.estado_texto} />
          <span>
            <Icono nombre={(canales.find((c) => c.clave === p.canal)?.icono as NombreIcono) || "megafono"} tam={14} /> {etiquetaCanal(p)}
            {p.formato && p.formato !== "cuadrado" && (!tipoInstagram(p) || tipoInstagram(p) === "posteo") ? ` · ${p.formato}` : ""}
          </span>
          <span className="suave">creada {fechaCreacion(p.creado)}</span>
          {/* (15/12, Beto) una de varias salidas de la misma pieza: las filas del grupo van seguidas en la lista */}
          {p.grupo && p.grupo_total && p.grupo_total > 1 && (
            <span className="pub-chip-grupo" title="La misma pieza mandada a varias salidas de una vez: se aprueban juntas">
              <Icono nombre="grilla" tam={12} /> misma pieza · {p.grupo_n} de {p.grupo_total}
            </span>
          )}
          {mostrarUsuario && (
            <span>
              por <strong>{p.propuesta_por || p.usuario}</strong>
            </span>
          )}
        </div>
        {p.titulo && (
          <h3>
            <Link to={`/publicaciones/${encodeURIComponent(p.id)}`} className="publicacion-titulo-link" title="Ver la pieza entera">
              {p.titulo}
            </Link>
          </h3>
        )}
        {esNewsletter ? <p className="suave chico">Newsletter · plantilla {p.plantilla || "mensual"}</p> : p.texto && <p className="publicacion-texto">{p.texto.slice(0, 220) + (p.texto.length > 220 ? "…" : "")}</p>}
        {p.texto_imagen && <p className="suave chico">Sobre la imagen: «{p.texto_imagen}»</p>}
        <div className="publicacion-detalle suave chico">
          {p.fecha_programada && (
            <span>
              <Icono nombre="calendario" tam={13} /> sale el {fechaLegible(p.fecha_programada)}
            </span>
          )}
          {p.aprobada_por && (
            <span>
              aprobó <strong>{p.aprobada_por}</strong> ({fechaCreacion(p.aprobada_en)})
            </span>
          )}
          {p.rechazada_por && (
            <span>
              rechazó <strong>{p.rechazada_por}</strong> ({fechaCreacion(p.rechazada_en)})
            </span>
          )}
          {p.nota && <span>nota: «{p.nota}»</span>}
          {p.cancelada_por && (
            <span>
              canceló <strong>{p.cancelada_por}</strong>
            </span>
          )}
          {p.error_texto && <span className="rojo">error: {p.error_texto}</span>}
        </div>
        <div className="acciones">
          {p.retomable &&
            (esNewsletter ? (
              <Link className="boton" data-ayuda="publicaciones.retomar" to={`/newsletter?borrador=${encodeURIComponent(p.id)}`} title={p.estado === "rechazada" ? "Abre el newsletter con la nota del rechazo arriba: corregilo y mandalo otra vez a aprobación" : p.estado === "cancelada" ? "Abre el newsletter: al guardar vuelve a ser borrador y lo mandás otra vez a aprobación" : undefined}>
                <Icono nombre="lapiz" /> {p.estado === "rechazada" || p.estado === "cancelada" ? "Editar" : "Retomar"}
              </Link>
            ) : (
              <Link className="boton" data-ayuda="publicaciones.retomar" to={`/publicar?borrador=${encodeURIComponent(p.id)}`} title={p.estado === "rechazada" ? "Abre la pieza con la nota del rechazo arriba: corregila y mandala otra vez a aprobación" : p.estado === "cancelada" ? "Abre la pieza: al guardar vuelve a ser borrador y la mandás otra vez a aprobación" : undefined}>
                <Icono nombre="lapiz" /> {p.estado === "rechazada" || p.estado === "cancelada" ? "Editar" : "Retomar"}
              </Link>
            ))}
          {p.ver_url && (
            <a className="boton" href={p.ver_url} target="_blank" rel="noreferrer">
              <Icono nombre="externo" /> Ver {p.canal === "wordpress" ? "la entrada" : "el posteo"}
            </a>
          )}
          {p.link_editar && (
            <a className="boton" href={p.link_editar} target="_blank" rel="noreferrer">
              <Icono nombre="externo" /> Abrir en WordPress
            </a>
          )}
          {esNewsletter && p.texto && (
            <button type="button" className="boton" onClick={() => descargarHtml(p)}>
              <Icono nombre="descargar" /> Descargar HTML
            </button>
          )}
          {acciones}
          {p.puede_compartir && (
            <button type="button" className="boton sutil" onClick={compartir} disabled={compartiendo} title={p.compartido ? "Dejar de mostrarla en «Del equipo»" : "Mostrarla en «Del equipo» para que otras personas la vean"}>
              <Icono nombre="usuarios" /> {compartiendo ? "…" : p.compartido ? "Dejar de compartir" : "Compartir"}
            </button>
          )}
          <button type="button" className="boton sutil" onClick={() => setAProyecto(true)} title={carpeta ? `Está en «${etiqueta(carpeta)}»; mover a otra carpeta` : "Guardar esta pieza en un proyecto"}>
            <Icono nombre="carpeta" /> {carpeta ? etiqueta(carpeta) : "Proyecto"}
          </button>
          {p.retirable && onRetirar && (
            <button type="button" className="boton peligro sutil" onClick={onRetirar} title={(p.estado === "a_aprobar" ? "Deja de esperar aprobación. " : "Deja de estar programada: no va a salir. ") + "Vuelve a Rechazadas, desde ahí la podés editar o eliminar"}>
              <Icono nombre="deshacer" /> Retirar
            </button>
          )}
          {p.eliminable && onEliminar && (
            <button type="button" className="boton peligro sutil" data-ayuda="publicaciones.eliminar" onClick={onEliminar}>
              <Icono nombre="tacho" /> Eliminar
            </button>
          )}
        </div>
      </div>
      {aProyecto && (
        <MoverA
          titulo="Guardar en un proyecto"
          que={`Pieza «${(p.titulo || p.texto || p.canal_texto || "").slice(0, 80)}»`}
          actualId={carpeta?.id}
          textoBoton="Guardar acá"
          onCerrar={() => setAProyecto(false)}
          onElegir={async (pid) => {
            try {
              await apiProyectos.agregarItem(pid, "pieza", p.id);
              await proyectos.recargar();
              avisar(`Guardado en «${proyectos.porId.get(pid)?.nombre || "la carpeta"}».`);
            } catch (e) {
              avisar(e instanceof ErrorApi ? e.message : "No pude guardarlo.", "error");
              throw e;
            }
          }}
        />
      )}
    </article>
  );
}
