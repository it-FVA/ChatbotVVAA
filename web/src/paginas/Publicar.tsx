// Publicar (22/10, fase 3): el formulario de tres pasos, con un paso visible a la vez y el resumen de los
// anteriores, la vista previa en vivo (la foto con la frase se compone en la API: POST /publicar/componer) y UN botón principal según
// el rol: «Enviar a aprobación» para todos los roles (desde el 5/11 nadie publica directo, ni aprobadores ni admins); secundarios «Ver simulado» y «Guardar
// borrador». Entra desde «Nueva pieza», desde el chat (la pieza propuesta llega en location.state), desde un recorte (?recorte=<id>)
// y desde un borrador (?borrador=<id>). Las reglas de negocio están en la API (api/publicar_rutas.py); acá solo se repiten para
// deshabilitar botones a tiempo.
import Cabecera from "../componentes/Cabecera";
import { definirAyuda } from "../ayuda/registro";
import { fechaCreacion, fechaIsoDe, fechaLegible, manana } from "../util/fechas";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { api, ErrorApi } from "../api";
import type { Recorte } from "../tipos";
import { apiChat } from "../apiChat";
import { apiPublicar } from "../apiPublicar";
import { apiPlantillas } from "../apiPlantillas";
import type { Plantilla } from "../tiposPlantillas";
import type { FotoBanco, Pieza } from "../tiposChat";
import { claveSalida, etiquetaSalida, NOMBRE_TIPO_INSTAGRAM, SALIDAS_FOTO, tipoFacebook, tipoInstagram, tipoInstagramValido, type FotoDiseno, type OpcionesPublicar, type PiezaForm, type RespuestaAprobacion, type RespuestaEnvio, type SalidaForm, type TipoInstagram } from "../tiposPublicar";
import { altPropuesto, aviso as textoAviso, conHashtags, conPlantilla, desdeGuardada, desdePropuesta, desdeRecorte, formularioVacio, salidasLimpias } from "../util/publicar";
import VistaPrevia, { type DatosPrevia } from "../componentes/VistaPrevia";
import Encuadre from "../componentes/Encuadre";
import Modal from "../componentes/Modal";
import { Icono } from "../componentes/Iconos";
import { AvisoBanco, Hueso } from "../componentes/Comunes";
import SubirVideo from "../componentes/SubirVideo";
import { descargarUrl, nombreArchivoPieza } from "../util/descargar";
import { useToast } from "../componentes/Toasts";
import Presencia from "../componentes/Presencia";
import ConflictoGuardado, { esConflictoDeVersion } from "../componentes/ConflictoGuardado";
import { usePresencia } from "../util/usePresencia";
import "../publicar.css";

// (2/11) qué se diseña en cada canal, en una línea (Alberto: cada canal con su particularidad)
const AYUDA_CANAL: Record<string, string> = {
  facebook: "Un posteo en la página: foto con la frase y el texto. Lo publica quien aprueba, y se puede programar.",
  wordpress: "Una entrada del blog en viviragradecidos.org: título, texto (puede ser largo) y foto destacada. La publica quien aprueba, o la programa para un día.",
  youtube: "Un recorte de video de Mis recortes, con título y descripción. Sube como privado y se revisa en YouTube Studio.",
};

// (5/11, Franco) Instagram son tres entradas del menú, cada una con su formulario acotado
const AYUDA_INSTAGRAM: Record<TipoInstagram, string> = {
  posteo: "Una foto cuadrada o vertical con la frase encima, y su caption. Lo publica quien aprueba, y se puede programar.",
  reel: "Un video (un recorte de Mis recortes o uno que subas) con su caption. Sale como reel. Lo publica quien aprueba.",
  historia: "Una foto vertical con la frase encima, o un video vertical. No lleva caption y dura 24 horas. Lo publica quien aprueba.",
};

// (14/12) Facebook son dos entradas: Posteo e Historia (la Page Stories API; el conector publicar_facebook_historia ya existía).
const AYUDA_FACEBOOK: Record<string, string> = {
  posteo: AYUDA_CANAL.facebook,
  historia: "Una foto vertical con la frase encima, o un video vertical, como historia de la página. No lleva texto y dura 24 horas. La publica la cola a su hora.",
};

/** El `?tipo=` del menú se traduce a lo que ya existe en la pieza (formato, vfmt y si hay video): `tipo` no es un campo nuevo.
 *  (14/12) Vale también para Facebook (posteo | historia). */
function aplicarTipo(x: PiezaForm, t: TipoInstagram): PiezaForm {
  if (t === "posteo") return { ...x, video_url: null, video_formato: null, vfmt: "reel", formato: x.formato === "vertical" || x.formato === "retrato" ? x.formato : "cuadrado" };
  if (t === "reel") return { ...x, formato: "vertical", vfmt: "reel" };
  return x.video_url ? { ...x, vfmt: "historia", formato: "historia" } : { ...x, formato: "historia", vfmt: "reel" };
}

/** (4/11) El rechazo de la pieza que se está corrigiendo, para mostrarlo arriba del formulario. */
type Rechazo = { por: string; en: string | null; nota: string | null };

type Resultado = { tipo: "aprobacion"; r: RespuestaAprobacion } | { tipo: "envio"; r: RespuestaEnvio; modo: "real" | "simulado" } | { tipo: "borrador"; id: string; mensaje: string; cambios?: boolean };

// (5/11, Franco) Ayuda de esta pantalla: de acá sale la guía interactiva («¿Cómo se usa?»). Cada id es un data-ayuda="disenar.<id>" en el JSX.
definirAyuda("disenar", {
  titulo: "Diseñar",
  que: "Armás la pieza de un canal. Diseñar no publica: toda pieza va a aprobación. Por canal:",
  lista: [
    "Instagram · Posteo: foto con la frase y caption.",
    "Instagram · Reel: un video, con caption.",
    "Instagram · Historia: foto o video, sin texto, 24 horas.",
    "Facebook: foto con la frase y el texto.",
    "Blogpost: título, texto largo y foto destacada.",
    "YouTube: un recorte, con título. Sube privado.",
    "Email: es el Newsletter.",
  ],
  pasos: [
    { id: "canal", texto: "El canal se elige en la barra.", titulo: "Canal" },
    { id: "presencia", texto: "Acá ves si otra persona mira o edita esta pieza.", titulo: "Quién más está acá" },
    { id: "texto", texto: "Título, texto y hashtags." },
    { id: "foto", texto: "Elegí foto (banco, compu o link), varias fotos (carrusel) o video (recorte o propio)." },
    { id: "cuando", texto: "Elegí cuándo sale y «Enviar a aprobación», o «Guardar borrador» para seguir luego." },
    { id: "previa", texto: "Mirá la vista previa." },
  ],
});

/** Qué pasa con la pieza cuando el canal no está en real (modo_real del registro de canales). */
// (5/11, Franco) el paso 2 se llama siempre igual; antes cambiaba según lo elegido
const TITULO_PASO_2 = "Qué va en la pieza";
type Camino = "elegir" | "foto" | "varias" | "video";
const MAX_FOTOS = 10; // (5/11, Franco) un carrusel lleva de 2 a 10 fotos
const MIN_FOTOS = 2;
const FOTOS_BANCO_CARRUSEL = 12; // (22/12) resultados del banco al armar un carrusel (el tope de GET /banco)

const TEXTO_NO_REAL: Record<string, string> = {
  simulado: "Este canal está en modo de prueba: la pieza se arma pero no sale de verdad.",
  apagado: "Este canal está apagado: la pieza se arma y queda guardada, pero no sale.",
  borrador: "La entrada queda como borrador en WordPress: no se publica sola.",
  privado: "El video sube a YouTube como privado: lo publica quien administra el canal.",
};

export default function Publicar() {
  const [params] = useSearchParams();
  const loc = useLocation();
  const { avisar } = useToast();
  const navParent = useNavigate();
  const [versionBorrador, setVersionBorrador] = useState<string | null>(null); // (5/11) resultado.guardado_en del borrador que se retomó
  const [recarga, setRecarga] = useState(0); // (5/11) «Recargar y ver sus cambios»: vuelve a pedir el borrador y arma el formulario de nuevo
  const [op, setOp] = useState<OpcionesPublicar | null>(null);
  const [form, setForm] = useState<PiezaForm | null>(null);
  const [origen, setOrigen] = useState<"chat" | "recorte" | "borrador" | "copia" | "nueva">("nueva");
  const [copiaDe, setCopiaDe] = useState<string | null>(null); // (4/11) de quién es la pieza que se usa como base
  const [duenaDe, setDuenaDe] = useState<string | null>(null); // (4/11) de quién es el borrador ajeno que se edita en colaboración
  const [rechazo, setRechazo] = useState<Rechazo | null>(null); // (4/11) la pieza que se corrige fue rechazada: quién y con qué nota
  const [cancelada, setCancelada] = useState<string | null>(null); // (18/11) la pieza que se retoma estaba aprobada y alguien la canceló
  const [plantillas, setPlantillas] = useState<Plantilla[]>([]); // (14/12) las plantillas de campaña activas
  const [sugerida, setSugerida] = useState<{ id: string; nombre: string } | null>(null); // (14/12) la plantilla por defecto de la campaña de la pieza
  const [error, setError] = useState<string | null>(null);

  // 1) opciones; 2) el formulario según de dónde se entra
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const o = await apiPublicar.opciones();
        if (!vivo) return;
        setOp(o);
        // (14/12) las plantillas de campaña; si la API no las tiene (migración sin correr), la pantalla sigue sin selector
        apiPlantillas
          .listar()
          .then((l) => vivo && setPlantillas(l.plantillas.filter((x) => x.activa)))
          .catch(() => {});
        // (4/11) ?base=<id>: «Usar como base» desde una pieza (propia o compartida): el formulario arranca con una copia y al
        // guardar se crea una pieza nueva de quien la usa; la original no cambia
        const base = params.get("base");
        const borrador = params.get("borrador") || base;
        const recorte = params.get("recorte");
        const pieza = (loc.state as { pieza?: Pieza } | null)?.pieza;
        if (borrador) {
          const p = await apiPublicar.una(borrador);
          if (!vivo) return;
          // (4/11) una pieza ajena con permiso «editar» (por una carpeta compartida) se retoma igual que una propia: es la misma
          const colabora = !base && p.propia === false && p.permiso === "editar";
          setDuenaDe(colabora ? p.usuario || "otra persona" : null);
          // (4/11) una rechazada se corrige en el mismo lugar: la nota del rechazo queda a la vista mientras se corrige
          setRechazo(!base && (p.propia !== false || colabora) && p.rechazada_por && (p.estado === "rechazada" || p.estado === "borrador") ? { por: p.rechazada_por, en: p.rechazada_en, nota: p.nota } : null);
          if (base || (p.propia === false && !colabora)) {
            setCopiaDe(p.propia === false ? p.propuesta_por || p.usuario || "otra persona" : null);
            setForm({ ...desdeGuardada(p.pieza || {}, o), borrador_id: null });
            setOrigen("copia");
          } else if ((p.estado !== "borrador" && p.estado !== "rechazada" && p.estado !== "cancelada") || !p.pieza) {
            setError(p.estado === "prueba" ? "Esto fue una prueba, no un borrador: se abre el formulario con sus datos; si lo guardás, queda como borrador nuevo." : "Esa pieza ya no es un borrador: se abre el formulario con sus datos, pero al guardar se crea una pieza nueva.");
            setForm({ ...desdeGuardada(p.pieza || {}, o), borrador_id: null });
          } else {
            setForm(desdeGuardada(p.pieza, o));
            setVersionBorrador(p.version ?? null);
            if (p.estado === "cancelada") setCancelada(p.cancelada_por || "alguien");
          }
          if (!(base || (p.propia === false && !colabora))) setOrigen("borrador");
          setSugerida(!base && p.plantilla_sugerida ? p.plantilla_sugerida : null);
        } else if (recorte) {
          const r = await api.recorte(recorte);
          if (!vivo) return;
          if (r.estado !== "listo" || !r.url) setError("Ese recorte todavía no está listo: se puede publicar cuando aparezca el video.");
          setForm(desdeRecorte(r, o));
          setOrigen("recorte");
        } else if (pieza) {
          setForm(desdePropuesta(pieza, o));
          setOrigen("chat");
        } else {
          // (2/11) desde el menú «Canales · Diseñar» se entra con el canal ya elegido
          const canalMenu = params.get("canal");
          setForm({ ...formularioVacio(o), canal: canalMenu && o.canales[canalMenu] ? canalMenu : "" });
          setOrigen("nueva");
        }
      } catch (e) {
        if (vivo) {
          setError(e instanceof ErrorApi ? e.message : "No pude conectarme con la API.");
          setForm((f) => f || formularioVacio(null));
        }
      }
    })();
    return () => {
      vivo = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.get("borrador"), params.get("base"), params.get("recorte"), recarga]);

  if (!form || !op) {
    if (error)
      return (
        <div className="pagina publicar">
          <Cabecera titulo="Diseñar" />
          <div className="aviso error" role="alert">
            <Icono nombre="alerta" tam={16} /> <span>{error}</span>
          </div>
          <div className="acciones">
            <button type="button" className="boton" onClick={() => window.location.reload()}>
              Reintentar
            </button>
            <Link className="boton sutil" to="/login">
              Volver a entrar
            </Link>
          </div>
        </div>
      );
    return (
      <div className="pagina publicar" aria-busy="true">
        <Cabecera titulo="Diseñar" />
        <div className="pub-grilla">
          <div>
            <Hueso ancho="100%" alto={120} radio={12} />
            <Hueso ancho="100%" alto={60} radio={12} style={{ marginTop: 12 }} />
            <Hueso ancho="100%" alto={60} radio={12} style={{ marginTop: 12 }} />
          </div>
          <Hueso ancho="100%" alto={420} radio={12} />
        </div>
      </div>
    );
  }
  const recargar = (id: string) => {
    navParent(`/publicar?borrador=${encodeURIComponent(id)}`, { replace: true });
    setRecarga((n) => n + 1);
  };
  // (10/12, Julián) «Nueva pieza» después de enviar: si ya se estaba en /publicar (entrada por el menú), navegar a la misma dirección
  // no cambiaba nada y el panel de resultado quedaba clavado. Se limpia lo heredado y se arma el formulario vacío de nuevo.
  const nueva = () => {
    navParent("/publicar", { replace: true, state: null });
    setCopiaDe(null);
    setDuenaDe(null);
    setRechazo(null);
    setCancelada(null);
    setVersionBorrador(null);
    setError(null);
    setRecarga((n) => n + 1);
  };
  return <Formulario key={`${form.borrador_id || origen}:${recarga}`} inicial={form} op={op} origen={origen} copiaDe={copiaDe} duenaDe={duenaDe} rechazo={rechazo} cancelada={cancelada} avisoInicial={error} avisar={avisar} versionInicial={versionBorrador} recargar={recargar} nueva={nueva} plantillas={plantillas} sugerida={sugerida} />;
}

