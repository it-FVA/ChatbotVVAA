// Una pieza sola (4/11, Franco: «cuando quiero abrir una pieza que me comparten no se abre, me manda a Mis publicaciones y muere
// ahí»). /publicaciones/:id muestra la pieza en grande: la imagen o el video, el texto entero, el canal, el estado y quién la hizo.
// Si es de otra persona (llegó por un proyecto compartido o por «Del equipo») es solo lectura: se puede copiar el texto, bajar la
// imagen o «Usar como base», que abre Diseñar con una copia (la original no cambia). Si es propia, además «Retomar».
// (4/11) Con permiso «editar» (carpeta compartida para editar, o aprobador) aparece «Editar»: retoma la misma pieza, que sigue
// siendo de su dueña.
// (2/12, Julián) «Retirar» (la dueña o quien aprueba) baja una pieza a aprobar o aprobada en cola antes de que salga: queda cancelada
// y en la misma pantalla aparecen «Editar» y «Eliminar» como con una rechazada (eliminar sigue en Mis publicaciones).
import Carrusel from "../componentes/Carrusel";
import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { ErrorApi } from "../api";
import { apiPublicar } from "../apiPublicar";
import { apiPlantillas } from "../apiPlantillas";
import type { Plantilla } from "../tiposPlantillas";
import Modal from "../componentes/Modal";
import { etiquetaCanal, tipoInstagram, type Publicacion } from "../tiposPublicar";
import { useSesion } from "../App";
import { fechaCreacion, fechaLegible } from "../util/fechas";
import { conHashtags } from "../util/publicar";
import { Icono, type NombreIcono } from "../componentes/Iconos";
import { Hueso, Migas } from "../componentes/Comunes";
import Cabecera from "../componentes/Cabecera";
import ChipEstado from "../componentes/ChipEstado";
import { useToast } from "../componentes/Toasts";
import Presencia from "../componentes/Presencia";
import { usePresencia } from "../util/usePresencia";
import { etiqueta, useProyectos } from "../componentes/proyectos/ProyectosContexto";
import { descargarHtml, ModalRetirar } from "./Publicaciones";
import { descargarImagenRemota, descargarUrl, nombreArchivoPieza } from "../util/descargar";
import "../publicar.css";
import "../proyectos.css";

/** Corta en la última palabra entera y agrega «…». */
function recortar(t: string, n: number) {
  t = t.trim();
  if (t.length <= n) return t;
  const corte = t.slice(0, n);
  const espacio = corte.lastIndexOf(" ");
  return (espacio > n * 0.6 ? corte.slice(0, espacio) : corte).replace(/[\s,.;:]+$/, "") + "…";
}

/** Lo que manda la vista de Proyectos al abrir un ítem, para que las migas vuelvan a esa carpeta. */
export interface DesdeCarpeta {
  desde?: { id: string; nombre: string };
}

