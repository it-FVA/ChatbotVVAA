// Lo que devuelve la API para Publicar, Mis publicaciones y Aprobación (api/publicar_rutas.py y GET /publicaciones de api/main.py).
import type { components } from "./tiposApi";

/** (3/11) Un canal de Diseñar tal como lo arma la API (chat_rutas.info_canales, del registro canales.py). */
export interface CanalOpcion {
  nombre: string; // WordPress, Instagram…
  texto_canal: string; // Blogpost, Instagram… (nombre visible)
  detalle: string; // la línea de la tarjeta
  modo_real: string; // apagado | simulado | borrador | privado | real
  modo: string; // el que ve esta persona (desde el 5/11 todos ven simulado: nadie publica directo)
  texto: string;
  a_aprobar: boolean; // hoy se puede mandar a aprobación (el canal lo admite y está en real/borrador)
  acepta_aprobacion: boolean; // el canal pasa por aprobación (YouTube no)
  requiere_titulo: boolean;
  formato: string | null; // formato de foto sugerido
  va_a_la_cola: boolean; // con fecha, la pieza va a la cola (con el modo que ve esta persona)
  configurado: boolean;
  aviso_sin_fecha: string; // qué pasa al enviar (la API lo arma; «{cuando}» = la fecha legible)
  aviso_con_fecha: string;
}

export interface OpcionesPublicar {
  canales: Record<string, CanalOpcion>;
  publica: boolean;
  aprueba: boolean;
  rol: string;
  aprobadores: string[];
  usuario: string;
  logos: string[];
  logos_url: Record<string, string>;
  posiciones_logo: string[];
  tipografias: string[];
  tipografia_defecto: string;
  pesos: string[];
  posiciones: string[];
  alineaciones: string[];
  colores: string[]; // (2/12, Julián) color del texto: blanco | azul Fundación | negro
  color_defecto: string;
  tamanos: string[]; // (2/12, Julián) tamaño del título: automático | chico | mediano | grande
  tamano_defecto: string;
  formatos: Record<string, [number, number]>;
  formato_por_canal: Record<string, string>;
  // (15/12, Beto) encuadre (grilla de nueve), acercamiento máximo, contraste mínimo del velo automático y lo que tapa Instagram en 1080×1920
  encuadres?: string[];
  encuadre_defecto?: string;
  acercamiento_max?: number;
  contraste_minimo?: number;
  zona_segura_historia?: { arriba: number; abajo: number; derecha_reel: number };
  firma_defecto: string;
  zona: string;
}

/** (18/11, Franco) Qué lleva encima una foto del carrusel (= FotoDiseno de la API). `texto`: null = la frase común de la pieza,
 *  "" = esta foto sin frase (solo el logo), otra cosa = una frase propia. `compuesta`: false = la foto sale tal cual. */
export interface FotoDiseno {
  url: string;
  texto: string | null;
  compuesta: boolean;
  firma: string | null; // (26/11, Julián) null = la firma de la pieza, "" = sin firma, otra = la firma propia de esta foto
  logo: string | null; // (2/12, Julián) null = el logo de la pieza, "Sin logo" = esta foto sin logo
  subtitulo: string | null; // (2/12, Julián) texto aparte debajo del título de esta placa; null = sin texto (no hereda el de la pieza)
}

/** (15/12, documento de Beto) Una salida más de la misma pieza (= Salida de la API): canal, formato (null = el del canal; "historia" = la
 *  historia) y, si se quiere, un encuadre y acercamiento propios (null = los de la pieza). */
export interface SalidaForm {
  canal: string;
  formato: string | null;
  encuadre: string | null;
  acercamiento: number | null;
}

/** (15/12) Las salidas de foto que se marcan de a varias en Diseñar (= api/pieza.SALIDAS_FOTO), con su etiqueta. */
export const SALIDAS_FOTO: { clave: string; canal: string; formato: string | null; texto: string }[] = [
  { clave: "instagram:posteo", canal: "instagram", formato: null, texto: "Instagram · Posteo" },
  { clave: "instagram:historia", canal: "instagram", formato: "historia", texto: "Instagram · Historia" },
  { clave: "facebook:posteo", canal: "facebook", formato: null, texto: "Facebook · Posteo" },
  { clave: "facebook:historia", canal: "facebook", formato: "historia", texto: "Facebook · Historia" },
];

