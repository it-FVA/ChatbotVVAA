// Textos y helpers de la pantalla de Diseñar: el texto plano para redes (vista previa) y el armado del formulario desde una pieza guardada.
// (3/11) Las listas de canales, los nombres y el aviso de qué va a pasar al enviar ya NO viven acá: vienen de la API (registro canales.py):
// GET /yo → `canales`, GET /publicar/opciones → `canales[clave]` con `aviso_sin_fecha` / `aviso_con_fecha`.
import type { CanalInfo } from "../tipos";
import { claveSalida, SALIDAS_FOTO, type CanalOpcion, type OpcionesPublicar, type PiezaForm, type PiezaGuardada, type SalidaForm } from "../tiposPublicar";
import type { Pieza } from "../tiposChat";
import type { Plantilla } from "../tiposPlantillas";

/** El nombre visible de un canal según el registro de la API (o la clave, si no está). */
export function nombreCanal(canales: CanalInfo[] | undefined | null, clave: string | null | undefined): string {
  return canales?.find((c) => c.clave === clave)?.texto || clave || "";
}

/** Aviso: qué va a pasar al enviar, armado por la API para el modo que ve esta persona; acá solo se pone la fecha. */
export function aviso(info: CanalOpcion, fechaIso: string | null): string {
  const cuando = fechaIso ? fechaIso.slice(0, 16).replace("T", " ") : "";
  return (fechaIso ? info.aviso_con_fecha : info.aviso_sin_fecha).replace("{cuando}", cuando);
}

/** Texto plano: para redes, saca markdown y links (la API lo vuelve a aplicar al enviar: api/chat_rutas._texto_plano, misma regla).
 *  (2/12, Julián) Un título markdown exige un espacio después de los #: «#Gratitud» al inicio de un renglón es un hashtag y queda;
 *  las itálicas con _ no tocan un hashtag con guion bajo («#frase_del_dia»). */