export default function PiezaVer() {
  const { id = "" } = useParams();
  const nav = useNavigate();
  const loc = useLocation();
  const { avisar } = useToast();
  const { yo } = useSesion();
  const canales = yo?.canales || [];
  const proyectos = useProyectos();
  const [p, setP] = useState<Publicacion | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [sinImagen, setSinImagen] = useState(false); // la URL de la imagen no carga (sacada del banco, por ejemplo)
  const [aRetirar, setARetirar] = useState(false); // (2/12, Julián) confirmación de «Retirar»
  const [retirando, setRetirando] = useState(false);
  const presentes = usePresencia("pieza", id, "mira"); // (5/11) quién más la está mirando o editando
  // (14/12, weekly) plantillas de campaña: «Aplicar plantilla» recompone la pieza con el diseño fijo; «Guardar como plantilla» (aprobadores)
  const [plantillas, setPlantillas] = useState<Plantilla[]>([]);
  const [aAplicar, setAAplicar] = useState(false);
  const [aGuardar, setAGuardar] = useState(false);
  const [descargando, setDescargando] = useState<1 | 2 | null>(null); // (15/12, Beto) «Descargar JPG» a 1080 o 2160

  useEffect(() => {
    let vivo = true;
    setP(null);
    setError(null);
    apiPublicar
      .una(id)
      .then((x) => vivo && setP(x))
      .catch((e) => vivo && setError(e instanceof ErrorApi ? e.message : "No pude abrir la pieza."));
    apiPlantillas
      .listar(true)
      .then((l) => vivo && setPlantillas(l.plantillas))
      .catch(() => {});
    return () => {
      vivo = false;
    };
  }, [id]);

  // Migas: la carpeta desde la que se abrió (o la carpeta donde está), si no «Mis publicaciones»
  const desde = (loc.state as DesdeCarpeta | null)?.desde;
  const carpeta = desde ? { id: desde.id, nombre: desde.nombre } : (() => {
    const c = proyectos.carpetaDe("pieza", id);
    return c ? { id: c.id, nombre: etiqueta(c) } : null;
  })();
  const titulo = p ? p.titulo || recortar((p.texto || "").split("\n")[0], 70) || p.canal_texto || "Pieza" : "Pieza";
  // una carpeta de otra persona cuelga de «Compartidos conmigo», como en la vista de carpetas
  const raiz = carpeta && proyectos.porId.get(carpeta.id)?.permiso !== "dueño" && proyectos.porId.has(carpeta.id) ? { texto: "Compartidos conmigo", a: "/compartidos" } : { texto: "Proyectos", a: "/proyectos" };
  const migas = carpeta ? [raiz, { texto: carpeta.nombre, a: `/proyectos/${carpeta.id}` }, { texto: titulo }] : [{ texto: "Mis publicaciones", a: "/publicaciones" }, { texto: titulo }];
  const volver = carpeta ? `/proyectos/${carpeta.id}` : "/publicaciones";

  if (error)
    return (
      <div className="pagina">
        <Migas pasos={migas} />
        <div className="aviso error">{error}</div>
        <Link className="boton" to={volver}>
          <Icono nombre="flechaIzq" /> Volver
        </Link>
      </div>
    );
  if (!p)
    return (
      <div className="pagina pieza-ver" aria-busy="true">
        <Hueso ancho={220} alto={14} />
        <div className="pieza-ver-grilla" style={{ marginTop: 16 }}>
          <Hueso ancho="100%" alto={360} radio={12} />
          <div>
            <Hueso ancho="60%" alto={24} />
            <Hueso ancho="100%" alto={14} style={{ marginTop: 16 }} />
            <Hueso ancho="90%" alto={14} style={{ marginTop: 8 }} />
            <Hueso ancho="70%" alto={14} style={{ marginTop: 8 }} />
          </div>
        </div>
      </div>
    );

  const propia = p.propia !== false;
  // (4/11) con permiso «editar» (carpeta compartida para editar, o aprobador) se edita la misma pieza, como la dueña
  const edita = propia || p.permiso === "editar";
  const esNewsletter = p.canal === "newsletter";
  const autor = p.propuesta_por || p.usuario || "otra persona";
  const icono = (canales.find((c) => c.clave === p.canal)?.icono as NombreIcono) || "megafono";
  // (14/12) plantillas: solo piezas de foto en Instagram o Facebook que todavía se pueden cambiar
  const esRedFoto = (p.canal === "instagram" || p.canal === "facebook") && !p.video_url;
  const admitePlantilla = edita && esRedFoto && ["borrador", "prueba", "rechazada", "cancelada", "a_aprobar", "pendiente"].includes(p.estado);
  const plantillaUsada = p.plantilla_id ? plantillas.find((x) => x.id === p.plantilla_id) ?? null : null;
  const puedeGuardarPlantilla = !!(yo?.rol.aprueba || yo?.rol.admin) && esRedFoto;
  // (15/12, Beto) descargar la pieza en JPG: si la pieza guarda su diseño (foto original + frase/logo), la API la compone de nuevo a 1080
  // o 2160; si no (una pieza vieja, la foto sola, un carrusel), se baja la imagen publicada tal cual
  const g = p.pieza;
  const unaFoto = !!p.imagen_url && !p.video_url && (p.imagenes?.length ?? 0) < 2;
  const recompone = esRedFoto && unaFoto && !!g?.imagen_url && g.usar_compuesta !== false && (!!g.texto_imagen?.trim() || (!!g.logo && g.logo !== "Sin logo"));
  async function descargarJpg(escala: 1 | 2) {
    if (!p || descargando) return;
    setDescargando(escala);
    const nombre = nombreArchivoPieza(p.titulo || p.texto_imagen || p.texto || "pieza", g?.formato || p.formato, escala);
    try {
      if (recompone && g) {
        const { url } = await apiPublicar.componerConAviso({
          imagen_url: g.imagen_url, texto_imagen: g.texto_imagen ?? "", firma: g.firma, formato: g.formato || p.formato || "cuadrado", tipografia: g.tipografia, peso: g.peso ?? "normal",
          posicion: g.posicion ?? "centro", alineacion: g.alineacion ?? "centro", logo: g.logo, posicion_logo: g.posicion_logo ?? "abajo derecha", color: g.color, tamano: g.tamano,
          subtitulo: g.subtitulo, encuadre: g.encuadre, acercamiento: g.acercamiento, velo_auto: g.velo_auto, escala,
        });
        descargarUrl(url, nombre);
        window.setTimeout(() => URL.revokeObjectURL(url), 10_000);
      } else if (p.imagen_url) {
        const bajo = await descargarImagenRemota(p.imagen_url, nombre);
        if (!bajo) avisar("La imagen se abrió en otra pestaña: guardala desde ahí.", "info");
      }
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude armar la pieza para descargar.", "error");
    } finally {
      setDescargando(null);
    }
  }

  // (2/12, Julián) retirar: la pieza queda cancelada; la API devuelve la pieza decorada y la pantalla se refresca con ella
  async function retirar() {
    if (!p) return;
    setRetirando(true);
    try {
      const nueva = await apiPublicar.retirar(p.id);
      setP({ ...p, ...nueva });
      setARetirar(false);
      avisar("Pieza retirada: ya no va a salir. Está en Mis publicaciones → Rechazadas; desde acá la podés editar.");
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude retirar la pieza.", "error");
    } finally {
      setRetirando(false);
    }
  }
  // (2/12, Julián) el texto como sale: con los hashtags de la pieza al final en Instagram y Facebook. Una pieza ya mandada los trae
  // unidos en `texto` (no se repiten); un borrador los tiene aparte en `pieza.hashtags`.
  const textoCompleto = conHashtags(p.texto || "", p.pieza?.hashtags, p.canal);
  const soloHashtags = textoCompleto.length > (p.texto || "").trimEnd().length ? textoCompleto.slice((p.texto || "").trimEnd().length).trimStart() : "";

  async function copiarTexto() {
    try {
      await navigator.clipboard.writeText(textoCompleto);
      avisar("Texto copiado.");
    } catch {
      avisar("No pude copiar: seleccioná el texto y copialo a mano.", "error");
    }
  }

  return (
    <div className="pagina pieza-ver">
      <Cabecera arriba={<Migas pasos={migas} />} titulo={titulo} className="pieza-ver-cabecera">
          <div className="publicacion-meta">
            <span>
              <Icono nombre={icono} tam={14} /> {etiquetaCanal(p)}
              {p.formato && p.formato !== "cuadrado" && (!tipoInstagram(p) || tipoInstagram(p) === "posteo") ? ` · ${p.formato}` : ""}
            </span>
            <ChipEstado estado={p.estado} texto={p.estado_texto} />
            <span className="suave">creada {fechaCreacion(p.creado)}</span>
            {!propia && !edita && (
              <span className="chip suave" title="Es de otra persona: la podés ver y usar como base, no cambiarla.">
                <Icono nombre="compartir" tam={12} /> de {autor} · solo lectura
              </span>
            )}
            {!propia && edita && (
              <span className="chip suave" title="Es de otra persona y la compartieron con vos para editar: los cambios quedan en la misma pieza, que sigue siendo suya.">
                <Icono nombre="compartir" tam={12} /> de {p.usuario || autor} · podés editarla
              </span>
            )}
          </div>
          <Presencia presentes={presentes} />
      </Cabecera>

      <div className="pieza-ver-grilla">
        <div className={"pieza-ver-medio" + (p.formato === "historia" || p.formato === "vertical" || p.formato === "retrato" || p.formato === "reel" ? " vertical" : "") + (esNewsletter ? " newsletter" : "")}>
          {esNewsletter && p.texto ? (
            // (3/12, Julián vía Franco) el newsletter se ve acá mismo, como en Aprobación: `texto` ya es el HTML completo.
            // Antes mostraba «Sin imagen» y quien tenía la carpeta con solo ver (Lizzie) no tenía forma de verlo.
            <iframe className="aprobar-iframe pieza-ver-iframe" title="Vista previa del newsletter" sandbox="" srcDoc={p.texto} />
          ) : p.video_url ? (
            <video src={p.video_url} controls playsInline preload="metadata" />
          ) : (p.imagenes?.length ?? 0) >= 2 ? (
            <Carrusel imagenes={p.imagenes!} nombre="Fotos del carrusel" />
          ) : p.imagen_url && !sinImagen ? (
            <a href={p.imagen_url} target="_blank" rel="noreferrer" title="Abrir la imagen en tamaño real">
              <img src={p.imagen_url} alt={p.texto_imagen || ""} onError={() => setSinImagen(true)} />
            </a>
          ) : (
            <div className="pieza-ver-sin">
              <Icono nombre={icono} tam={42} />
              <span className="suave chico">{sinImagen ? "La imagen no carga (puede que la hayan sacado del banco)" : "Sin imagen"}</span>
            </div>
          )}
        </div>

        <div className="pieza-ver-cuerpo">
          {esNewsletter ? (
            <p className="suave">
              Newsletter · plantilla {p.plantilla || "mensual"}. Lo que se ve a la izquierda es el mail tal cual quedaría. La plataforma no lo manda: aprobado, se baja el HTML
              y se arma en Perfit.
            </p>
          ) : (
            textoCompleto && (
              <div className="pieza-ver-texto">
                {p.texto}
                {soloHashtags && <span className="suave">{(p.texto ? "\n\n" : "") + soloHashtags}</span>}
              </div>
            )
          )}
          {p.texto_imagen && (
            <p className="suave chico">
              Sobre la imagen: <strong>{p.texto_imagen}</strong>
            </p>
          )}
          {/* (15/12, Beto) el texto alternativo que viaja a Instagram (posteo y carrusel) y a Facebook; se edita al retomar la pieza, en el paso 1 */}
          {p.alt && (
            <p className="suave chico">
              Texto alternativo: <strong>{p.alt}</strong>
            </p>
          )}
          <dl className="detalle-datos">
            {p.grupo && p.grupo_total && p.grupo_total > 1 && (
              <>
                <dt>Salidas</dt>
                <dd>
                  {p.grupo_salida || etiquetaCanal(p)}, la {p.grupo_n} de {p.grupo_total} de la misma pieza (se aprueban juntas)
                </dd>
              </>
            )}
            <dt>De</dt>
            <dd>{propia ? "vos" : autor}</dd>
            {p.editada_por && (
              <>
                <dt>Editó</dt>
                <dd>{p.editada_por === yo?.usuario ? "vos" : p.editada_por}</dd>
              </>
            )}
            {p.fecha_programada && (
              <>
                <dt>Sale</dt>
                <dd>{fechaLegible(p.fecha_programada)}</dd>
              </>
            )}
            {p.aprobada_por && (
              <>
                <dt>Aprobó</dt>
                <dd>
                  {p.aprobada_por} ({fechaCreacion(p.aprobada_en)})
                </dd>
              </>
            )}
            {p.rechazada_por && (
              <>
                <dt>Rechazó</dt>
                <dd>
                  {p.rechazada_por} ({fechaCreacion(p.rechazada_en)})
                </dd>
              </>
            )}
            {p.corregida_por && (
              <>
                <dt>Corrigió</dt>
                <dd>{p.corregida_por === yo?.usuario ? "vos" : p.corregida_por}</dd>
              </>
            )}
            {p.nota && (
              <>
                <dt>Nota</dt>
                <dd>{p.nota}</dd>
              </>
            )}
            {p.plantilla_id && (
              <>
                <dt>Plantilla</dt>
                <dd>{plantillaUsada ? `${plantillaUsada.nombre}${plantillaUsada.proyecto_nombre ? ` (${plantillaUsada.proyecto_nombre})` : ""}${plantillaUsada.activa ? "" : " · desactivada"}` : "una plantilla que ya no está"}</dd>
              </>
            )}
            {carpeta && (
              <>
                <dt>Carpeta</dt>
                <dd>
                  <Link to={`/proyectos/${carpeta.id}`}>{carpeta.nombre}</Link>
                </dd>
              </>
            )}
          </dl>

          <div className="acciones">
            {edita && p.retomable && (
              <Link
                className="boton primario"
                to={esNewsletter ? `/newsletter?borrador=${encodeURIComponent(p.id)}` : `/publicar?borrador=${encodeURIComponent(p.id)}`}
                title={p.estado === "rechazada" ? "Abre la pieza con la nota del rechazo arriba. Cuando termines de corregirla, la volvés a mandar a aprobación." : undefined}
              >
                <Icono nombre="lapiz" /> {p.estado === "rechazada" || p.estado === "cancelada" || !propia ? "Editar" : "Retomar"}
              </Link>
            )}
            {!esNewsletter && (
              <button type="button" className={"boton" + (edita && p.retomable ? "" : " primario")} onClick={() => nav(`/publicar?base=${encodeURIComponent(p.id)}`)} title="Abre Diseñar con una copia de esta pieza: la original no cambia">
                <Icono nombre="mas" /> Usar como base
              </button>
            )}
            {esNewsletter && p.texto && (
              <button type="button" className="boton" onClick={() => descargarHtml(p)}>
                <Icono nombre="descargar" /> Descargar HTML
              </button>
            )}
            {!esNewsletter && textoCompleto && (
              <button type="button" className="boton" onClick={copiarTexto}>
                <Icono nombre="check" /> Copiar el texto
              </button>
            )}
            {unaFoto && !sinImagen && (
              <>
                <button type="button" className="boton" onClick={() => descargarJpg(1)} disabled={descargando !== null} title={recompone ? "El JPG tal cual se publica, 1080 px de ancho" : "La imagen publicada, tal cual"}>
                  <Icono nombre="descargar" /> {descargando === 1 ? "Armando…" : recompone ? "JPG 1080" : "Bajar la imagen"}
                </button>
                {recompone && (
                  <button type="button" className="boton" onClick={() => descargarJpg(2)} disabled={descargando !== null} title="El JPG al doble de tamaño (2160 px de ancho), para imprimir o retocar">
                    <Icono nombre="descargar" /> {descargando === 2 ? "Armando…" : "JPG 2160"}
                  </button>
                )}
              </>
            )}
            {admitePlantilla && plantillas.some((x) => x.activa && x.canales.includes(p.canal)) && (
              <button type="button" className="boton" onClick={() => setAAplicar(true)} title="Recompone esta pieza con el diseño fijo de una plantilla de campaña; la foto, el texto y la fecha quedan">
                <Icono nombre="imagen" /> Aplicar plantilla
              </button>
            )}
            {puedeGuardarPlantilla && (
              <button type="button" className="boton sutil" onClick={() => setAGuardar(true)} title="Crea una plantilla de campaña con el diseño de esta pieza (tipografía, formato, logo, firma…)">
                <Icono nombre="mas" /> Guardar como plantilla
              </button>
            )}
            {p.ver_url && (
              <a className="boton sutil" href={p.ver_url} target="_blank" rel="noreferrer">
                <Icono nombre="externo" /> Ver {p.canal === "wordpress" ? "la entrada" : "el posteo"}
              </a>
            )}
            {p.retirable && (
              <button type="button" className="boton peligro sutil" onClick={() => setARetirar(true)} title={(p.estado === "a_aprobar" ? "Deja de esperar aprobación. " : "Deja de estar programada: no va a salir. ") + "Vuelve a Rechazadas, desde ahí la podés editar o eliminar"}>
                <Icono nombre="deshacer" /> Retirar
              </button>
            )}
            <Link className="boton sutil" to={volver}>
              <Icono nombre="flechaIzq" /> Volver
            </Link>
          </div>
        </div>
      </div>
      {aRetirar && <ModalRetirar p={p} ocupado={retirando} onCerrar={() => setARetirar(false)} onConfirmar={retirar} />}
      {aAplicar && (
        <ModalAplicarPlantilla
          p={p}
          plantillas={plantillas.filter((x) => x.activa && x.canales.includes(p.canal))}
          onCerrar={() => setAAplicar(false)}
          onAplicada={(nueva, mensaje) => {
            setP({ ...p, ...nueva });
            setAAplicar(false);
            avisar(mensaje);
          }}
        />
      )}
      {aGuardar && (
        <ModalGuardarPlantilla
          p={p}
          carpeta={carpeta}
          onCerrar={() => setAGuardar(false)}
          onGuardada={(pl) => {
            setPlantillas((l) => [...l, pl]);
            setAGuardar(false);
            avisar(`Plantilla «${pl.nombre}» creada. Se administra en Gestión → Plantillas.`);
          }}
        />
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
// (14/12, weekly) «Aplicar plantilla»: elegir una plantilla de campaña del canal y recomponer la pieza con su diseño fijo.
export function ModalAplicarPlantilla({ p, plantillas, onCerrar, onAplicada }: { p: Publicacion; plantillas: Plantilla[]; onCerrar: () => void; onAplicada: (nueva: Publicacion, mensaje: string) => void }) {
  const [elegida, setElegida] = useState(plantillas[0]?.id ?? "");
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pl = plantillas.find((x) => x.id === elegida);
  async function aplicar() {
    if (!pl) return;
    setOcupado(true);
    setError(null);
    try {
      const r = await apiPlantillas.aplicar(p.id, pl.id);
      onAplicada(r.pieza, [r.mensaje, ...r.avisos].join(" "));
    } catch (e) {
      setError(e instanceof ErrorApi ? e.message : "No pude aplicar la plantilla.");
    } finally {
      setOcupado(false);
    }
  }
  return (
    <Modal titulo="Aplicar una plantilla" onCerrar={onCerrar}>
      <p className="suave">La foto, el texto, la frase y la fecha de la pieza quedan; el resto del diseño pasa a ser el de la plantilla.{p.estado === "a_aprobar" || p.estado === "pendiente" ? " Como ya está mandada, la imagen se vuelve a componer y subir." : ""}</p>
      <label>
        Plantilla
        <select value={elegida} onChange={(e) => setElegida(e.target.value)} aria-label="Plantilla">
          {plantillas.map((x) => (
            <option key={x.id} value={x.id}>
              {x.nombre}
              {x.proyecto_nombre ? ` · ${x.proyecto_nombre}` : ""}
            </option>
          ))}
        </select>
      </label>
      {pl?.descripcion && <p className="suave chico">{pl.descripcion}</p>}
      {pl && <p className="suave chico">Vos ponés: {pl.variables.join(", ")}. Lo fija la plantilla: {[pl.parametros.formato?.[p.canal], pl.parametros.tipografia, pl.parametros.peso, pl.parametros.logo].filter(Boolean).join(", ")}.</p>}
      {error && <div className="aviso error chico">{error}</div>}
      <div className="acciones" style={{ justifyContent: "flex-end" }}>
        <button type="button" className="boton" onClick={onCerrar} disabled={ocupado}>
          Cancelar
        </button>
        <button type="button" className="boton primario" onClick={aplicar} disabled={ocupado || !pl}>
          <Icono nombre="check" /> {ocupado ? "Aplicando…" : "Aplicar"}
        </button>
      </div>
    </Modal>
  );
}

// (14/12, weekly) «Guardar como plantilla»: el diseño de esta pieza pasa a ser el fijo de una plantilla nueva (solo aprobadores y admins).
export function ModalGuardarPlantilla({ p, carpeta, onCerrar, onGuardada }: { p: Publicacion; carpeta: { id: string; nombre: string } | null; onCerrar: () => void; onGuardada: (pl: Plantilla) => void }) {
  const [nombre, setNombre] = useState(carpeta?.nombre || p.titulo || "");
  const [descripcion, setDescripcion] = useState("");
  const [porDefecto, setPorDefecto] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function guardar() {
    setOcupado(true);
    setError(null);
    try {
      onGuardada(await apiPlantillas.desdePieza(p.id, { nombre, descripcion: descripcion || null, proyecto_id: carpeta?.id || null, por_defecto: porDefecto && !!carpeta }));
    } catch (e) {
      setError(e instanceof ErrorApi ? e.message : "No pude guardar la plantilla.");
    } finally {
      setOcupado(false);
    }
  }
  return (
    <Modal titulo="Guardar como plantilla" onCerrar={onCerrar}>
      <p className="suave">La tipografía, el formato, el logo, la firma y las posiciones de esta pieza quedan fijos en una plantilla nueva. Las variables (foto, texto, frase, fecha y canal) se ajustan después en Gestión → Plantillas.</p>
      <label>
        Nombre
        <input value={nombre} onChange={(e) => setNombre(e.target.value)} maxLength={80} aria-label="Nombre de la plantilla" />
      </label>
      <label>
        Descripción <span className="suave chico">(opcional)</span>
        <input value={descripcion} onChange={(e) => setDescripcion(e.target.value)} maxLength={300} />
      </label>
      <p className="suave chico">Campaña: {carpeta ? carpeta.nombre : "ninguna (plantilla general); se puede cambiar después"}.</p>
      {carpeta && (
        <label className="casilla">
          <input type="checkbox" checked={porDefecto} onChange={(e) => setPorDefecto(e.target.checked)} /> Plantilla por defecto de esta campaña (Diseñar la propone sola)
        </label>
      )}
      {error && <div className="aviso error chico">{error}</div>}
      <div className="acciones" style={{ justifyContent: "flex-end" }}>
        <button type="button" className="boton" onClick={onCerrar} disabled={ocupado}>
          Cancelar
        </button>
        <button type="button" className="boton primario" onClick={guardar} disabled={ocupado || !nombre.trim()}>
          <Icono nombre="check" /> {ocupado ? "Guardando…" : "Guardar"}
        </button>
      </div>
    </Modal>
  );
}