/** 'instagram:historia' | 'facebook:posteo': lo que identifica una salida (una por canal y formato). */
export function claveSalida(s: { canal: string; formato?: string | null }): string {
  return `${s.canal}:${s.formato === "historia" ? "historia" : "posteo"}`;
}

/** «Instagram · Historia», «Facebook · Posteo (vertical)» (= Salida.etiqueta de la API). */
export function etiquetaSalida(s: { canal: string; formato?: string | null }): string {
  const base = SALIDAS_FOTO.find((x) => x.clave === claveSalida(s))?.texto || s.canal;
  return base + (s.formato && s.formato !== "historia" && s.formato !== "cuadrado" ? ` (${s.formato})` : "");
}

/** El estado del formulario de Publicar (= los campos de PiezaApi, con strings en vez de null para los controles).
 *  Si la API suma un campo, `cuerpo()` en apiPublicar.ts deja de compilar hasta que se agregue acá. */
export interface PiezaForm {
  canal: string; // clave del canal ('' = sin elegir); los válidos son los de OpcionesPublicar.canales
  titulo: string;
  texto: string;
  hashtags: string; // (2/12, Julián) «#Gratitud #Vivir»: van al final del texto en Instagram y Facebook (la API los une al mandar)
  imagen_url: string | null;
  imagenes: string[] | null; // (5/11, Franco) carrusel: de 2 a 10 URLs https en orden; imagen_url es la primera (portada)
  imagenes_diseno: FotoDiseno[] | null; // (18/11, Franco) por foto del carrusel: frase propia / sin frase / tal cual (emparejado por url)
  imagen_busqueda: string;
  fecha: string | null; // 'YYYY-MM-DD' o null = sin programar
  hora: string | null;
  texto_imagen: string;
  subtitulo: string; // (2/12, Julián) placas tipo carátula: texto aparte debajo del título ('' = sin texto)
  firma: string;
  formato: string; // cuadrado | vertical | historia
  tipografia: string;
  peso: string;
  tamano: string; // (2/12, Julián) tamaño del título: automático | chico | mediano | grande
  color: string; // (2/12) color del texto
  posicion: string;
  alineacion: string;
  logo: string;
  posicion_logo: string;
  usar_compuesta: boolean;
  encuadre: string; // (15/12, Beto) qué parte de la foto queda: grilla de nueve (centro = el recorte de siempre)
  acercamiento: number; // (15/12) 1 = la foto entera, hasta acercamiento_max
  velo_auto: boolean; // (15/12) el velo sube solo si la foto es clara (y la API avisa)
  video_url: string | null;
  video_formato: string | null;
  vfmt: string; // reel | historia
  borrador_id: string | null;
  plantilla_id: string | null; // (14/12) la plantilla de campaña elegida: la API vuelve a aplicar sus valores fijos al guardar
  alt: string; // (15/12, Beto) texto alternativo de la foto ('' = la API propone uno desde la frase y la firma)
  salidas: SalidaForm[]; // (15/12, Beto) las OTRAS salidas de la misma pieza (además del canal y formato de la pieza); vacío = una sola
}

/** (3/11) La pieza tal como la define la API (api/pieza.py → OpenAPI → tiposApi.d.ts, `npm run tipos`). Es lo que se manda a
 *  /publicar/borrador, /a-aprobar y /enviar, y lo que devuelve GET /publicaciones/{id} en `pieza` (con borrador_id = el id de la fila). */
export type PiezaApi = components["schemas"]["Pieza"];
export type PiezaGuardada = Partial<PiezaApi>;

export interface RespuestaBorrador {
  ok: boolean;
  id: string;
  estado: "borrador";
  mensaje: string;
  version?: string | null; // (5/11) la versión recién guardada
}