// ---------------------------------------------------------------------------------------------------------------------
function Formulario({ inicial, op, origen, copiaDe = null, duenaDe = null, rechazo = null, cancelada = null, avisoInicial, avisar, versionInicial = null, recargar, nueva, plantillas = [], sugerida = null }: { inicial: PiezaForm; op: OpcionesPublicar; origen: string; copiaDe?: string | null; duenaDe?: string | null; rechazo?: Rechazo | null; cancelada?: string | null; avisoInicial: string | null; avisar: (t: string, tipo?: "ok" | "error" | "info") => void; versionInicial?: string | null; recargar: (id: string) => void; nueva: () => void; plantillas?: Plantilla[]; sugerida?: { id: string; nombre: string } | null }) {
  // (2/11, reunión: Alberto) desde «Canales · Diseñar» se entra con el canal ya elegido: la pantalla se centra en ese canal
  // (título, texto de ayuda, el canal fijo en una línea: para otro canal se vuelve al menú)
  const [paramsMenu] = useSearchParams();
  const desdeMenu = !!paramsMenu.get("canal") && origen === "nueva";
  const [f, setF] = useState<PiezaForm>(inicial);
  // (5/11) presencia y aviso de conflicto: la versión que cargó esta pantalla se manda al guardar; si otra persona guardó antes, la API contesta 409
  const [version, setVersion] = useState<string | null>(versionInicial);
  const [conflicto, setConflicto] = useState<string | null>(null);
  const presentes = usePresencia("pieza", f.borrador_id, "edita");
  const [paso, setPaso] = useState<1 | 2 | 3>(inicial.canal && inicial.texto ? 2 : 1);
  const [fotos, setFotos] = useState<FotoBanco[] | null>(null);
  const [buscando, setBuscando] = useState(false);
  const [subiendo, setSubiendo] = useState(false);
  const [avisoSubida, setAvisoSubida] = useState<string | null>(null);
  const [urlManual, setUrlManual] = useState(inicial.imagen_url && !inicial.imagen_busqueda && !inicial.imagenes?.length ? inicial.imagen_url : "");
  const [compuesta, setCompuesta] = useState<string | null>(null);
  const [componiendo, setComponiendo] = useState(false);
  const [errorCompuesta, setErrorCompuesta] = useState<string | null>(null);
  // (15/12, Beto) el aviso del velo automático de la compuesta («esta foto es clara, le puse más velo»), la solapa de la vista previa
  // («¿se lee en la grilla?»), las zonas que tapa Instagram, la pieza sola en grande y la descarga en JPG
  const [avisoVelo, setAvisoVelo] = useState<string | null>(null);
  const [solapaPrevia, setSolapaPrevia] = useState<"normal" | "grilla">("normal");
  const [conZonas, setConZonas] = useState(true);
  const [ampliada, setAmpliada] = useState(false);
  const [descargando, setDescargando] = useState<1 | 2 | null>(null);
  const [enviando, setEnviando] = useState<"aprobar" | "simulado" | "borrador" | null>(null);
  // (15/12, Beto) el texto alternativo: se propone solo desde la frase, la firma y la descripción de la foto del banco hasta que la persona lo
  // escribe a mano (entonces queda lo escrito; «Proponer de nuevo» vuelve al automático)
  const [altManual, setAltManual] = useState(!!inicial.alt.trim());
  const [error, setError] = useState<string | null>(avisoInicial);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  // (5/11, Franco) paso 2 con dos caminos: si la pieza ya trae video, imagen o una búsqueda del bot, abre directo en el que corresponde
  // (5/11, Franco) una pieza con `imagenes` (carrusel) abre directo en «Varias fotos» con la lista cargada
  const [camino, setCamino] = useState<Camino>(inicial.video_url ? "video" : inicial.imagenes?.length ? "varias" : inicial.imagen_url || inicial.imagen_busqueda ? "foto" : "elegir");
  const unaFoto = !!inicial.imagen_url && !inicial.imagen_busqueda && !inicial.imagenes?.length;
  const [fuente, setFuente] = useState<"banco" | "archivo" | "url">(unaFoto ? "url" : "banco");
  const [fuenteV, setFuenteV] = useState<"recortes" | "subir">("recortes");
  const [fuenteFoto, setFuenteFoto] = useState<"banco" | "subida" | "link">(unaFoto ? "link" : "banco");
  const [nombreSubida, setNombreSubida] = useState("");
  const [nombreVideo, setNombreVideo] = useState("");
  const [videoParaSubir, setVideoParaSubir] = useState<File | null>(null);

  const set = useCallback(<K extends keyof PiezaForm>(k: K, v: PiezaForm[K]) => setF((x) => ({ ...x, [k]: v })), []);
  // (2/11, Franco) pasar de Facebook a YouTube en el menú cambia el canal de la pieza y conserva título, texto e imagen
  const canalMenu = paramsMenu.get("canal");
  useEffect(() => {
    if (canalMenu && op.canales[canalMenu]) setF((x) => (x.canal === canalMenu ? x : { ...x, canal: canalMenu }));
  }, [canalMenu, op.canales]);
  const canal = f.canal;
  // (5/11) tipo de Instagram: el del menú (?tipo=; sin tipo, Posteo) o, al retomar un borrador o venir del chat, el que se deduce de la pieza
  // (14/12) Facebook también: Posteo o Historia (?tipo=historia); sin tipo, Posteo
  const tipoUrl: TipoInstagram | null = desdeMenu && canalMenu === "instagram" ? tipoInstagramValido(paramsMenu.get("tipo")) ?? "posteo" : desdeMenu && canalMenu === "facebook" ? (paramsMenu.get("tipo") === "historia" ? "historia" : "posteo") : null;
  const [tipoElegido, setTipoElegido] = useState<TipoInstagram | null>(tipoUrl);
  const tipoRed: TipoInstagram | null = canal === "instagram" ? tipoElegido ?? tipoInstagram(f) : canal === "facebook" ? tipoElegido ?? tipoFacebook(f) : null;
  const esReel = tipoRed === "reel";
  const esHistoria = tipoRed === "historia";
  // el « · Posteo» del título: siempre en Instagram (tres entradas); en Facebook solo si se entró por «Facebook · Historia» o «· Posteo» (?tipo=)
  const sufijoTipo = tipoRed && (canal === "instagram" || esHistoria || !!paramsMenu.get("tipo")) ? ` · ${NOMBRE_TIPO_INSTAGRAM[tipoRed]}` : "";
  // al cambiar de tipo en el menú se conserva el texto escrito (el formulario es el mismo): solo se ajusta formato y video
  useEffect(() => {
    if (!tipoUrl) return;
    setTipoElegido(tipoUrl);
    setF((x) => aplicarTipo(x, tipoUrl));
  }, [tipoUrl]);
  const info = canal ? op.canales[canal] : null;
  const modo = info?.modo ?? "apagado";
  const esRed = canal === "instagram" || canal === "facebook";
  // (2/12, Julián) el campo Hashtags se ve en redes (o sin canal elegido) y nunca en una historia (no lleva caption)
  const llevaHashtags = (esRed || !canal) && !esHistoria;
  const largoCaption = esRed ? conHashtags(f.texto, f.hashtags, canal).length : f.texto.length;
  const conVideo = !!f.video_url;
  // (5/11, Franco) carrusel: solo en posteo de Instagram y en Facebook. Mientras se arma, `imagenes` es la lista y `imagen_url` la portada.
  const permiteCarrusel = tipoRed === "posteo"; // (14/12) posteo de Instagram o de Facebook (una historia no es un carrusel)
  const soloVideo = canal === "youtube" || tipoUrl === "reel" || tipoElegido === "reel";
  const caminoEf: Camino = soloVideo ? "video" : camino === "varias" && !permiteCarrusel ? "elegir" : camino;
  const enVarias = caminoEf === "varias";
  const lista = enVarias ? f.imagenes ?? [] : [];
  const nFotos = lista.length;
  const completo = nFotos >= MAX_FOTOS;
  const conFrase = !!f.texto_imagen.trim();
  const conLogo = f.logo !== "Sin logo";
  const seCompone = esRed && !conVideo && !enVarias && !!f.imagen_url && (conFrase || conLogo) && f.usar_compuesta;
  // (15/12, Beto) «una pieza, todos los formatos de una vez»: una pieza de UNA foto en Instagram o Facebook puede salir también por las
  // otras salidas de foto (posteo o historia de cada red). La principal es el canal y formato de la pieza; las extra viajan en `salidas`
  // y la API deja una fila por salida, agrupadas. Un video o un carrusel salen por un solo canal.
  const principal = { canal, formato: esHistoria ? "historia" : f.formato };
  const permiteSalidas = esRed && !conVideo && !enVarias && tipoRed !== "reel";
  const salidasPosibles = permiteSalidas ? SALIDAS_FOTO.filter((x) => op.canales[x.canal] && x.clave !== claveSalida(principal)) : [];
  const salidasExtra: SalidaForm[] = permiteSalidas ? salidasLimpias(f.salidas, principal) : [];
  const toggleSalida = (x: { canal: string; formato: string | null }, marcada: boolean) =>
    setF((y) => ({ ...y, salidas: marcada ? [...y.salidas.filter((s) => claveSalida(s) !== claveSalida(x)), { canal: x.canal, formato: x.formato, encuadre: null, acercamiento: null }] : y.salidas.filter((s) => claveSalida(s) !== claveSalida(x)) }));
  const setSalida = (x: SalidaForm, cambios: Partial<SalidaForm>) => setF((y) => ({ ...y, salidas: y.salidas.map((s) => (claveSalida(s) === claveSalida(x) ? { ...s, ...cambios } : s)) }));
  // el formato con que se compone cada salida extra: el suyo (historia), o el del posteo principal, o el que sugiere el canal
  const formatoSalida = (s: SalidaForm) => s.formato ?? (principal.formato !== "historia" ? principal.formato : op.formato_por_canal[s.canal] ?? "cuadrado");
  // (18/11, Franco) carrusel con composición: la misma frase, firma y logo para todas las fotos, y por foto se puede cambiar la frase,
  // sacarla (queda el logo) o dejar la foto tal cual. Cada foto se compone en la API (POST /publicar/componer), de a una.
  const disenoDe = (url: string): FotoDiseno => f.imagenes_diseno?.find((d) => d.url === url) ?? { url, texto: null, compuesta: true, firma: null, logo: null, subtitulo: null };
  // (2/12, Julián) texto debajo del título, por placa: no hay uno común a todo el carrusel (una carátula es una sola placa)
  const subtituloDe = (url: string) => (disenoDe(url).subtitulo ?? "").trim();
  // (2/12, Julián) logo por foto: null = el de la pieza (si la pieza lleva logo), "Sin logo" = esta placa sin logo
  const logoDe = (url: string): string | null => (disenoDe(url).logo === "Sin logo" ? null : conLogo ? f.logo : null);
  // (26/11, Julián) firma por foto: null = la de la pieza (tres citas de tres autores llevan tres firmas)
  const firmaDe = (url: string) => {
    const s = disenoDe(url).firma;
    return s === null ? f.firma : s;
  };
  const setDiseno = (url: string, cambios: Partial<FotoDiseno>) =>
    setF((x) => {
      const resto = (x.imagenes_diseno ?? []).filter((d) => d.url !== url);
      const actual = x.imagenes_diseno?.find((d) => d.url === url) ?? { url, texto: null, compuesta: true, firma: null, logo: null, subtitulo: null };
      return { ...x, imagenes_diseno: [...resto, { ...actual, ...cambios }] };
    });
  const textoDe = (url: string) => {
    const t = disenoDe(url).texto;
    return (t === null ? f.texto_imagen : t).trim();
  };
  // (14/12, weekly) Plantilla de campaña: con una elegida, los once controles del diseño se pliegan detrás de «Avanzado» y quedan a la
  // vista solo sus variables. Tocar un control fijo saca la plantilla (la pieza pasa a ser «personalizada»): la API vuelve a aplicar
  // los valores fijos al guardar, así que no tendría sentido dejar un cambio que después se pisa.
  const plantillasDelCanal = plantillas.filter((x) => !canal || x.canales.includes(canal));
  const plantilla = (f.plantilla_id && plantillas.find((x) => x.id === f.plantilla_id)) || null;
  const [avanzado, setAvanzado] = useState(false);
  const esVariable = (v: string) => !plantilla || plantilla.variables.includes(v as Plantilla["variables"][number]);
  const elegirPlantilla = (id: string) => {
    const pl = plantillas.find((x) => x.id === id);
    setAvanzado(false);
    if (!pl) setF((x) => ({ ...x, plantilla_id: null }));
    else setF((x) => conPlantilla(x, pl, canal));
  };
  // cambiar un control que la plantilla fija: se aplica y la pieza deja de usar la plantilla
  const setFijo = <K extends keyof PiezaForm>(k: K, v: PiezaForm[K]) => setF((x) => ({ ...x, [k]: v, plantilla_id: null }));
  const setCtrl = plantilla ? setFijo : set;
  const sugeridaVisible = sugerida && !f.plantilla_id && esRed && !conVideo ? plantillas.find((x) => x.id === sugerida.id && x.canales.includes(canal)) ?? null : null;
  const seComponeFoto = (url: string) => esRed && enVarias && f.usar_compuesta && disenoDe(url).compuesta && (!!textoDe(url) || !!logoDe(url));
  const seComponeVarias = enVarias && lista.some(seComponeFoto);
  const [compuestas, setCompuestas] = useState<(string | null)[]>([]);
  const [componiendoVarias, setComponiendoVarias] = useState(false);
  const cacheCompuestas = useRef(new Map<string, string>());
  const claveFoto = (url: string) => JSON.stringify([url, textoDe(url), firmaDe(url), f.formato, f.tipografia, f.peso, f.posicion, f.alineacion, logoDe(url), f.posicion_logo, f.color, f.tamano, subtituloDe(url), f.encuadre, f.acercamiento, f.velo_auto]);
  const clavesVarias = enVarias ? lista.map((u) => (seComponeFoto(u) ? claveFoto(u) : "")).join("\n") : "";
  useEffect(() => {
    if (!seComponeVarias) {
      setCompuestas([]);
      setComponiendoVarias(false);
      return;
    }
    const ctl = new AbortController();
    const claves = clavesVarias.split("\n");
    const t = window.setTimeout(async () => {
      setComponiendoVarias(true);
      setErrorCompuesta(null);
      const salida: (string | null)[] = claves.map((k) => (k && cacheCompuestas.current.get(k)) || null);
      setCompuestas([...salida]);
      for (let k = 0; k < claves.length; k++) {
        if (!claves[k] || salida[k] || ctl.signal.aborted) continue;
        const [url, texto, firma, formato, tipografia, peso, posicion, alineacion, logo, posicion_logo, color, tamano, subtitulo, encuadre, acercamiento, velo_auto] = JSON.parse(claves[k]) as [string, string, string, string, string, string, string, string, string | null, string, string, string, string, string, number, boolean];
        try {
          const blob = await apiPublicar.componer({ imagen_url: url, texto_imagen: texto, firma, formato, tipografia, peso, posicion, alineacion, logo, posicion_logo, color, tamano, subtitulo, encuadre, acercamiento, velo_auto }, ctl.signal);
          if (ctl.signal.aborted) {
            URL.revokeObjectURL(blob);
            return;
          }
          cacheCompuestas.current.set(claves[k], blob);
          if (cacheCompuestas.current.size > 40) {
            const viejo = cacheCompuestas.current.keys().next().value as string;
            URL.revokeObjectURL(cacheCompuestas.current.get(viejo)!);
            cacheCompuestas.current.delete(viejo);
          }
          salida[k] = blob;
          setCompuestas([...salida]);
        } catch (e) {
          if (ctl.signal.aborted) return;
          setErrorCompuesta(e instanceof ErrorApi ? e.message : `No pude armar la foto ${k + 1} con la frase.`);
        }
      }
      if (!ctl.signal.aborted) setComponiendoVarias(false);
    }, 600);
    return () => {
      window.clearTimeout(t);
      ctl.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seComponeVarias, clavesVarias]);
  useEffect(() => () => cacheCompuestas.current.forEach((b) => URL.revokeObjectURL(b)), []);
  const fotoVista = (k: number) => (enVarias ? compuestas[k] ?? lista[k] : lista[k]);
  const fechaIso = fechaIsoDe(f);
  const faltaTexto = !f.texto.trim() && !esHistoria; // la historia no lleva caption

  const faltaTitulo = (canal === "wordpress" || canal === "youtube") && !f.titulo.trim();
  const faltaVideoYT = (canal === "youtube" || esReel) && !conVideo;
  const faltaFotoIG = ((canal === "instagram" && tipoRed === "posteo") || esHistoria) && !conVideo && !enVarias && !f.imagen_url;
  const faltanFotos = enVarias && nFotos < MIN_FOTOS;
  // (5/11, Franco) el paso 3 espera a que haya foto o video; YouTube y el reel solo llevan video (no hay elección)
  const hayPieza = conVideo || (enVarias ? nFotos > 0 : !!f.imagen_url);

  // Banco: busca sola al entrar si hay una sugerencia del bot o el canal es de redes
  const buscarFotos = useCallback(
    async (q: string, elegirPrimera = false) => {
      setBuscando(true);
      try {
        // (22/12, Franco) armando un carrusel se piden 12 fotos en vez de 6: tres carruseles de tres fotos con la misma palabra no entraban
        const res = await apiChat.banco(q, canal ? op.formato_por_canal[canal] : null, enVarias ? FOTOS_BANCO_CARRUSEL : undefined);
        setFotos(res);
        if (elegirPrimera && res.length) set("imagen_url", res[0].url);
      } catch {
        setFotos([]);
      } finally {
        setBuscando(false);
      }
    },
    [canal, op.formato_por_canal, set, enVarias],
  );
  useEffect(() => {
    if (caminoEf !== "foto" && caminoEf !== "varias") return;
    if (fotos === null && (f.imagen_busqueda || esRed)) buscarFotos(f.imagen_busqueda, caminoEf === "foto" && !!f.imagen_busqueda && !f.imagen_url);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canal, caminoEf]);

  // Al cambiar el canal, el formato de la foto arranca en el del canal si no se tocó
  useEffect(() => {
    if (!canal || conVideo || tipoUrl) return; // en Instagram el formato lo manda el tipo del menú
    const sugerido = op.formato_por_canal[canal];
    if (sugerido && origen !== "borrador" && origen !== "copia") set("formato", sugerido);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canal]);

  // (15/12) lo que viaja a POST /publicar/componer para la foto única (la vista previa y la descarga usan lo mismo)
  const datosComposicion = () => ({ imagen_url: f.imagen_url, texto_imagen: f.texto_imagen.trim(), firma: f.firma, formato: f.formato, tipografia: f.tipografia, peso: f.peso, posicion: f.posicion, alineacion: f.alineacion, logo: conLogo ? f.logo : null, posicion_logo: f.posicion_logo, color: f.color, tamano: f.tamano, subtitulo: f.subtitulo.trim(), encuadre: f.encuadre, acercamiento: f.acercamiento, velo_auto: f.velo_auto });

  // (15/12, Beto) la descripción de la foto del banco, si parece una descripción y no un nombre de archivo («amanecer en las sierras» sí,
  // «IMG_2041» o «amanecer-sierras» no): va al final del texto alternativo propuesto
  const descripcionFoto = (() => {
    const t = (f.imagen_url && fotos?.find((x) => x.url === f.imagen_url)?.titulo) || "";
    return /\s/.test(t.trim()) && !/\.(jpe?g|png|webp)$/i.test(t.trim()) ? t.trim() : "";
  })();
  const permiteAlt = esRed && !conVideo && !esReel; // foto sola o carrusel en redes (un reel o un video no llevan alt)
  const altAuto = permiteAlt ? altPropuesto(f.texto_imagen, conFrase ? f.firma : "", descripcionFoto) : "";
  useEffect(() => {
    if (!altManual) setF((x) => (x.alt === altAuto ? x : { ...x, alt: altAuto }));
  }, [altManual, altAuto]);

  // La foto compuesta, en vivo: se pide a la API con un pequeño retardo cada vez que cambia algo del diseño
  useEffect(() => {
    if (!seCompone) {
      setCompuesta((u) => {
        if (u) URL.revokeObjectURL(u);
        return null;
      });
      setComponiendo(false);
      setAvisoVelo(null);
      return;
    }
    const ctl = new AbortController();
    const t = window.setTimeout(async () => {
      setComponiendo(true);
      setErrorCompuesta(null);
      try {
        const { url, aviso } = await apiPublicar.componerConAviso(datosComposicion(), ctl.signal);
        setCompuesta((u) => {
          if (u) URL.revokeObjectURL(u);
          return url;
        });
        setAvisoVelo(aviso);
      } catch (e) {
        if (!ctl.signal.aborted) setErrorCompuesta(e instanceof ErrorApi ? e.message : "No pude armar la foto con la frase.");
      } finally {
        if (!ctl.signal.aborted) setComponiendo(false);
      }
    }, 450);
    return () => {
      window.clearTimeout(t);
      ctl.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seCompone, f.imagen_url, f.texto_imagen, f.firma, f.formato, f.tipografia, f.peso, f.posicion, f.alineacion, f.logo, f.posicion_logo, f.color, f.tamano, f.subtitulo, f.encuadre, f.acercamiento, f.velo_auto]);

  // (15/12, Beto) descargar la pieza en JPG: a 1080 (la misma compuesta de la vista previa) o a 2160 (la API la compone en grande)
  async function descargar(escala: 1 | 2) {
    if (!seCompone || descargando) return;
    setDescargando(escala);
    try {
      const nombre = nombreArchivoPieza(f.titulo || f.texto_imagen, f.formato, escala);
      if (escala === 1 && compuesta) {
        descargarUrl(compuesta, nombre);
      } else {
        const { url } = await apiPublicar.componerConAviso({ ...datosComposicion(), escala });
        descargarUrl(url, nombre);
        window.setTimeout(() => URL.revokeObjectURL(url), 10_000);
      }
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude armar la pieza para descargar.", "error");
    } finally {
      setDescargando(null);
    }
  }

  // ---- carrusel (5/11, Franco): cada foto elegida se agrega a la lista; la primera es la portada y viaja también como imagen_url
  const conLista = (x: PiezaForm, l: string[]): PiezaForm => ({ ...x, imagenes: l, imagen_url: l[0] ?? null });
  function agregarFoto(url: string) {
    if (nFotos >= MAX_FOTOS) return;
    if (lista.includes(url)) {
      avisar("Esa foto ya está en el carrusel.", "info");
      return;
    }
    setF((x) => ((x.imagenes ?? []).length >= MAX_FOTOS ? x : conLista(x, [...(x.imagenes ?? []), url])));
  }
  const quitarFoto = (k: number) => setF((x) => conLista(x, (x.imagenes ?? []).filter((_, j) => j !== k)));
  const moverFoto = (k: number, d: -1 | 1) =>
    setF((x) => {
      const l = [...(x.imagenes ?? [])];
      const j = k + d;
      if (j < 0 || j >= l.length) return x;
      [l[k], l[j]] = [l[j], l[k]];
      return conLista(x, l);
    });

  function sumarLink() {
    const u = urlManual.trim();
    if (!/^https:\/\/\S+$/i.test(u)) return;
    agregarFoto(u);
    setUrlManual("");
  }

  async function subirArchivo(archivo: File) {
    setSubiendo(true);
    setAvisoSubida(null);
    try {
      const r = await apiPublicar.subirAlBanco(archivo, f.titulo || archivo.name);
      if (r.url) {
        if (enVarias) agregarFoto(r.url);
        else set("imagen_url", r.url);
        setUrlManual("");
        setFuenteFoto("subida");
        setNombreSubida(archivo.name);
        avisar(r.aviso || "Imagen subida al banco.");
      } else setAvisoSubida((r.aviso || "No se pudo subir la imagen.") + " Para Instagram y Facebook la imagen tiene que estar en internet: elegí una del banco o pegá un link.");
    } catch (e) {
      setAvisoSubida(e instanceof ErrorApi ? e.message : "No pude subir la imagen.");
    } finally {
      setSubiendo(false);
    }
  }

  const previa: DatosPrevia = useMemo(
    () => ({
      canal,
      titulo: f.titulo,
      texto: f.texto,
      hashtags: esRed ? f.hashtags : null, // (2/12, Julián)
      imagenSrc: conVideo ? null : enVarias ? fotoVista(0) ?? null : seCompone && compuesta ? compuesta : f.imagen_url,
      videoUrl: f.video_url,
      imagenes: enVarias && nFotos >= MIN_FOTOS ? lista.map((_, k) => fotoVista(k)) : null,
      formato: conVideo ? f.vfmt : esRed ? f.formato : null,
      videoFormato: f.video_formato,
      textoImagen: f.texto_imagen,
      fechaIso,
      componiendo: (seCompone && componiendo && !compuesta) || (seComponeVarias && componiendoVarias && !compuestas.some(Boolean)),
      // (15/12, Beto) las zonas que tapa Instagram, en una historia (foto o video) o un reel
      zonas: conZonas && canal === "instagram" && (esHistoria || esReel) ? { tipo: esReel ? "reel" : "historia", ...(op.zona_segura_historia ?? { arriba: 250, abajo: 250, derecha_reel: 200 }) } : null,
    }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [canal, f, conVideo, seCompone, compuesta, esRed, fechaIso, componiendo, enVarias, lista, nFotos, compuestas, seComponeVarias, componiendoVarias, conZonas, esHistoria, esReel],
  );
  // (15/12) la imagen que se ve sola y en la grilla: la compuesta o la foto elegida (la portada en un carrusel)
  const imagenSola = conVideo ? null : previa.imagenSrc;

  // ---- botones
  const puedeProponer = !!info?.a_aprobar;
  const motivoNoProponer = !canal ? "Elegí el canal." : info && !info.acepta_aprobacion ? `${info.texto_canal} no pasa por aprobación.` : info && !info.a_aprobar ? `${info.texto_canal} todavía no está habilitado: guardala como borrador.` : null;
  const faltas = [faltaTexto && "falta el texto", faltaTitulo && "falta el título", faltaVideoYT && "falta el video (un recorte)", faltaFotoIG && "falta la foto", faltanFotos && "faltan fotos para el carrusel", !hayPieza && !enVarias && !faltaVideoYT && !faltaFotoIG && "falta la foto o el video"].filter(Boolean) as string[];
  const etiquetaPrincipal = !canal ? "Elegí el canal" : "Enviar a aprobación"; // (5/11) nadie publica directo: todo pasa por aprobación

  async function mandar(que: "aprobar" | "simulado" | "borrador", pisar = false) {
    setError(null);
    setEnviando(que);
    // (5/11) lo que viaja es la pieza de siempre: el tipo se traduce a formato y vfmt. La historia no lleva caption, pero la API pide
    // texto: si no hay, va la frase (o el título) y la API igual la manda sin texto.
    let pz: PiezaForm = f;
    // (5/11, Franco) con menos de 2 fotos (un borrador a medias) el carrusel viaja como una foto sola. (18/11) La frase, el logo y el
    // formato van como en la foto única, más el diseño por foto (emparejado por url, en el orden de la lista).
    if (enVarias) pz = { ...pz, imagenes: nFotos >= MIN_FOTOS ? lista : null, imagenes_diseno: nFotos >= MIN_FOTOS ? lista.map(disenoDe) : null, imagen_url: lista[0] ?? null, video_url: null, video_formato: null };
    if (esReel) pz = { ...pz, formato: "vertical", vfmt: "reel" };
    if (esHistoria) pz = pz.video_url ? { ...pz, vfmt: "historia", formato: "historia" } : { ...pz, formato: "historia" };
    if (esHistoria && que !== "borrador" && !pz.texto.trim()) pz = { ...pz, texto: pz.texto_imagen.trim() || pz.titulo.trim() || `Historia de ${info?.texto_canal || canal}` };
    // (15/12, Beto) las otras salidas de la misma pieza (solo foto sola en redes); con una historia extra y sin texto, la API pone la frase
    pz = { ...pz, salidas: salidasExtra, alt: altManual ? pz.alt : altAuto };
    try {
      if (que === "borrador") {
        const r = await apiPublicar.borrador(pz, pisar ? null : version);
        const yaEstaba = !!f.borrador_id; // (4/11) sobre un borrador que ya existía: «Cambios guardados»
        setVersion(r.version ?? null);
        set("borrador_id", r.id);
        avisar(yaEstaba ? "Cambios guardados." : "Borrador guardado.");
        setResultado({ tipo: "borrador", id: r.id, mensaje: r.mensaje, cambios: yaEstaba });
      } else if (que === "aprobar") {
        const r = await apiPublicar.aAprobar(pz);
        avisar("Pieza enviada a aprobación.");
        setResultado({ tipo: "aprobacion", r });
      } else {
        const r = await apiPublicar.enviar(pz, que);
        if (r.ok) avisar(que === "simulado" ? "Así quedaría la pieza." : r.encolada ? "Quedó programada: sale en su fecha." : "Enviada.");
        else avisar(r.aviso || "No se pudo.", "error");
        setResultado({ tipo: "envio", r, modo: que });
      }
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) {
      if (que === "borrador" && esConflictoDeVersion(e)) setConflicto(e.message); // (5/11) otra persona guardó antes: se pregunta qué hacer
      else setError(e instanceof ErrorApi ? e.message : "No pude conectarme con la API.");
    } finally {
      setEnviando(null);
    }
  }

  const resumen1 = canal ? [info!.texto_canal, f.titulo ? `«${f.titulo.slice(0, 40)}${f.titulo.length > 40 ? "…" : ""}»` : null, `${f.texto.trim().length} caracteres`, salidasExtra.length ? `${salidasExtra.length + 1} salidas` : null].filter(Boolean).join(" · ") : "Sin canal todavía";
  // (5/11, Franco) el resumen dice qué se eligió; el nombre sale del banco o del recorte, si se sabe
  const fotoBanco = f.imagen_url ? fotos?.find((x) => x.url === f.imagen_url) : undefined;
  const queFoto = !f.imagen_url ? "" : fuenteFoto === "subida" ? "Foto subida de tu compu" : fuenteFoto === "link" && !fotoBanco ? "Foto de un link" : fotoBanco?.titulo ? `Foto del banco «${fotoBanco.titulo}»` : "Foto del banco";
  const conQue = [conFrase && f.usar_compuesta ? "la frase" : null, conLogo && f.usar_compuesta ? "el logo" : null].filter(Boolean).join(" y ");
  const nombreDelVideo = nombreVideo || (origen === "recorte" ? f.titulo : "");
  const resumen2 = enVarias
    ? nFotos === 0 ? "Todavía no elegiste" : `Carrusel de ${nFotos} foto${nFotos === 1 ? "" : "s"}${conQue ? `, con ${conQue}` : ""}`
    : conVideo
    ? `Video${nombreDelVideo ? ` «${nombreDelVideo.slice(0, 40)}»` : ""}, ${f.video_formato === "horizontal" ? "horizontal" : "vertical"}`
    : f.imagen_url
      ? `${queFoto}${esRed ? (conQue ? `, con ${conQue}` : ", sola") : canal === "wordpress" ? ", destacada" : ""}${plantilla ? ` · plantilla «${plantilla.nombre}»` : ""}`
      : "Todavía no elegiste";
  const avisoVideo =
    esHistoria ? "La historia es vertical y dura 24 h."
    : canal === "wordpress" ? "El video va al principio de la entrada. Título obligatorio."
    : canal === "youtube" ? `Va al canal como video${f.video_formato === "vertical" ? " corto (short)" : ""}. Título obligatorio.`
    : canal === "facebook" ? "Va como video en la página de Facebook, con el texto como descripción."
    : esReel ? "El reel sale con el caption que escribiste en el paso 1."
    : f.video_formato === "horizontal" ? "Este video es horizontal. En Instagram se ve mejor el vertical (pedilo desde la misma tarjeta del chat)."
    : "En Instagram se ve mejor el vertical.";
  // el video elegido (un recorte o uno subido): en Instagram lo manda el tipo (reel o historia); en YouTube sigue como antes
  const elegirVideo = (r: Recorte) => {
    setNombreVideo(r.titulo || "");
    setF((x) => ({ ...x, titulo: x.titulo || (r.titulo || "").slice(0, 100), video_url: r.url, video_formato: r.formato, vfmt: esHistoria ? "historia" : "reel", formato: esHistoria ? "historia" : esReel ? "vertical" : x.formato }));
  };
  // (5/11, Franco) cambiar de camino conserva el texto del paso 1 y la fecha del paso 3, pero limpia lo elegido del camino anterior
  // A Foto desde el carrusel conserva la portada; a Varias fotos desde Foto arranca la lista con esa foto; a Video vacía todo.
  const irA = (c: "foto" | "video" | "varias") => {
    const desde = caminoEf;
    setCamino(c);
    setNombreVideo("");
    setUrlManual("");
    setFuente("banco");
    setFuenteV("recortes");
    setFuenteFoto("banco");
    setF((x) => {
      const limpio = { ...x, video_url: null, video_formato: null };
      if (c === "foto") return { ...limpio, imagenes: null, imagen_url: desde === "varias" ? x.imagenes?.[0] ?? null : null };
      if (c === "varias") return conLista(limpio, desde === "foto" && x.imagen_url ? [x.imagen_url] : []);
      return { ...limpio, imagenes: null, imagen_url: null };
    });
  };
  const resumen3 = fechaIso ? `Programada: ${fechaLegible(fechaIso)}` : "Cuanto antes";

  if (resultado) return <ResultadoPanel resultado={resultado} previa={previa} canal={canal} info={info && sufijoTipo ? { ...info, texto_canal: `${info.texto_canal}${sufijoTipo}` } : info} ajena={!!duenaDe} onVolver={() => setResultado(null)} onNueva={nueva} />;

  return (
    <div className="pagina publicar">
      <Cabecera
        titulo={
          <>
            Diseñar{desdeMenu && canal ? <span className="pub-titulo-canal"> · {info?.texto_canal || canal}{sufijoTipo}</span> : null}
          </>
        }
        ayuda="disenar"
        acciones={
          <Link to="/publicaciones" className="boton sutil">
            <Icono nombre="lista" tam={16} /> Mis publicaciones
          </Link>
        }
        subtitulo={
          <>
            {desdeMenu && canal && (canal === "instagram" && tipoRed ? AYUDA_INSTAGRAM[tipoRed] : canal === "facebook" && tipoRed ? AYUDA_FACEBOOK[tipoRed] : AYUDA_CANAL[canal] ?? "Acá se diseña la pieza: foto, frase, texto y fecha. Publicarla es el paso siguiente, desde Aprobación.")}
            {desdeMenu && canal === "youtube" && (
              /* (5/11) Lo exige la política de desarrolladores de YouTube (III.A.1 y III.A.2): el cliente de la API muestra el link a los
                 Términos de YouTube y a la Política de privacidad de Google, y la nuestra cuenta cómo se usan los datos. */
              <>
                {" "}
                Usa los servicios de la API de YouTube: al publicar aceptás los{" "}
                <a href="https://www.youtube.com/t/terms" target="_blank" rel="noreferrer">Términos del servicio de YouTube</a>. Ver la{" "}
                <a href="https://www.google.com/policies/privacy" target="_blank" rel="noreferrer">Política de privacidad de Google</a> y la{" "}
                <a href="https://viviragradecidos.org/politica-de-privacidad/" target="_blank" rel="noreferrer">de la Fundación</a>.
              </>
            )}
            {!desdeMenu && origen === "chat" && "La pieza que propuso el bot, lista para ajustar y mandar."}
            {origen === "recorte" && "Un recorte listo para publicar: elegí el canal y escribí el texto."}
            {origen === "copia" && (copiaDe ? `Una copia de una pieza de ${copiaDe}: ajustala y guardala como tuya. La original no cambia.` : "Una copia de la pieza: al guardar se crea una nueva y la original no cambia.")}
            {origen === "borrador" && rechazo && `Corrigiendo una pieza rechazada${duenaDe ? ` de ${duenaDe}` : ""}. Al guardar queda como borrador en el mismo lugar, con el rechazo en su historial. Al mandarla a aprobación vuelve a revisarse${duenaDe ? ` a nombre de ${duenaDe}` : ""}, en la misma carpeta.`}
            {origen === "borrador" && !rechazo && cancelada && `Retomando una pieza cancelada (la canceló ${cancelada}). Al guardar vuelve a ser borrador, en el mismo lugar; después la mandás otra vez a aprobación.`}
            {origen === "borrador" && !rechazo && !cancelada && !duenaDe && "Retomando un borrador: al guardar se actualiza el mismo. Al mandarlo a aprobación queda en el mismo lugar."}
            {origen === "borrador" && !rechazo && duenaDe && `Editando un borrador de ${duenaDe}, compartido con vos para editar. Al guardar se actualiza el mismo y sigue siendo de ${duenaDe}. Si lo mandás a aprobación, va a su nombre y queda en la misma carpeta.`}
            {!desdeMenu && origen === "nueva" && "Acá se diseña la pieza: foto, frase, texto y fecha. Publicarla es el paso siguiente, desde Aprobación. También se puede diseñar desde el chat, debajo de la respuesta del bot."}
          </>
        }
      >
        <div data-ayuda="disenar.presencia">
          <Presencia presentes={presentes} vacio={f.borrador_id ? "Nadie más está en esta pieza ahora." : "Cuando la guardes como borrador, acá ves si otra persona la mira o la edita."} />
        </div>
      </Cabecera>
      {conflicto && f.borrador_id && (
        <ConflictoGuardado
          mensaje={conflicto}
          ocupado={enviando !== null}
          onCerrar={() => setConflicto(null)}
          onRecargar={() => {
            setConflicto(null);
            recargar(f.borrador_id!);
          }}
          onPisar={() => {
            setConflicto(null);
            void mandar("borrador", true);
          }}
        />
      )}
      {rechazo && (
        <div className="aviso rechazo-nota" role="note">
          <Icono nombre="cruz" tam={16} />{" "}
          <span>
            <strong>La rechazó {rechazo.por}</strong>
            {rechazo.en ? ` (${fechaCreacion(rechazo.en)})` : ""}
            {rechazo.nota ? <>: «{rechazo.nota}»</> : ". No dejó nota."}
          </span>
        </div>
      )}
      {error && (
        <div className="aviso error" role="alert">
          <Icono nombre="alerta" tam={16} /> <span>{error}</span>
        </div>
      )}

      {/* (5/11, QA visual) Una sola línea, en llano, cuando el canal no está en real: quien diseña sabe si su pieza va a salir. */}
      {info && info.modo_real !== "real" && (
        <p className="suave chico pub-aviso-modo">
          <Icono nombre="info" tam={14} /> {TEXTO_NO_REAL[info.modo_real] ?? "Este canal todavía no publica de verdad: la pieza se arma y queda guardada."}
        </p>
      )}
      <div className="pub-grilla">
        <div className="pub-pasos">
          {/* ---------- Paso 1: qué se publica ---------- */}
          <Paso n={1} titulo="Qué se publica" resumen={resumen1} abierto={paso === 1} hecho={!!canal && !faltaTexto && !faltaTitulo} onAbrir={() => setPaso(1)}>
            {conVideo && (
              <div className="pub-video-chip">
                <Icono nombre="pelicula" tam={16} /> Recorte exacto{f.video_formato ? ` · ${f.video_formato}` : ""}. Se publica tal cual está.
              </div>
            )}
            {desdeMenu && canal ? (
              <div className="pub-canal-fijo" data-ayuda="disenar.canal">
                <span>
                  <strong>{info?.texto_canal || canal}</strong> <span className="suave chico">{info?.detalle}</span>
                </span>
              </div>
            ) : (
            <fieldset className="pub-canales" data-ayuda="disenar.canal">
              <legend>Canal</legend>
              {Object.entries(op.canales).map(([clave, i]) => (
                <label key={clave} className={"pub-canal" + (canal === clave ? " activo" : "") + (i.modo === "apagado" ? " apagado" : "")}>
                  <input type="radio" name="canal" value={clave} checked={canal === clave} onChange={() => set("canal", clave)} />
                  <span className="pub-canal-nombre">{i.texto_canal}</span>
                  <span className="pub-canal-detalle chico">{i.detalle}</span>
                </label>
              ))}
            </fieldset>
            )}
            {!desdeMenu && <p className="suave chico">Para el email a la comunidad usá «Email» (o «Newsletter») en el menú: tiene sus plantillas y su vista previa.</p>}
            <label>
              Título <span className="suave">{canal === "wordpress" || canal === "youtube" ? "(obligatorio)" : "(opcional, para el registro)"}</span>
              <input value={f.titulo} onChange={(e) => set("titulo", e.target.value)} maxLength={150} />
            </label>
            {esHistoria ? (
              <div className="aviso" role="note" data-ayuda="disenar.texto">
                <Icono nombre="info" tam={16} /> <span>La historia dura 24 horas y no lleva {canal === "facebook" ? "texto" : "caption"}: la frase va escrita en la foto. No hace falta escribir el texto de la pieza.</span>
              </div>
            ) : (
            <label data-ayuda="disenar.texto">
              Texto de la pieza <span className="suave">{esRed ? "(el caption)" : canal === "youtube" ? "(la descripción del video)" : canal === "wordpress" ? "(el cuerpo; se puede usar HTML simple o markdown)" : ""}</span>
              <textarea value={f.texto} onChange={(e) => set("texto", e.target.value)} rows={9} placeholder="Escribí la pieza o pedísela al bot en el chat." />
              <span className="suave chico pub-contador">
                {largoCaption} caracteres{esRed && f.hashtags.trim() ? " (texto + hashtags)" : ""}{esRed && largoCaption > 2200 ? " · Instagram corta el caption en 2200" : ""}
              </span>
            </label>
            )}
            {/* (2/12, pedido de Julián) Hashtags aparte: la API los pone al final del caption en Instagram y Facebook. No en WordPress ni WhatsApp. */}
            {llevaHashtags && (
              <label>
                Hashtags <span className="suave">(opcional)</span>
                <input value={f.hashtags} onChange={(e) => set("hashtags", e.target.value)} maxLength={300} placeholder="#Gratitud #VivirAgradecidos" />
                <span className="suave chico">Van al final del texto en Instagram y Facebook, en un párrafo aparte. Si falta el #, se agrega solo.</span>
              </label>
            )}
            {/* (15/12, Beto) texto alternativo: lo lee el lector de pantalla y lo usa la red para entender la foto. Se propone solo con la frase,
                la firma y la descripción de la foto del banco; se puede escribir a mano. Instagram lo acepta en posteos y carruseles (no en
                historias ni reels); Facebook en todas las fotos. */}
            {permiteAlt && (
              <label className="pub-alt">
                Texto alternativo de la foto <span className="suave">(accesibilidad; se propone solo)</span>
                <textarea
                  value={f.alt}
                  rows={2}
                  maxLength={1000}
                  placeholder="ej. Frase de Br. David: “La gratitud es la llave” sobre un amanecer en las sierras"
                  onChange={(e) => {
                    setAltManual(true);
                    set("alt", e.target.value);
                  }}
                />
                <span className="suave chico">
                  Lo lee quien usa lector de pantalla y ayuda al alcance. Va a Instagram en posteos y carruseles (no en historias ni reels) y a Facebook en todas las fotos.
                  {altManual && (
                    <>
                      {" "}
                      <button type="button" className="boton sutil chico" onClick={() => setAltManual(false)}>
                        Proponer de nuevo
                      </button>
                    </>
                  )}
                </span>
              </label>
            )}
            {/* (15/12, Beto) «una pieza, todos los formatos de una vez»: casillas para las otras salidas de foto; la API compone cada una con su
                formato y deja una pieza por salida, agrupadas en Aprobación */}
            {permiteSalidas && salidasPosibles.length > 0 && (
              <fieldset className="pub-salidas">
                <legend>
                  Más salidas de esta misma pieza <span className="suave chico">(la misma foto y frase, compuesta en cada formato; una pieza por salida, juntas en Aprobación)</span>
                </legend>
                <label className="casilla chica pub-salida-principal">
                  <input type="checkbox" checked disabled readOnly /> {etiquetaSalida(principal)} <span className="suave chico">(esta)</span>
                </label>
                {salidasPosibles.map((x) => {
                  const puede = !!op.canales[x.canal]?.a_aprobar;
                  return (
                    <label key={x.clave} className={"casilla chica" + (puede ? "" : " apagado")} title={puede ? undefined : `${op.canales[x.canal].texto_canal} todavía no está habilitado para mandar a aprobación.`}>
                      <input type="checkbox" checked={salidasExtra.some((s) => claveSalida(s) === x.clave)} disabled={!puede} onChange={(e) => toggleSalida(x, e.target.checked)} /> {x.texto}
                      {x.formato === "historia" && <span className="suave chico"> · 1080×1920, sin texto debajo</span>}
                    </label>
                  );
                })}
                {salidasExtra.length > 0 && <p className="suave chico">Cada salida sale con su propio encuadre (en «Avanzado» del paso 2 se ajusta una por una) y todas con la misma fecha y hora.</p>}
              </fieldset>
            )}
            <div className="acciones">
              <button type="button" className="boton primario" onClick={() => setPaso(2)} disabled={!canal}>
                Siguiente: {TITULO_PASO_2.toLowerCase()} <Icono nombre="chevron" tam={16} />
              </button>
            </div>
          </Paso>

          {/* ---------- Paso 2: qué va en la pieza (foto o video) ---------- */}
          {/* (5/11, Franco) El paso se llama siempre igual y arranca con la elección: una pieza lleva una foto o un video. Diseño de web/maquetas/disenar-paso-2.html. */}
          <Paso data-ayuda="disenar.foto" n={2} titulo={TITULO_PASO_2} resumen={resumen2} abierto={paso === 2} hecho={paso > 2} onAbrir={() => canal && setPaso(2)} deshabilitado={!canal}>
            {sugeridaVisible && (
              <div className="aviso pub-sugerida" role="note">
                <Icono nombre="info" tam={16} />
                <span>
                  Esta pieza está en la campaña de la plantilla <strong>«{sugeridaVisible.nombre}»</strong>: el diseño fijo de la campaña, con la foto y el texto de esta pieza.
                </span>
                <button type="button" className="boton chico primario" onClick={() => elegirPlantilla(sugeridaVisible.id)}>
                  Aplicar plantilla
                </button>
              </div>
            )}
            {caminoEf === "elegir" && (
              <div>
                <p className="suave pub-caminos-intro">Una pieza lleva una foto o un video. Elegí por dónde vas.</p>
                <div className="pub-caminos">
                  <button type="button" className="pub-camino" onClick={() => irA("foto")}>
                    <b>
                      <span className="pub-camino-ico"><Icono nombre="imagen" tam={18} /></span> Foto
                    </b>
                    <span className="suave chico">Del banco, de tu compu o de un link. Después le ponés la frase y el logo.</span>
                  </button>
                  <button type="button" className="pub-camino" onClick={() => irA("video")}>
                    <b>
                      <span className="pub-camino-ico"><Icono nombre="pelicula" tam={18} /></span> Video
                    </b>
                    <span className="suave chico">Un recorte listo o un video tuyo. Después elegís el formato.</span>
                  </button>
                  {permiteCarrusel && (
                    <button type="button" className="pub-camino" onClick={() => irA("varias")}>
                      <b>
                        <span className="pub-camino-ico"><Icono nombre="imagen" tam={18} /></span> Varias fotos
                      </b>
                      <span className="suave chico">Carrusel: de 2 a 10 fotos, en el orden que elijas.</span>
                    </button>
                  )}
                </div>
              </div>
            )}

            {(caminoEf === "foto" || enVarias) && (
              <>
                <div className="pub-elegido">
                  <Icono nombre="imagen" tam={16} /> {enVarias ? "Varias fotos" : "Foto"}
                  {enVarias && <button type="button" onClick={() => irA("foto")}>Cambiar a foto</button>}
                  {!enVarias && permiteCarrusel && <button type="button" onClick={() => irA("varias")}>Cambiar a varias fotos</button>}
                  <button type="button" onClick={() => irA("video")}>Cambiar a video</button>
                </div>

                {enVarias && (
                  <div className="pub-carrusel">
                    <h3 id="pub-carrusel-titulo">Fotos del carrusel ({nFotos} de {MAX_FOTOS})</h3>
                    {nFotos === 0 ? (
                      <p className="suave chico">Elegí fotos abajo: cada una se suma a la lista, y desde acá las ordenás.</p>
                    ) : (
                      <ol className="pub-carrusel-tira" aria-labelledby="pub-carrusel-titulo">
                        {lista.map((url, k) => (
                          <li key={url} className="pub-carrusel-foto">
                            <div className={"pub-carrusel-img" + (seComponeFoto(url) && !compuestas[k] ? " componiendo" : "")}>
                              <img src={fotoVista(k) ?? url} alt={`Foto ${k + 1}`} loading="lazy" />
                              <span className="pub-carrusel-num">{k + 1}</span>
                              {k === 0 && <span className="pub-carrusel-portada">Portada</span>}
                            </div>
                            {esRed && (conFrase || conLogo) && f.usar_compuesta && (
                              <div className="pub-carrusel-diseno">
                                <select
                                  aria-label={`Qué lleva la foto ${k + 1}`}
                                  value={!disenoDe(url).compuesta ? "tal-cual" : disenoDe(url).texto === null ? "misma" : disenoDe(url).texto === "" ? "sin" : "otra"}
                                  onChange={(e) => {
                                    const v = e.target.value;
                                    setDiseno(url, v === "tal-cual" ? { compuesta: false } : v === "misma" ? { compuesta: true, texto: null } : v === "sin" ? { compuesta: true, texto: "" } : { compuesta: true, texto: disenoDe(url).texto || f.texto_imagen || " " });
                                  }}
                                >
                                  {conFrase && <option value="misma">La misma frase</option>}
                                  <option value="otra">Otra frase</option>
                                  <option value="sin">{conLogo ? (conFrase ? "Sin frase, con logo" : "Solo el logo") : "Sin frase"}</option>
                                  <option value="tal-cual">Tal cual, sin nada</option>
                                </select>
                                {disenoDe(url).compuesta && conLogo && (
                                  <label className="casilla chica">
                                    <input type="checkbox" aria-label={`Logo en la foto ${k + 1}`} checked={disenoDe(url).logo !== "Sin logo"} onChange={(e) => setDiseno(url, { logo: e.target.checked ? null : "Sin logo" })} /> Logo
                                  </label>
                                )}
                                {disenoDe(url).compuesta && disenoDe(url).texto !== null && disenoDe(url).texto !== "" && (
                                  <>
                                    <input aria-label={`Frase de la foto ${k + 1}`} value={disenoDe(url).texto!.trimStart() === "" ? "" : disenoDe(url).texto!} maxLength={400} placeholder="La frase de esta foto" onChange={(e) => setDiseno(url, { texto: e.target.value || " " })} />
                                    <input aria-label={`Firma de la foto ${k + 1}`} value={disenoDe(url).firma ?? ""} maxLength={60} placeholder={f.firma ? `Firma (si no, ${f.firma})` : "Firma de esta foto"} onChange={(e) => setDiseno(url, { firma: e.target.value || null })} />
                                  </>
                                )}
                                {disenoDe(url).compuesta && !!textoDe(url) && (
                                  <input aria-label={`Texto debajo (foto ${k + 1})`} value={disenoDe(url).subtitulo ?? ""} maxLength={200} placeholder="Texto debajo del título (carátula)" title="Para placas tipo carátula; vacío = sin texto" onChange={(e) => setDiseno(url, { subtitulo: e.target.value || null })} />
                                )}
                              </div>
                            )}
                            <div className="pub-carrusel-botones">
                              <button type="button" className="boton chico" aria-label={`Mover la foto ${k + 1} a la izquierda`} disabled={k === 0} onClick={() => moverFoto(k, -1)}>
                                ←
                              </button>
                              <button type="button" className="boton chico" aria-label={`Mover la foto ${k + 1} a la derecha`} disabled={k === nFotos - 1} onClick={() => moverFoto(k, 1)}>
                                →
                              </button>
                              <button type="button" className="boton sutil chico" aria-label={`Quitar la foto ${k + 1}`} onClick={() => quitarFoto(k)}>
                                Quitar
                              </button>
                            </div>
                          </li>
                        ))}
                      </ol>
                    )}
                    {nFotos < MIN_FOTOS && (
                      <p className="aviso chico" role="status">
                        <Icono nombre="info" tam={14} /> Faltan fotos: un carrusel lleva al menos 2.
                      </p>
                    )}
                  </div>
                )}

                <div className="pub-fuentes" role="tablist" aria-label="De dónde sale la foto">
                  {([["banco", "Banco de la Fundación"], ["archivo", "Subir de mi compu"], ["url", "Pegar un link"]] as const).map(([k, t]) => (
                    <button key={k} type="button" role="tab" aria-selected={fuente === k} className={fuente === k ? "on" : ""} onClick={() => setFuente(k)}>
                      {t}
                    </button>
                  ))}
                </div>

                {enVarias && completo && (
                  <p className="aviso chico" role="status">
                    <Icono nombre="info" tam={14} /> El carrusel ya está completo: {MAX_FOTOS} fotos. Quitá alguna para sumar otra.
                  </p>
                )}

                {fuente === "banco" && !(enVarias && completo) && (
                  <div className="pub-banco">
                    <label htmlFor="pub-busq">Imagen {canal === "wordpress" ? "(la destacada de la entrada)" : ""}</label>
                    <div className="pieza-banco-buscar">
                      <input id="pub-busq" value={f.imagen_busqueda} onChange={(e) => set("imagen_busqueda", e.target.value)} placeholder="Buscar en el banco de la Fundación: ej. amanecer montaña calma" onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), buscarFotos(f.imagen_busqueda))} />
                      <button type="button" className="boton" onClick={() => buscarFotos(f.imagen_busqueda)} disabled={buscando}>
                        <Icono nombre="buscar" tam={16} /> {buscando ? "Buscando…" : "Buscar"}
                      </button>
                    </div>
                    <AvisoBanco fotos={fotos} />
                    {enVarias ? (
                      <div className="pieza-fotos" role="group" aria-label="Elegí las fotos para sumar al carrusel">
                        {fotos?.map((x) => (
                          <button key={x.id} type="button" className={"pieza-foto" + (lista.includes(x.url) ? " elegida" : "")} onClick={() => agregarFoto(x.url)} aria-label={`Sumar ${x.titulo || "#" + x.id}`} title={x.titulo || `#${x.id}`}>
                            <img src={x.miniatura} alt="" loading="lazy" />
                            <span className="chico">{lista.includes(x.url) ? "en el carrusel" : (x.titulo || `#${x.id}`).slice(0, 28)}</span>
                          </button>
                        ))}
                        {buscando && fotos === null && [1, 2, 3].map((i) => <Hueso key={i} ancho={112} alto={132} radio={10} />)}
                      </div>
                    ) : (
                    <div className="pieza-fotos" role="radiogroup" aria-label="Elegí una foto">
                      {f.imagen_url && !fotos?.some((x) => x.url === f.imagen_url) && (
                        <button type="button" className="pieza-foto elegida" role="radio" aria-checked="true" title={f.imagen_url}>
                          <img src={f.imagen_url} alt="" loading="lazy" />
                          <span className="chico">la elegida</span>
                        </button>
                      )}
                      {fotos?.map((x) => (
                        <button key={x.id} type="button" className={"pieza-foto" + (f.imagen_url === x.url ? " elegida" : "")} onClick={() => (set("imagen_url", x.url), setUrlManual(""), setFuenteFoto("banco"))} role="radio" aria-checked={f.imagen_url === x.url} title={x.titulo || `#${x.id}`}>
                          <img src={x.miniatura} alt={x.titulo || ""} loading="lazy" />
                          <span className="chico">{(x.titulo || `#${x.id}`).slice(0, 28)}</span>
                        </button>
                      ))}
                      {buscando && fotos === null && [1, 2, 3].map((i) => <Hueso key={i} ancho={112} alto={132} radio={10} />)}
                    </div>
                    )}
                    {fotos && fotos.length === 0 && !buscando && <p className="suave chico">El banco no tiene nada para esa búsqueda. Probá otras palabras, o subí una foto de tu compu o pegá un link.</p>}
                  </div>
                )}

                {fuente === "archivo" && !(enVarias && completo) && (
                  <div className="pub-banco">
                    <ZonaArchivo titulo="Arrastrá una imagen o elegila" detalle="JPG, PNG o WebP. Se guarda en el banco de la Fundación para que la pueda usar el equipo." accept="image/jpeg,image/png,image/webp" etiqueta="Archivo de imagen" ocupado={subiendo} onArchivo={subirArchivo} />
                    {subiendo && <p className="suave chico" role="status">Subiendo al banco de la Fundación…</p>}
                    {avisoSubida && <div className="aviso chico">{avisoSubida}</div>}
                    {!enVarias && f.imagen_url && fuenteFoto === "subida" && <p className="suave chico">Quedó elegida: {nombreSubida || "tu imagen"}.</p>}
                  </div>
                )}

                {fuente === "url" && !(enVarias && completo) && (
                  <div className="pub-banco">
                    <label>
                      Link de una imagen que ya está en internet
                      <input
                        type="url"
                        value={urlManual}
                        onChange={(e) => {
                          setUrlManual(e.target.value);
                          if (!enVarias && /^https?:\/\/\S+$/i.test(e.target.value.trim())) (set("imagen_url", e.target.value.trim()), setFuenteFoto("link"));
                        }}
                        onKeyDown={(e) => {
                          if (enVarias && e.key === "Enter") (e.preventDefault(), sumarLink());
                        }}
                        placeholder="https://…"
                        inputMode="url"
                      />
                    </label>
                    {enVarias && (
                      <button type="button" className="boton" onClick={sumarLink} disabled={!/^https:\/\/\S+$/i.test(urlManual.trim())}>
                        Sumar al carrusel
                      </button>
                    )}
                    <span className="suave chico">Tiene que ser un link directo a la imagen (termina en .jpg o .png){enVarias ? " y empezar con https" : ""}.</span>
                  </div>
                )}

                {esRed && (!enVarias || nFotos > 0) && (
                  <div className="pub-diseno">
                    <h3>{enVarias ? "Frase, formato y logo de las fotos" : conFrase ? "Con la frase encima" : "Frase, formato y logo"}</h3>
                    {enVarias && <p className="suave chico">Van en todas las fotos del carrusel. Debajo de cada foto podés ponerle otra frase, sacársela o dejarla tal cual.</p>}
                    {/* (14/12, weekly) la plantilla de campaña va arriba de los controles: con una elegida, casi todo queda fijo */}
                    {plantillasDelCanal.length > 0 && (
                      <label className="pub-plantilla">
                        Plantilla <span className="suave chico">(el diseño base de la campaña: fija casi todo y vos ponés lo que varía)</span>
                        <select value={plantilla ? plantilla.id : ""} onChange={(e) => elegirPlantilla(e.target.value)}>
                          <option value="">{f.plantilla_id && !plantilla ? "Personalizada (la plantilla ya no está)" : "Sin plantilla (diseño libre)"}</option>
                          {plantillasDelCanal.map((x) => (
                            <option key={x.id} value={x.id}>
                              {x.nombre}
                              {x.proyecto_nombre ? ` · ${x.proyecto_nombre}` : ""}
                            </option>
                          ))}
                        </select>
                        {plantilla?.descripcion && <span className="suave chico">{plantilla.descripcion}</span>}
                      </label>
                    )}
                    {esVariable("frase") && (
                    <label>
                      Texto sobre la imagen <span className="suave chico">(va encima de {enVarias ? "cada foto" : "la foto"}, no es el caption)</span>
                      <input value={f.texto_imagen} onChange={(e) => set("texto_imagen", e.target.value)} maxLength={400} placeholder="ej. La gratitud es la llave de la alegría" />
                    </label>
                    )}
                    {!enVarias && conFrase && esVariable("bajada") && (
                      <label>
                        Texto debajo del título <span className="suave chico">(para placas tipo carátula; vacío = sin texto)</span>
                        <input value={f.subtitulo} onChange={(e) => set("subtitulo", e.target.value)} maxLength={200} placeholder="ej. Tres pasos para empezar el día" />
                      </label>
                    )}
                    {plantilla && conFrase && esVariable("firma") && (
                      <label>
                        Firma
                        <input value={f.firma} onChange={(e) => set("firma", e.target.value)} maxLength={60} />
                      </label>
                    )}
                    {plantilla && f.imagen_url && (
                      <p className="suave chico pub-avanzado-nota">
                        Lo demás lo fija la plantilla: {[plantilla.parametros.formato?.[canal], plantilla.parametros.tipografia, plantilla.parametros.peso, plantilla.parametros.logo && plantilla.parametros.logo !== "Sin logo" ? `logo ${plantilla.parametros.logo}` : "sin logo"].filter(Boolean).join(", ")}.{" "}
                        <button type="button" className="boton sutil chico" onClick={() => setAvanzado((a) => !a)} aria-expanded={avanzado}>
                          <Icono nombre="chevron" tam={14} /> Avanzado
                        </button>
                      </p>
                    )}
                    {f.imagen_url && (!plantilla || avanzado) && (
                      <>
                        {plantilla && <p className="aviso chico pub-avanzado-aviso">Si cambiás alguno de estos valores, la pieza deja de usar la plantilla «{plantilla.nombre}» y queda como diseño personalizado.</p>}
                        <div className="pub-fila">
                          {!esHistoria && (
                          <label>
                            Formato
                            <select value={f.formato} onChange={(e) => setCtrl("formato", e.target.value)}>
                              {Object.entries(op.formatos).filter(([k]) => k !== "historia" && ((canal !== "instagram" && !enVarias) || k === "cuadrado" || k === "vertical" || k === "retrato")).map(([k, [w, h]]) => (
                                <option key={k} value={k}>
                                  {k} ({w}×{h}){k === "retrato" ? ", nuevo posteo de Instagram" : ""}
                                </option>
                              ))}
                            </select>
                          </label>
                          )}
                          <label>
                            Logo
                            <select value={f.logo} onChange={(e) => setCtrl("logo", e.target.value)}>
                              {op.logos.map((l) => (
                                <option key={l}>{l}</option>
                              ))}
                            </select>
                          </label>
                          <label>
                            Posición del logo
                            <select value={f.posicion_logo} onChange={(e) => setCtrl("posicion_logo", e.target.value)} disabled={!conLogo}>
                              {op.posiciones_logo.map((l) => (
                                <option key={l}>{l}</option>
                              ))}
                            </select>
                          </label>
                        </div>
                        {/* (15/12, Beto) encuadre con grilla de nueve y acercamiento: qué parte de la foto queda al recortarla al formato */}
                        <Encuadre valor={f.encuadre} acercamiento={f.acercamiento} encuadres={op.encuadres} max={op.acercamiento_max} nota={enVarias ? "vale para todas las fotos del carrusel" : salidasExtra.length ? "el de la salida principal; abajo, uno por salida" : undefined} onEncuadre={(v) => setCtrl("encuadre", v)} onAcercamiento={(z) => setCtrl("acercamiento", z)} />
                        {/* (15/12, Beto) encuadre propio por salida extra: la historia suele necesitar más aire arriba que el cuadrado */}
                        {salidasExtra.length > 0 && (
                          <div className="pub-salidas-encuadre">
                            <p className="suave chico">Encuadre por salida (si no se toca, el mismo de arriba):</p>
                            {salidasExtra.map((s) => (
                              <div key={claveSalida(s)} className="pub-fila">
                                <label>
                                  {etiquetaSalida(s)} · encuadre
                                  <select aria-label={`Encuadre de ${etiquetaSalida(s)}`} value={s.encuadre ?? ""} onChange={(e) => setSalida(s, { encuadre: e.target.value || null })}>
                                    <option value="">igual que la principal</option>
                                    {(op.encuadres ?? []).map((k) => (
                                      <option key={k} value={k}>
                                        {k}
                                      </option>
                                    ))}
                                  </select>
                                </label>
                                <label>
                                  Acercamiento
                                  <input type="number" aria-label={`Acercamiento de ${etiquetaSalida(s)}`} min={1} max={op.acercamiento_max ?? 3} step={0.1} value={s.acercamiento ?? ""} placeholder="igual" onChange={(e) => setSalida(s, { acercamiento: e.target.value === "" ? null : Math.max(1, Math.min(op.acercamiento_max ?? 3, Number(e.target.value))) })} />
                                </label>
                              </div>
                            ))}
                          </div>
                        )}
                        {conFrase && (
                          <div className="pub-fila">
                            {!(plantilla && esVariable("firma")) && (
                            <label>
                              Firma
                              <input value={f.firma} onChange={(e) => setCtrl("firma", e.target.value)} maxLength={60} />
                            </label>
                            )}
                            <label>
                              Tipografía
                              <select value={f.tipografia} onChange={(e) => setCtrl("tipografia", e.target.value)}>
                                {op.tipografias.map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                            <label>
                              Peso
                              <select value={f.peso} onChange={(e) => setCtrl("peso", e.target.value)}>
                                {op.pesos.map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                            <label title="Automático: el más grande con el que entra la frase. Un tamaño fijo igual se achica si el texto no entra">
                              Tamaño del título
                              <select value={f.tamano} onChange={(e) => setCtrl("tamano", e.target.value)}>
                                {(op.tamanos ?? ["automático"]).map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                            <label title="Para fotos con fondo muy claro: el texto oscuro y el fondo se aclara detrás de la frase">
                              Color del texto
                              <select value={f.color} onChange={(e) => setCtrl("color", e.target.value)}>
                                {(op.colores ?? ["blanco"]).map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                            <label>
                              Posición del texto
                              <select value={f.posicion} onChange={(e) => setCtrl("posicion", e.target.value)}>
                                {op.posiciones.map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                            <label>
                              Alineación
                              <select value={f.alineacion} onChange={(e) => setCtrl("alineacion", e.target.value)}>
                                {op.alineaciones.map((l) => (
                                  <option key={l}>{l}</option>
                                ))}
                              </select>
                            </label>
                          </div>
                        )}
                        {conFrase && (
                          <label className="casilla" title="Mide el brillo de la foto justo donde cae la frase; si el contraste no llega a 4,5:1, sube el velo (o el aclarado, con texto oscuro) hasta que llegue, y avisa">
                            <input type="checkbox" checked={f.velo_auto} onChange={(e) => setCtrl("velo_auto", e.target.checked)} /> Velo automático: si la foto es clara, sube el velo hasta que la frase se lea (y avisa abajo de la vista previa).
                          </label>
                        )}
                        {(conFrase || conLogo) && (
                          <label className="casilla">
                            <input type="checkbox" checked={f.usar_compuesta} onChange={(e) => setCtrl("usar_compuesta", e.target.checked)} /> Publicar así ({enVarias ? "las fotos" : "la foto"} con {conFrase ? "la frase" : "el logo"} encima). Si lo destildás, {enVarias ? "se publican las fotos solas" : "se publica la foto sola"} y el texto queda solo en el registro.
                          </label>
                        )}
                      </>
                    )}
                    {f.imagen_url && (
                      <>
                        {esHistoria && <p className="suave chico">Historia de {info?.texto_canal || canal}: dura 24 h y no lleva {canal === "facebook" ? "texto" : "caption"}. El texto de la pieza queda solo en el registro.{!(conFrase || conLogo) || !f.usar_compuesta ? ` La foto sale tal cual; si no es vertical 9:16, ${info?.texto_canal || canal} la recorta.` : ""}</p>}
                        {errorCompuesta && <div className="aviso error chico">{errorCompuesta}</div>}
                      </>
                    )}
                  </div>
                )}
              </>
            )}

            {caminoEf === "video" && (
              <>
                <div className="pub-elegido">
                  <Icono nombre="pelicula" tam={16} /> Video
                  {!soloVideo && (
                    <button type="button" onClick={() => irA("foto")}>Cambiar a foto</button>
                  )}
                </div>

                <div className="pub-fuentes" role="tablist" aria-label="De dónde sale el video">
                  {([["recortes", "Recortes listos"], ["subir", "Subir un video mío"]] as const).map(([k, t]) => (
                    <button key={k} type="button" role="tab" aria-selected={fuenteV === k} className={fuenteV === k ? "on" : ""} onClick={() => setFuenteV(k)}>
                      {t}
                    </button>
                  ))}
                </div>

                {fuenteV === "recortes" && <ElegirRecorte onElegir={elegirVideo} elegido={f.video_url} />}
                {fuenteV === "subir" && (
                  <div className="pub-banco">
                    <ZonaArchivo titulo="Arrastrá un video o elegilo" detalle="MP4 o MOV, hasta 200 MB. Queda en Mis recortes como «subido»." accept="video/mp4,video/quicktime,.mp4,.mov" etiqueta="Archivo de video" onArchivo={(a) => setVideoParaSubir(a)} />
                  </div>
                )}
                {videoParaSubir && (
                  <SubirVideo
                    archivoInicial={videoParaSubir}
                    onCerrar={() => setVideoParaSubir(null)}
                    onSubido={async (id) => {
                      setVideoParaSubir(null);
                      const r = id ? await api.recorte(id).catch(() => null) : null;
                      if (r && r.estado === "listo" && r.url) {
                        elegirVideo(r);
                        avisar("Video subido: ya está elegido para la pieza.");
                      } else {
                        avisar("Video subido. Cuando esté listo aparece en «Recortes listos».");
                        setFuenteV("recortes");
                      }
                    }}
                  />
                )}

                <div className="pub-diseno">
                  <h3>Formato</h3>
                  <div className="pub-fila-formato">
                    <span className="pub-chip-formato">{conVideo ? (f.video_formato === "horizontal" ? "Horizontal" : "Vertical") : "Lo define el video que elijas"}</span>
                    <span className="suave chico">{avisoVideo}</span>
                  </div>
                </div>
              </>
            )}

            <div className="acciones">
              <button type="button" className="boton" onClick={() => setPaso(1)}>
                Volver
              </button>
              {/* (5/11, coordinador) se puede seguir sin foto ni video: el paso 3 avisa qué falta y deja «Guardar borrador» (Julián, 2/11: diseñó a medias y no podía retomar) */}
              <button type="button" className="boton primario" onClick={() => setPaso(3)}>
                Siguiente: cuándo y enviar <Icono nombre="chevron" tam={16} />
              </button>
            </div>
          </Paso>

          {/* ---------- Paso 3: cuándo y enviar ---------- */}
          <Paso data-ayuda="disenar.cuando" n={3} titulo="Cuándo y enviar" resumen={resumen3} abierto={paso === 3} hecho={false} onAbrir={() => canal && setPaso(3)} deshabilitado={!canal}>
            <Programar f={f} set={set} />
            {canal && info && (
              <div className={"pub-aviso " + modo}>
                <Icono nombre={modo === "real" ? "alerta" : "info"} tam={16} />
                <span>
                  {textoAviso(info, fechaIso)}
                  {/* (12/11, Franco) YouTube no tiene un «tipo Short» que se elija: un video vertical de hasta 3 minutos se muestra como Short solo */}
                  {canal === "youtube" && conVideo && f.video_url && (f.video_formato === "vertical" ? " YouTube lo va a mostrar como Short (video vertical de menos de 3 minutos)." : " YouTube lo va a mostrar como video normal (horizontal).")}
                </span>
              </div>
            )}
            <p className="suave chico">
              Lo revisa {op.aprobadores.join(", ") || "un aprobador"}. «Ver cómo quedaría» arma la pieza sin mandarla.
              {op.aprueba && " Vos también lo aprobás desde Aprobación."}
            </p>
            {faltas.length > 0 && canal && (
              <p className="suave chico">
                <Icono nombre="alerta" tam={14} /> Antes de enviar: {faltas.join(", ")}.
              </p>
            )}
            <div className="acciones pub-enviar">
              <button type="button" className="boton primario grande" onClick={() => mandar("aprobar")} disabled={enviando !== null || !puedeProponer || faltas.length > 0} title={motivoNoProponer || undefined}>
                <Icono nombre="check" /> {enviando === "aprobar" ? "Enviando…" : etiquetaPrincipal}
              </button>
              <button type="button" className="boton" onClick={() => mandar("simulado")} disabled={enviando !== null || !canal || modo === "apagado" || faltaTexto || faltaTitulo || (esReel && !conVideo) || faltaFotoIG || faltanFotos || !hayPieza} title="Arma la pieza tal cual saldría y la muestra. No manda nada; queda como prueba en Mis publicaciones.">
                <Icono nombre="ojo" /> {enviando === "simulado" ? "Armando…" : "Ver cómo quedaría"}
              </button>
              <button type="button" className="boton" onClick={() => mandar("borrador")} disabled={enviando !== null || !canal} title="Guarda todo sin mandar nada; se retoma desde Mis publicaciones.">
                <Icono nombre="lapiz" /> {enviando === "borrador" ? "Guardando…" : f.borrador_id ? "Guardar cambios" : "Guardar borrador"}
              </button>
            </div>
            {motivoNoProponer && canal && <p className="suave chico">{motivoNoProponer}</p>}
          </Paso>
        </div>

        <aside className="pub-previa" data-ayuda="disenar.previa">
          <div className="pub-previa-cabecera">
            <h2>
              <Icono nombre="ojo" tam={16} /> Así se vería
            </h2>
            {info && <span className="chip suave">{info.texto_canal}</span>}
          </div>
          {/* (15/12, Beto) dos solapas: la maqueta del canal y la pieza a 128 px, como en la grilla del perfil */}
          {esRed && imagenSola && (
            <div className="pub-previa-solapas" role="tablist" aria-label="Vista previa">
              <button type="button" role="tab" aria-selected={solapaPrevia === "normal"} className={solapaPrevia === "normal" ? "on" : ""} onClick={() => setSolapaPrevia("normal")}>
                Como se ve
              </button>
              <button type="button" role="tab" aria-selected={solapaPrevia === "grilla"} className={solapaPrevia === "grilla" ? "on" : ""} onClick={() => setSolapaPrevia("grilla")} title="La pieza a 128 px, el tamaño de la grilla del perfil: ahí se nota si la frase se lee">
                <Icono nombre="grilla" tam={14} /> ¿Se lee en la grilla?
              </button>
            </div>
          )}
          {solapaPrevia === "grilla" && esRed && imagenSola ? (
            <PreviaGrilla src={imagenSola} formato={f.formato} textoImagen={f.texto_imagen} />
          ) : salidasExtra.length > 0 && !!f.imagen_url ? (
            /* (15/12, Beto) con varias salidas, las versiones en fila: la principal (la compuesta de siempre) y cada salida extra compuesta
               con su formato y su encuadre */
            <PreviasSalidas
              previa={previa}
              items={[
                { clave: claveSalida(principal), etiqueta: etiquetaSalida(principal), canal, formato: principal.formato, datos: null, imagenSrc: previa.imagenSrc, componiendo: !!previa.componiendo },
                ...salidasExtra.map((s) => ({ clave: claveSalida(s), etiqueta: etiquetaSalida(s), canal: s.canal, formato: formatoSalida(s), datos: seCompone ? { ...datosComposicion(), formato: formatoSalida(s), encuadre: s.encuadre ?? f.encuadre, acercamiento: s.acercamiento ?? f.acercamiento } : null, imagenSrc: f.imagen_url, componiendo: false })),
              ]}
            />
          ) : (
            <VistaPrevia d={previa} />
          )}
          {avisoVelo && seCompone && (
            <p className="aviso chico pub-aviso-velo" role="status">
              <Icono nombre="info" tam={14} /> {avisoVelo}
            </p>
          )}
          {esRed && !conVideo && (conFrase || conLogo) && !f.usar_compuesta && <p className="suave chico">{enVarias ? "Se publican las fotos solas." : "Se publica la foto sola."}</p>}
          {esRed && (imagenSola || (canal === "instagram" && (esHistoria || esReel))) && (
            <div className="pub-previa-acciones">
              {canal === "instagram" && (esHistoria || esReel) && (
                <label className="casilla chica" title="Arriba la cabecera, abajo la barra de respuesta y, en un reel, los botones a la derecha: ahí no va nada importante">
                  <input type="checkbox" checked={conZonas} onChange={(e) => setConZonas(e.target.checked)} /> Zonas que tapa Instagram
                </label>
              )}
              {imagenSola && (
                <button type="button" className="boton sutil chico" onClick={() => setAmpliada(true)} title="La pieza sola, sin el marco de la red y en grande">
                  <Icono nombre="lupaMas" tam={14} /> Ver la pieza sola
                </button>
              )}
              {seCompone && (
                <>
                  <button type="button" className="boton sutil chico" onClick={() => descargar(1)} disabled={descargando !== null || !compuesta} title="Descarga el JPG tal cual se publica (1080 px de ancho)">
                    <Icono nombre="descargar" tam={14} /> {descargando === 1 ? "Armando…" : "JPG 1080"}
                  </button>
                  <button type="button" className="boton sutil chico" onClick={() => descargar(2)} disabled={descargando !== null || !compuesta} title="Descarga el JPG al doble de tamaño (2160 px de ancho), para imprimir o retocar">
                    <Icono nombre="descargar" tam={14} /> {descargando === 2 ? "Armando…" : "JPG 2160"}
                  </button>
                </>
              )}
            </div>
          )}
        </aside>
      </div>
      {ampliada && imagenSola && (
        <Modal titulo="La pieza sola" onCerrar={() => setAmpliada(false)} ancho={920}>
          <div className={"pub-pieza-sola" + (f.formato === "historia" || esReel ? " vertical" : "")}>
            <img src={imagenSola} alt={f.texto_imagen ? `La pieza: ${f.texto_imagen}` : "La pieza"} />
          </div>
          <p className="suave chico">Sin el marco de {info?.texto_canal || canal}: lo que se publica, tal cual. {op.formatos[f.formato] ? `${op.formatos[f.formato][0]}×${op.formatos[f.formato][1]} px.` : ""}</p>
        </Modal>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
/** (15/12, Beto) Las versiones de una misma pieza en fila: la principal (ya compuesta) y cada salida extra, que se compone acá con su formato
 *  y su encuadre (POST /publicar/componer, de a una, con un pequeño retardo). `datos` null = no se compone: se muestra la foto tal cual. */
export function PreviasSalidas({ items, previa }: { items: { clave: string; etiqueta: string; canal: string; formato: string | null; datos: Record<string, unknown> | null; imagenSrc: string | null; componiendo: boolean }[]; previa: DatosPrevia }) {
  const [imgs, setImgs] = useState<Record<string, string>>({});
  const clave = JSON.stringify(items.map((i) => [i.clave, i.datos]));
  useEffect(() => {
    const ctl = new AbortController();
    const urls: string[] = [];
    const t = window.setTimeout(async () => {
      const salida: Record<string, string> = {};
      for (const it of items) {
        if (!it.datos || ctl.signal.aborted) continue;
        try {
          const u = await apiPublicar.componer(it.datos, ctl.signal);
          if (ctl.signal.aborted) {
            URL.revokeObjectURL(u);
            return;
          }
          urls.push(u);
          salida[it.clave] = u;
          setImgs({ ...salida });
        } catch {
          if (ctl.signal.aborted) return;
        }
      }
    }, 600);
    return () => {
      window.clearTimeout(t);
      ctl.abort();
      urls.forEach((u) => URL.revokeObjectURL(u));
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [clave]);
  return (
    <div className="pub-salidas-fila" data-testid="previas-salidas">
      {items.map((it) => (
        <figure key={it.clave} className="pub-salida-previa">
          <figcaption className="chico">
            <strong>{it.etiqueta}</strong>
          </figcaption>
          <VistaPrevia d={{ ...previa, canal: it.canal, formato: it.formato, imagenSrc: it.datos ? imgs[it.clave] ?? null : it.imagenSrc, imagenes: null, componiendo: it.datos ? !imgs[it.clave] : it.componiendo, zonas: null }} compacta />
        </figure>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
/** (15/12, Beto) «¿Se lee en la grilla?»: la pieza a 128 px entre celdas vacías, como se ve en la grilla del perfil y en el feed del celular. */
function PreviaGrilla({ src, formato, textoImagen }: { src: string; formato: string; textoImagen: string }) {
  const vertical = formato === "historia";
  return (
    <div className="pub-grilla-ig" data-testid="previa-grilla">
      <div className={"pub-grilla-celdas" + (vertical ? " vertical" : "")} aria-label="La pieza a 128 px, como en la grilla del perfil">
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="pub-grilla-celda">
            {i === 1 && <img src={src} alt={textoImagen ? `La pieza a 128 px: ${textoImagen}` : "La pieza a 128 px"} width={128} />}
          </div>
        ))}
      </div>
      <p className="suave chico">Así de chica se ve en la grilla del perfil y pasando el feed en el celular. Si la frase no se lee acá, achicá el texto, dejá menos palabras o subí el contraste.</p>
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
function Paso({ "data-ayuda": ayuda, n, titulo, resumen, abierto, hecho, deshabilitado = false, onAbrir, children }: { "data-ayuda"?: string; n: number; titulo: string; resumen: string; abierto: boolean; hecho: boolean; deshabilitado?: boolean; onAbrir: () => void; children: React.ReactNode }) {
  return (
    <section {...(ayuda ? { "data-ayuda": ayuda } : {})} className={"pub-paso" + (abierto ? " abierto" : "") + (deshabilitado ? " deshabilitado" : "")} aria-labelledby={`paso-${n}`}>
      <button type="button" className="pub-paso-cabecera" onClick={onAbrir} disabled={deshabilitado || abierto} aria-expanded={abierto}>
        <span className={"pub-paso-num" + (hecho && !abierto ? " hecho" : "")}>{hecho && !abierto ? <Icono nombre="check" tam={14} /> : n}</span>
        <span className="pub-paso-textos">
          <span id={`paso-${n}`} className="pub-paso-titulo">
            {titulo}
          </span>
          {!abierto && <span className="pub-paso-resumen suave chico">{resumen}</span>}
        </span>
        {!abierto && !deshabilitado && (
          <span className="pub-paso-editar chico">
            <Icono nombre="lapiz" tam={14} /> Editar
          </span>
        )}
      </button>
      {abierto && <div className="pub-paso-cuerpo">{children}</div>}
    </section>
  );
}

/** (2/11, Franco) Elegir un recorte listo sin salir de Diseñar: los míos y los del equipo, con miniatura y link al editor. */
function ElegirRecorte({ onElegir, elegido = null }: { onElegir: (r: Recorte) => void; elegido?: string | null }) {
  const [lista, setLista] = useState<Recorte[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let vivo = true;
    Promise.all([api.recortes("mios"), api.recortes("equipo").catch(() => [] as Recorte[])])
      .then(([mios, equipo]) => {
        if (!vivo) return;
        const vistos = new Set<string>();
        const todos = [...mios, ...equipo].filter((r) => r.estado === "listo" && r.url && !vistos.has(r.id) && vistos.add(r.id));
        setLista(todos);
      })
      .catch((e) => vivo && setError(e instanceof ErrorApi ? e.message : "No pude traer los recortes."));
    return () => {
      vivo = false;
    };
  }, []);
  return (
    <div className="pub-recortes">
      <p className="suave chico">
        Los que ya están listos en Mis recortes. Si falta alguno, pedilo desde la tarjeta del chat; para ajustarlo (tramo, subtítulos, pausas) abrilo en el editor desde <Link to="/recortes">Mis recortes</Link>.
      </p>
      {error && <div className="aviso error">{error}</div>}
      {lista === null && !error && (
        <div className="pieza-fotos">
          {[1, 2, 3].map((i) => (
            <Hueso key={i} ancho={160} alto={120} radio={10} />
          ))}
        </div>
      )}
      {lista && lista.length === 0 && (
        <p className="suave chico">
          No hay recortes listos. Pedí uno desde el chat (el bot propone recortes de los videos) o desde <Link to="/recortes">Mis recortes</Link>; tardan unos 15 minutos.
        </p>
      )}
      {lista && lista.length > 0 && (
        <div className="pieza-fotos pub-recortes-lista" role="list">
          {lista.map((r) => (
            <div key={r.id} className={"pieza-foto pub-recorte" + (elegido && r.url === elegido ? " elegida" : "")} role="listitem">
              {r.miniatura ? <img src={r.miniatura} alt="" loading="lazy" /> : r.subido && r.url ? <video src={r.url} preload="metadata" muted playsInline /> : <div className="pub-recorte-sin" />}
              <span className="chico pub-recorte-titulo" title={r.titulo || ""}>{(r.titulo || "(sin título)").slice(0, 48)}</span>
              <span className="suave chico">
                {r.formato} · {Math.round((r.fin_ms - r.inicio_ms) / 1000)} s{r.propio ? "" : " · del equipo"}
              </span>
              <span className="pub-recorte-acciones">
                <button type="button" className="boton primario chico" onClick={() => onElegir(r)}>
                  {elegido && r.url === elegido ? "Elegido" : "Usar este"}
                </button>
                {!r.subido && (
                  <Link to={`/recortes/${r.id}`} className="boton sutil chico" title="Abrir en el editor de recortes">
                    Editar
                  </Link>
                )}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/** (5/11, Franco) Zona para arrastrar un archivo o elegirlo (foto de la compu o video propio). */
function ZonaArchivo({ titulo, detalle, accept, etiqueta, ocupado = false, onArchivo }: { titulo: string; detalle: string; accept: string; etiqueta: string; ocupado?: boolean; onArchivo: (a: File) => void }) {
  const ref = useRef<HTMLInputElement>(null);
  const [encima, setEncima] = useState(false);
  const recibir = (a: File | undefined) => {
    if (a) onArchivo(a);
    if (ref.current) ref.current.value = "";
  };
  return (
    <div
      className={"pub-zona" + (encima ? " encima" : "")}
      onDragOver={(e) => (e.preventDefault(), setEncima(true))}
      onDragLeave={() => setEncima(false)}
      onDrop={(e) => (e.preventDefault(), setEncima(false), !ocupado && recibir(e.dataTransfer.files?.[0]))}
    >
      <b>{titulo}</b>
      <span className="chico suave">{detalle}</span>
      <input ref={ref} type="file" accept={accept} aria-label={etiqueta} hidden disabled={ocupado} onChange={(e) => recibir(e.target.files?.[0])} />
      <button type="button" className="boton" onClick={() => ref.current?.click()} disabled={ocupado}>
        Elegir archivo
      </button>
    </div>
  );
}

function Programar({ f, set }: { f: PiezaForm; set: <K extends keyof PiezaForm>(k: K, v: PiezaForm[K]) => void }) {
  const programar = !!f.fecha;
  const hoy = new Date();
  const enDias = (n: number, h = "09:00") => {
    const d = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() + n);
    set("fecha", `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`);
    set("hora", h);
  };
  const proximoLunes = ((8 - hoy.getDay()) % 7) || 7;
  return (
    <div className="pub-programar">
      <div className="pub-cuando" role="radiogroup" aria-label="Cuándo sale">
        <label className={"pub-cuando-op" + (!programar ? " activo" : "")}>
          <input type="radio" name="cuando" checked={!programar} onChange={() => set("fecha", null)} />
          <Icono nombre="enviar" tam={16} /> Cuanto antes
        </label>
        <label className={"pub-cuando-op" + (programar ? " activo" : "")}>
          <input type="radio" name="cuando" checked={programar} onChange={() => (set("fecha", manana()), set("hora", f.hora || "09:00"))} />
          <Icono nombre="calendario" tam={16} /> Programar para una fecha
        </label>
      </div>
      {programar && (
        <div className="pub-fecha">
          <label>
            Día
            <input type="date" value={f.fecha || ""} min={`${hoy.getFullYear()}-${String(hoy.getMonth() + 1).padStart(2, "0")}-${String(hoy.getDate()).padStart(2, "0")}`} onChange={(e) => set("fecha", e.target.value || null)} />
          </label>
          <label>
            Hora <span className="suave">(Argentina)</span>
            <input type="time" value={f.hora || "09:00"} onChange={(e) => set("hora", e.target.value)} step={300} />
          </label>
          <div className="pub-atajos-fecha">
            <button type="button" className="boton chico" onClick={() => enDias(1)}>
              Mañana 9:00
            </button>
            <button type="button" className="boton chico" onClick={() => enDias(1, "18:00")}>
              Mañana 18:00
            </button>
            <button type="button" className="boton chico" onClick={() => enDias(proximoLunes)}>
              Lunes 9:00
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
function ResultadoPanel({ resultado, previa, canal, info, ajena = false, onVolver, onNueva }: { resultado: Resultado; previa: DatosPrevia; canal: string; info: { texto_canal: string } | null; ajena?: boolean; onVolver: () => void; onNueva: () => void }) {
  // (4/11) la pieza de otra persona editada en colaboración no está en «Mis publicaciones» de quien la editó: se abre la pieza
  const idPieza = resultado.tipo === "borrador" ? resultado.id : (resultado.r as { id?: string | null }).id;
  const nombre = info?.texto_canal || canal;
  let ok = true;
  let titulo = "";
  let detalle: string | undefined;
  let avisos: string[] = [];
  const links: { texto: string; url: string }[] = [];
  let mostrarPrevia = false;
  let imagenFinal: string | null = null;
  let imagenesFinal: string[] | null = null;
  // (15/12, Beto) varias salidas: una vista previa por salida, en fila
  let fila: { clave: string; etiqueta: string; canal: string; formato: string | null; imagenSrc: string | null }[] = [];
  if (resultado.tipo === "borrador") {
    titulo = resultado.cambios ? "Cambios guardados" : "Borrador guardado";
    detalle = resultado.mensaje;
  } else if (resultado.tipo === "aprobacion") {
    titulo = "Enviada a aprobación";
    detalle = resultado.r.mensaje;
    avisos = resultado.r.avisos;
    imagenFinal = resultado.r.imagen_url;
    mostrarPrevia = true;
    fila = (resultado.r.piezas ?? []).map((x) => ({ clave: x.id, etiqueta: x.etiqueta, canal: x.canal, formato: x.formato, imagenSrc: x.imagen_url || previa.imagenSrc }));
  } else {
    const r = resultado.r;
    ok = r.ok;
    titulo = !r.ok ? "No se pudo" : r.encolada ? "Quedó programada" : r.simulado ? `Así quedaría en ${nombre}` : r.modo === "borrador" ? "Borrador creado en WordPress" : `Enviada a ${nombre}`;
    detalle = r.aviso;
    avisos = r.avisos;
    imagenFinal = r.imagen_url;
    imagenesFinal = r.imagenes ?? null;
    mostrarPrevia = r.simulado || !!r.pieza;
    fila = (r.salidas_resultado ?? []).map((x, i) => ({ clave: `${x.canal}:${x.formato}:${i}`, etiqueta: x.etiqueta, canal: x.canal, formato: x.formato, imagenSrc: x.imagen_url || previa.imagenSrc }));
    if (r.link_editar) links.push({ texto: "Abrir el borrador en WordPress", url: r.link_editar });
    if (r.link && canal === "youtube") links.push({ texto: "Ver el video en YouTube", url: r.link });
    if (r.link && canal === "wordpress" && !r.link_editar) links.push({ texto: "Ver la entrada", url: r.link });
    if (r.permalink) links.push({ texto: "Ver la publicación", url: r.permalink });
  }
  return (
    <div className="pagina publicar">
      <Cabecera titulo="Diseñar" />
      <div className={"pub-resultado" + (ok ? "" : " error")} role="status">
        <div className="pub-resultado-cabecera">
          <Icono nombre={ok ? "check" : "alerta"} tam={22} />
          <h2>{titulo}</h2>
        </div>
        {detalle && <p>{detalle}</p>}
        {avisos.map((a, i) => (
          <div key={i} className="aviso chico">
            <Icono nombre="alerta" tam={14} /> {a}
          </div>
        ))}
        {links.length > 0 && (
          <div className="acciones">
            {links.map((l) => (
              <a key={l.url} className="boton" href={l.url} target="_blank" rel="noreferrer">
                <Icono nombre="externo" tam={16} /> {l.texto}
              </a>
            ))}
          </div>
        )}
        <div className="acciones">
          {ajena ? (
            <Link className="boton primario" to={idPieza ? `/publicaciones/${encodeURIComponent(idPieza)}` : "/compartidos"}>
              <Icono nombre="lista" tam={16} /> {idPieza ? "Ver la pieza" : "Volver a Compartidos conmigo"}
            </Link>
          ) : (
            <Link className="boton primario" to="/publicaciones">
              <Icono nombre="lista" tam={16} /> Ver en Mis publicaciones
            </Link>
          )}
          {resultado.tipo === "borrador" || !ok ? (
            <button type="button" className="boton" onClick={onVolver}>
              <Icono nombre="lapiz" tam={16} /> Seguir editando
            </button>
          ) : (
            <button type="button" className="boton" onClick={onVolver}>
              <Icono nombre="deshacer" tam={16} /> Volver al formulario
            </button>
          )}
          <button type="button" className="boton sutil" onClick={onNueva}>
            <Icono nombre="mas" tam={16} /> Nueva pieza
          </button>
        </div>
      </div>
      {mostrarPrevia && fila.length > 1 && (
        <div className="pub-resultado-previa">
          <h3 className="suave">Las {fila.length} salidas</h3>
          <div className="pub-salidas-fila" data-testid="resultado-salidas">
            {fila.map((x) => (
              <figure key={x.clave} className="pub-salida-previa">
                <figcaption className="chico">
                  <strong>{x.etiqueta}</strong>
                </figcaption>
                <VistaPrevia d={{ ...previa, canal: x.canal, formato: x.formato, imagenSrc: x.imagenSrc, imagenes: null, componiendo: false }} compacta />
              </figure>
            ))}
          </div>
        </div>
      )}
      {mostrarPrevia && fila.length <= 1 && (
        <div className="pub-resultado-previa">
          <h3 className="suave">Así quedaría en {nombre}</h3>
          <VistaPrevia d={{ ...previa, imagenSrc: previa.imagenSrc || imagenFinal, imagenes: previa.imagenes ?? imagenesFinal }} compacta />
        </div>
      )}
    </div>
  );
}
