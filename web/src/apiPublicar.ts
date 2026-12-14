// Cliente de la API para Publicar, Mis publicaciones y Aprobación (api/publicar_rutas.py). La sesión es la cookie de siempre.
import { pedir, pedirCrudo } from "./api";
import type { ConversacionBorrada, MisPublicaciones, OpcionesPublicar, ParaAprobar, PiezaApi, PiezaForm, Publicacion, RespuestaAprobacion, RespuestaBorrador, RespuestaEnvio, SubidaBanco } from "./tiposPublicar";

/** Lo que viaja a la API: el formulario tal cual. El tipo de retorno es el modelo Pieza de la API (generado): un campo nuevo o
 *  renombrado en api/pieza.py hace fallar la compilación acá, no en producción. */
export function cuerpo(p: PiezaForm): PiezaApi {
  return {
    canal: p.canal,
    titulo: p.titulo.trim(),
    texto: p.texto,
    hashtags: p.hashtags.trim() || null, // (2/12, Julián) la API los normaliza (# delante, sin repetidos)
    imagen_url: p.imagen_url || null,
    imagenes: p.imagenes?.length ? p.imagenes : null,
    imagenes_diseno: p.imagenes?.length && p.imagenes_diseno?.length ? p.imagenes_diseno.filter((d) => p.imagenes!.includes(d.url)) : null,
    imagen_busqueda: p.imagen_busqueda.trim() || null,
    fecha: p.fecha,
    hora: p.fecha ? p.hora || "09:00" : null,
    texto_imagen: p.texto_imagen.trim() || null,
    subtitulo: p.subtitulo.trim() || null,
    tamano: p.tamano,
    firma: p.firma,
    formato: p.formato,
    tipografia: p.tipografia,
    peso: p.peso,
    color: p.color,
    posicion: p.posicion,
    alineacion: p.alineacion,
    logo: p.logo,
    posicion_logo: p.posicion_logo,
    usar_compuesta: p.usar_compuesta,
    encuadre: p.encuadre, // (15/12, Beto) encuadre, acercamiento y velo automático
    acercamiento: p.acercamiento,
    velo_auto: p.velo_auto,
    video_url: p.video_url,
    video_formato: p.video_formato,
    vfmt: p.vfmt,
    borrador_id: p.borrador_id,
    plantilla_id: p.plantilla_id, // (14/12) la plantilla de campaña: la API vuelve a aplicar sus valores fijos
    alt: p.alt.trim() || null, // (15/12, Beto) texto alternativo (vacío = la API lo propone desde la frase y la firma)
    salidas: p.salidas.length ? p.salidas : null, // (15/12, Beto) las otras salidas de la misma pieza
  };
}