export interface RespuestaAprobacion {
  ok: boolean;
  id: string;
  estado: "a_aprobar";
  modo: "aprobacion";
  imagen_url: string | null;
  avisos: string[];
  mensaje: string;
  // (15/12, Beto) con varias salidas: una pieza por salida, todas en el mismo grupo
  ids?: string[];
  grupo?: string;
  piezas?: { id: string; canal: string; formato: string | null; etiqueta: string; imagen_url: string | null }[];
}

export interface RespuestaEnvio {
  ok: boolean;
  modo: string;
  aviso?: string;
  estado?: string;
  id?: string | number;
  link?: string | null;
  link_editar?: string | null;
  permalink?: string | null;
  privacidad?: string;
  pieza?: Record<string, unknown>;
  encolada: boolean;
  imagen_url: string | null;
  avisos: string[];
  simulado: boolean;
  texto_final: string;
  formato: string | null;
  video_url: string | null;
  imagenes?: string[] | null; // (5/11) carrusel
  // (15/12, Beto) «Ver cómo quedaría» con varias salidas: una por salida (la principal primero)
  salidas_resultado?: { ok: boolean; modo: string; aviso?: string; canal: string; etiqueta: string; imagen_url: string | null; formato: string | null; texto_final: string; simulado: boolean }[];
}

export interface SubidaBanco {
  ok: boolean;
  url: string | null;
  id: number | null;
  modo: string | null;
  aviso: string | null;
}

/** Una fila de `publicaciones` decorada (api/publicar_rutas.decorar). */
export interface Publicacion {
  version?: string | null; // (5/11) resultado.guardado_en: se manda al guardar para avisar si otra persona guardó antes
  id: string;
  creado: string;
  usuario?: string;
  canal: string;
  modo: string | null;
  titulo: string | null;
  texto: string | null;
  imagen_url: string | null;
  estado: string;
  fecha_programada: string | null;
  procesado_en?: string | null;
  resultado: Record<string, unknown> | null;
  // derivados
  estado_texto: string;
  canal_texto: string;
  video_url: string | null;
  imagenes?: string[] | null; // (5/11, Franco) carrusel: 2 a 10 fotos en orden (imagen_url es la portada); (18/11) ya compuestas si llevaban frase o logo
  texto_imagen: string | null;
  formato: string | null;
  nota: string | null;
  propuesta_por: string | null;
  aprobada_por: string | null;
  aprobada_en: string | null;
  rechazada_por: string | null;
  rechazada_en: string | null;
  corregible?: boolean; // (4/11) rechazada que se puede corregir en el mismo lugar y volver a mandar a aprobación (también newsletter)
  corregida_por?: string | null; // (4/11) quién la corrigió después del rechazo
  cancelada_por: string | null;
  plantilla: string | null;
  ver_url: string | null;
  link_editar: string | null;
  error_texto: string | null;
  eliminable: boolean;
  compartido?: boolean; // (2/11) compartida con el equipo
  propio?: boolean; // false en «Del equipo»
  puede_compartir?: boolean;
  retomable: boolean;
  retirable?: boolean; // (2/12, Julián) espera aprobación o está aprobada en cola y quien mira es la dueña o aprueba: «Retirar» la pasa a cancelada
  // solo en /aprobacion/para-aprobar
  fecha_sugerida?: string;
  hora_sugerida?: string;
  // solo en /publicaciones/{id}
  pieza?: PiezaGuardada;
  propia?: boolean; // (4/11) false si es de otra persona (llegó por un proyecto compartido o por «Del equipo»)
  permiso?: "dueño" | "editar" | "ver"; // (4/11) con «editar» se retoma la misma pieza (edición en colaboración)
  editada_por?: string | null; // (4/11) quién la guardó por última vez, si no fue la dueña
  plantilla_id?: string | null; // (14/12) con qué plantilla de campaña se diseñó (resultado.plantilla_id)
  plantilla_sugerida?: { id: string; nombre: string } | null; // (14/12) la plantilla por defecto de su campaña, si no tiene una puesta
  // (15/12, Beto) una pieza mandada a varias salidas de una vez: el grupo, cuál es esta («Instagram · Historia») y cuántas son
  grupo?: string | null;
  grupo_salida?: string | null;
  grupo_n?: number | null;
  grupo_total?: number | null;
  alt?: string | null; // (15/12) el texto alternativo que viaja a Instagram y Facebook
}