export function textoPlano(t: string): string {
  return (t || "")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, "$1")
    .replace(/https?:\/\/\S+/g, "")
    .replace(/^\s{0,3}#{1,6}\s+/gm, "")
    .replace(/^\s*>\s?/gm, "")
    .replace(/\*\*(.+?)\*\*/g, "$1")
    .replace(/(^|[^\w#])[_*](.+?)[_*](?!\w)/g, "$1$2")
    .replace(/^\s*[-*]\s+/gm, "• ")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

/** (2/12, Julián) Los hashtags como los guarda la API: cada palabra con # delante, separadas por un espacio, sin repetidas ni vacías. */
export function hashtagsNormales(hashtags: string | null | undefined): string[] {
  const vistos = new Set<string>();
  const salida: string[] = [];
  for (const palabra of (hashtags || "").split(/[\s,]+/)) {
    const p = palabra.replace(/^#+/, "");
    if (!p || vistos.has(p.toLowerCase())) continue;
    vistos.add(p.toLowerCase());
    salida.push("#" + p);
  }
  return salida;
}

/** (2/12, Julián) El caption como sale en Instagram y Facebook: el texto y los hashtags al final, en un párrafo aparte (= api/pieza.con_hashtags).
 *  Si el texto ya termina con esos mismos hashtags (una fila guardada ya unida) no se repiten. En los demás canales, solo el texto. */
export function conHashtags(texto: string, hashtags: string | null | undefined, canal: string): string {
  const t = (texto || "").trimEnd();
  const tags = hashtagsNormales(hashtags);
  if (!tags.length || (canal !== "instagram" && canal !== "facebook")) return t;
  const ultimas = t ? t.split(/\s+/).slice(-tags.length) : [];
  if (ultimas.length === tags.length && ultimas.every((p) => p.startsWith("#")) && hashtagsNormales(ultimas.join(" ")).join(" ").toLowerCase() === tags.join(" ").toLowerCase()) return t;
  return t ? t + "\n\n" + tags.join(" ") : tags.join(" ");
}

/** (15/12, Beto) El texto alternativo propuesto, sin IA (= publicar.alt_de de la API): «Frase de {autor}: “{frase}” sobre {foto}», con lo
 *  que haya. La firma puede venir con la raya («— Br. David»). Sin frase: «Foto: {foto}» si el banco describe la foto, o ''. */
export function altPropuesto(textoImagen: string | null | undefined, firma: string | null | undefined, foto?: string | null): string {
  const texto = (textoImagen || "").split(/\s+/).filter(Boolean).join(" ");
  const autor = (firma || "").split(/\s+/).filter(Boolean).join(" ").replace(/^[—–\-\s]+/, "").trim();
  const f = (foto || "").split(/\s+/).filter(Boolean).join(" ");
  if (!texto) return f ? `Foto: ${f}`.slice(0, 1000) : "";
  let base = autor ? `Frase de ${autor}: “${texto}”` : `Frase: “${texto}”`;
  if (f) base += ` sobre ${f}`;
  return base.slice(0, 1000);
}

/** (15/12) Las salidas extra tal como viajan: sin repetidas, sin la principal (el canal y formato de la pieza) y solo salidas de foto conocidas. */
export function salidasLimpias(lista: SalidaForm[] | null | undefined, principal: { canal: string; formato: string | null }): SalidaForm[] {
  const vistas = new Set([claveSalida(principal)]);
  const salida: SalidaForm[] = [];
  for (const s of lista || []) {
    const k = claveSalida(s);
    if (vistas.has(k) || !SALIDAS_FOTO.some((x) => x.clave === k)) continue;
    vistas.add(k);
    salida.push({ canal: s.canal, formato: s.formato ?? null, encuadre: s.encuadre ?? null, acercamiento: s.acercamiento ?? null });
  }
  return salida;
}

export function formularioVacio(op?: OpcionesPublicar | null): PiezaForm {
  return {
    canal: "",
    titulo: "",
    texto: "",
    hashtags: "",
    imagen_url: null,
    imagenes: null,
    imagenes_diseno: null,
    imagen_busqueda: "",
    fecha: null,
    hora: "09:00",
    texto_imagen: "",
    subtitulo: "",
    firma: op?.firma_defecto ?? "— Br. David",
    formato: "cuadrado",
    tipografia: op?.tipografia_defecto ?? "Raleway (Fundación)",
    peso: "normal",
    tamano: op?.tamano_defecto ?? "automático",
    color: op?.color_defecto ?? "blanco",
    posicion: "centro",
    alineacion: "centro",
    logo: "Sin logo",
    posicion_logo: "abajo derecha",
    usar_compuesta: true,
    encuadre: op?.encuadre_defecto ?? "centro",
    acercamiento: 1,
    velo_auto: true,
    video_url: null,
    video_formato: null,
    vfmt: "reel",
    borrador_id: null,
    plantilla_id: null,
    alt: "",
    salidas: [],
  };
}

/** La clave si es un canal de Diseñar (los que manda la API en opciones), si no ''. */
function canalValido(c: string | null | undefined, op: OpcionesPublicar | null): string {
  return c && op?.canales[c] ? c : "";
}

/** De una pieza guardada (GET /publicaciones/{id} → `pieza`, los campos del modelo Pieza de la API) al formulario. */
export function desdeGuardada(g: PiezaGuardada, op: OpcionesPublicar | null): PiezaForm {
  const base = formularioVacio(op);
  const canal = canalValido(g.canal, op);
  return {
    ...base,
    canal,
    titulo: g.titulo || "",
    texto: g.texto || "",
    hashtags: g.hashtags || "",
    imagen_url: g.imagen_url || null,
    imagenes: g.imagenes?.length ? g.imagenes : null,
    imagenes_diseno: g.imagenes?.length && g.imagenes_diseno?.length ? g.imagenes_diseno.map((d) => ({ url: d.url ?? "", texto: d.texto ?? null, compuesta: d.compuesta ?? true, firma: d.firma ?? null, logo: d.logo ?? null, subtitulo: d.subtitulo ?? null })) : null,
    imagen_busqueda: g.imagen_busqueda || "",
    fecha: g.fecha || null,
    hora: g.hora || base.hora,
    texto_imagen: g.texto_imagen || "",
    subtitulo: g.subtitulo || "",
    firma: g.firma ?? base.firma,
    formato: g.formato || op?.formato_por_canal[canal] || base.formato,
    tipografia: g.tipografia || base.tipografia,
    peso: g.peso || base.peso,
    tamano: g.tamano || base.tamano,
    color: g.color || base.color,
    posicion: g.posicion || base.posicion,
    alineacion: g.alineacion || base.alineacion,
    logo: g.logo || base.logo,
    posicion_logo: g.posicion_logo || base.posicion_logo,
    usar_compuesta: g.usar_compuesta ?? true,
    encuadre: g.encuadre || base.encuadre,
    acercamiento: Number(g.acercamiento) >= 1 ? Number(g.acercamiento) : 1,
    velo_auto: g.velo_auto !== false,
    video_url: g.video_url || null,
    video_formato: g.video_formato || null,
    vfmt: g.vfmt || base.vfmt,
    borrador_id: g.borrador_id || null,
    plantilla_id: g.plantilla_id || null,
    alt: g.alt || "",
    salidas: salidasLimpias(g.salidas?.map((s) => ({ canal: s.canal, formato: s.formato ?? null, encuadre: s.encuadre ?? null, acercamiento: s.acercamiento == null ? null : Number(s.acercamiento) })), { canal, formato: g.formato || null }),
  };
}

/** De la pieza que propone el bot en el chat (proponer_publicacion) al formulario. */
export function desdePropuesta(p: Pieza, op: OpcionesPublicar | null): PiezaForm {
  const base = formularioVacio(op);
  const canal = canalValido(p.canal, op);
  return {
    ...base,
    canal,
    titulo: p.titulo || "",
    texto: p.texto || "",
    hashtags: p.hashtags || "",
    imagen_busqueda: p.imagen_busqueda || "",
    texto_imagen: p.texto_imagen || "",
    firma: p.firma || base.firma,
    formato: op?.formato_por_canal[canal] || base.formato,
    fecha: p.fecha || null,
    hora: p.hora || base.hora,
  };
}

/** Desde la tarjeta de un recorte listo («Publicar»): pieza de video. */
export function desdeRecorte(r: { url: string | null; formato: string; titulo: string | null }, op: OpcionesPublicar | null): PiezaForm {
  const base = formularioVacio(op);
  return { ...base, canal: r.formato === "vertical" ? "instagram" : "", titulo: (r.titulo || "").slice(0, 100), video_url: r.url, video_formato: r.formato, vfmt: "reel" };
}

/** (14/12) Aplica una plantilla de campaña al formulario (= api/plantillas.aplicar, que la API repite al guardar): pone los valores
 *  fijos y respeta las variables (la firma queda si es variable, la bajada se vacía si no lo es, el formato va por canal salvo en una
 *  historia o un video). Deja plantilla_id. */
export function conPlantilla(x: PiezaForm, pl: Plantilla, canal: string): PiezaForm {
  const par = pl.parametros || {};
  const vars = new Set<string>(pl.variables || []);
  const y: PiezaForm = { ...x, plantilla_id: pl.id };
  for (const k of ["tipografia", "peso", "tamano", "color", "posicion", "alineacion", "logo", "posicion_logo", "encuadre"] as const) {
    const v = par[k];
    if (typeof v === "string" && v) y[k] = v;
  }
  if (typeof par.usar_compuesta === "boolean") y.usar_compuesta = par.usar_compuesta;
  if (typeof par.velo_auto === "boolean") y.velo_auto = par.velo_auto; // (15/12, Beto)
  if (typeof par.acercamiento === "number" && par.acercamiento >= 1) y.acercamiento = par.acercamiento;
  if (!vars.has("firma") && typeof par.firma === "string") y.firma = par.firma;
  if (!vars.has("bajada")) y.subtitulo = (par.subtitulo || "").trim();
  if (!vars.has("frase")) y.texto_imagen = "";
  const esHistoria = x.formato === "historia" || (!!x.video_url && x.vfmt === "historia");
  const fmt = par.formato?.[canal];
  if (fmt && fmt !== "historia" && !esHistoria && !x.video_url) y.formato = fmt;
  return y;
}