export const apiPublicar = {
  opciones: () => pedir<OpcionesPublicar>("/publicar/opciones"),

  /** Sube una imagen al banco de WordPress (multipart). ok=false con aviso si WordPress está en simulado/apagado. */
  async subirAlBanco(archivo: File, titulo: string): Promise<SubidaBanco> {
    const fd = new FormData();
    fd.append("archivo", archivo, archivo.name);
    fd.append("titulo", titulo);
    const r = await pedirCrudo("/banco/subir", { method: "POST", body: fd });
    return (await r.json()) as SubidaBanco;
  },

  /** La foto con la frase encima: devuelve una URL de objeto (blob) para el <img>. Quien la recibe la revoca cuando ya no la usa. */
  async componer(datos: Record<string, unknown>, signal?: AbortSignal): Promise<string> {
    return (await apiPublicar.componerConAviso(datos, signal)).url;
  },
  /** (15/12, Beto) Lo mismo, más el aviso del velo automático que la API manda en la cabecera X-Aviso («esta foto es clara, le puse
   *  más velo»), ya decodificado; null si no hay nada que decir. Con `escala: 2` en los datos, la pieza viene a 2160 px. */
  async componerConAviso(datos: Record<string, unknown>, signal?: AbortSignal): Promise<{ url: string; aviso: string | null }> {
    const r = await pedirCrudo("/publicar/componer", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos), signal });
    const crudo = r.headers.get("X-Aviso");
    let aviso: string | null = null;
    if (crudo) {
      try {
        aviso = decodeURIComponent(crudo);
      } catch {
        aviso = crudo;
      }
    }
    return { url: URL.createObjectURL(await r.blob()), aviso };
  },

  /** `version`: la que la pantalla cargó (5/11); si otra persona guardó después, la API contesta 409 y no pisa. Sin versión, guarda igual. */
  borrador: (p: PiezaForm, version?: string | null) => pedir<RespuestaBorrador>("/publicar/borrador", { method: "POST", body: JSON.stringify({ ...cuerpo(p), version: version ?? null }) }),
  aAprobar: (p: PiezaForm) => pedir<RespuestaAprobacion>("/publicar/a-aprobar", { method: "POST", body: JSON.stringify(cuerpo(p)) }),
  enviar: (p: PiezaForm, modo: "real" | "simulado") => pedir<RespuestaEnvio>("/publicar/enviar", { method: "POST", body: JSON.stringify({ ...cuerpo(p), modo }) }),

  mias: () => pedir<MisPublicaciones>("/publicaciones"),
  delEquipo: () => pedir<MisPublicaciones>("/publicaciones?equipo=1"),
  compartir: (id: string, compartido: boolean) => pedir<{ ok: boolean; compartido: boolean }>(`/publicaciones/${encodeURIComponent(id)}/compartir`, { method: "POST", body: JSON.stringify({ compartido }) }),
  una: (id: string) => pedir<Publicacion>(`/publicaciones/${encodeURIComponent(id)}`),
  eliminar: (id: string) => pedir<{ ok: boolean }>(`/publicaciones/${encodeURIComponent(id)}`, { method: "DELETE" }),
  // (2/12, Julián) «Retirar» desde Mis publicaciones: una pieza a aprobar o aprobada en cola pasa a cancelada (vuelve la pieza decorada)
  retirar: (id: string) => pedir<Publicacion>(`/publicaciones/${encodeURIComponent(id)}/retirar`, { method: "POST" }),

  paraAprobar: () => pedir<ParaAprobar>("/aprobacion/para-aprobar"),
  aprobar: (id: string, fecha: string, hora: string) => pedir<{ ok: boolean; estado: string; mensaje: string }>(`/aprobacion/${id}/aprobar`, { method: "POST", body: JSON.stringify({ fecha, hora }) }),
  rechazar: (id: string, nota: string) => pedir<{ ok: boolean; estado: string; mensaje: string }>(`/aprobacion/${id}/rechazar`, { method: "POST", body: JSON.stringify({ nota }) }),
  // (15/12, Beto) una pieza mandada a varias salidas: se aprueban o rechazan todas de una vez
  aprobarGrupo: (grupo: string, fecha: string, hora: string) => pedir<{ ok: boolean; estado: string; n: number; mensaje: string }>(`/aprobacion/grupo/${encodeURIComponent(grupo)}/aprobar`, { method: "POST", body: JSON.stringify({ fecha, hora }) }),
  rechazarGrupo: (grupo: string, nota: string) => pedir<{ ok: boolean; estado: string; n: number; mensaje: string }>(`/aprobacion/grupo/${encodeURIComponent(grupo)}/rechazar`, { method: "POST", body: JSON.stringify({ nota }) }),
  cola: () => pedir<Publicacion[]>("/aprobacion/cola"),
  cancelar: (id: string) => pedir<{ ok: boolean }>(`/aprobacion/${id}/cancelar`, { method: "POST" }),
  registro: () => pedir<Publicacion[]>("/aprobacion/registro"),
  papelera: () => pedir<{ conversaciones: ConversacionBorrada[]; dias: number }>("/aprobacion/papelera"),
  restaurar: (id: string) => pedir<{ ok: boolean }>(`/aprobacion/papelera/${id}/restaurar`, { method: "POST" }),
};