export interface MisPublicaciones {
  piezas: Publicacion[];
  grupos: Record<string, string[]>;
  solapas: Record<string, string[]>;
  eliminables: string[];
}

export interface ParaAprobar {
  piezas: Publicacion[];
  modos: Record<string, string>;
}

export interface ConversacionBorrada {
  id: string;
  usuario: string;
  titulo: string | null;
  actualizado: string | null;
  borrada: string;
}

// (5/11, Franco) Instagram se diseña como tres cosas distintas: Posteo, Reel e Historia. «tipo» NO es un campo de la pieza: se deduce de
// lo que ya existe (el formato y si hay video). Un solo lugar para eso, usado por Diseñar, Mis publicaciones, Aprobación y la pieza.
export type TipoInstagram = "posteo" | "reel" | "historia";
export const TIPOS_INSTAGRAM: TipoInstagram[] = ["posteo", "reel", "historia"];
export const NOMBRE_TIPO_INSTAGRAM: Record<TipoInstagram, string> = { posteo: "Posteo", reel: "Reel", historia: "Historia" };

/** ¿Es un tipo válido (por ejemplo el `?tipo=` de la URL)? */
export function tipoInstagramValido(t: string | null | undefined): TipoInstagram | null {
  return TIPOS_INSTAGRAM.find((x) => x === t) ?? null;
}

/** El tipo de una pieza de Instagram, o null si no es de Instagram. Sirve para el formulario (formato + vfmt + video_url) y para una
 *  fila guardada (formato 'reel' | 'historia' | cuadrado | vertical, y video_url): historia = formato historia (con foto o con video);
 *  si no, con video es reel; si no, posteo. */
export function tipoInstagram(p: { canal?: string | null; formato?: string | null; video_url?: string | null; vfmt?: string | null }): TipoInstagram | null {
  if ((p.canal || "").toLowerCase() !== "instagram") return null;
  if (p.video_url) return (p.vfmt || p.formato) === "historia" ? "historia" : "reel";
  if (p.formato === "historia") return "historia";
  if (p.formato === "reel") return "reel";
  return "posteo";
}

// (14/12) Facebook también tiene historias (la Page Stories API, conector publicar_facebook_historia): dos entradas, Posteo e Historia.
export type TipoFacebook = "posteo" | "historia";
export const TIPOS_FACEBOOK: TipoFacebook[] = ["posteo", "historia"];

/** El tipo de una pieza de Facebook (historia si el formato es historia, con foto o con video; si no, posteo), o null si no es de Facebook. */
export function tipoFacebook(p: { canal?: string | null; formato?: string | null; video_url?: string | null; vfmt?: string | null }): TipoFacebook | null {
  if ((p.canal || "").toLowerCase() !== "facebook") return null;
  return (p.video_url ? p.vfmt || p.formato : p.formato) === "historia" ? "historia" : "posteo";
}

/** (14/12) El tipo de una pieza de red (Instagram: posteo | reel | historia; Facebook: posteo | historia), o null en los demás canales. */
export function tipoRed(p: { canal?: string | null; formato?: string | null; video_url?: string | null; vfmt?: string | null }): TipoInstagram | null {
  return tipoInstagram(p) ?? tipoFacebook(p);
}

/** «Instagram · Reel» para una pieza de Instagram, «Facebook · Historia» para una historia de Facebook; el nombre del canal para las demás. */
export function etiquetaCanal(p: { canal?: string | null; canal_texto?: string | null; formato?: string | null; video_url?: string | null }): string {
  const t = tipoInstagram(p);
  if (t) return `${p.canal_texto || "Instagram"} · ${NOMBRE_TIPO_INSTAGRAM[t]}`;
  if (tipoFacebook(p) === "historia") return `${p.canal_texto || "Facebook"} · Historia`;
  return p.canal_texto || p.canal || "";
}
