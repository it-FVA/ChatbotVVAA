// (16/12, Franco) Lo compartido entre las partes de Métricas: etiquetas, cómo se leen los números de un canal y de una pieza, el período.
// Antes vivía todo en Metricas.tsx (1.236 líneas); se partió en metricas/ para que cada bloque de la pantalla sea un archivo.
import { ErrorApi } from "../../../api";
import type { NombreIcono } from "../../../componentes/Iconos";
import { hace } from "../../../util/fechas";
import type { CanalMetricas, DatosMetricas, GrupoEstado, MensajeAsesor, PiezaCampana } from "../adminApi";
import { diaCorto, miles } from "../comun";

export type Periodo = { dias?: number; mes?: string };

/** Un mensaje de la conversación con el asesor (vive en el estado de la pantalla). */
export interface Turno extends MensajeAsesor {
  fuentes?: string[];
  falto?: string[];
  capturado?: string | null;
}

// (16/12, Franco) google_ads: la cuenta de Ad Grants, leída por la Google Ads API; no publica piezas
export const ICONO_CANAL: Record<string, NombreIcono> = { instagram: "imagen", facebook: "usuarios", youtube: "pelicula", mail: "sobre", sitio: "casa", google_ads: "megafono", whatsapp: "celular" };

export const ETIQUETA: Record<string, string> = {
  alcance: "alcance",
  vistas: "vistas",
  interacciones: "interacciones",
  me_gusta: "me gusta",
  comentarios: "comentarios",
  guardados: "guardados",
  compartidos: "compartidos",
  clics: "clics",
  seguidores: "seguidores",
  seguidores_nuevos: "seguidores nuevos",
  visitas: "visitas",
  visitantes: "visitantes",
  enviados: "enviados",
  aperturas: "aperturas",
  respuestas: "respuestas",
  // (12/11, Franco) claves nuevas
  enviados_frase: "mails de la Frase del día",
  envios_frase: "envíos de la Frase del día",
  lista_contactos: "contactos en la lista",
  minutos_vistos: "minutos vistos",
  // (16/12, Franco) Google Ads
  impresiones: "impresiones",
  conversiones: "conversiones",
};
// (12/11, Franco) cómo se lee cada número en la línea «vs. período anterior» y en las tarjetas (ETIQUETA va en minúscula; esto es lo que se ve grande)
export const ETIQUETA_GRANDE: Record<string, string> = {
  enviados_frase: "Frase del día: correos en total",
  envios_frase: "Frase del día: envíos (días)",
  lista_contactos: "Lista: contactos",
  minutos_vistos: "Minutos vistos",
  seguidores_nuevos: "Suscriptores nuevos",
};

/** Las claves que se pueden anotar según el canal. */
export function clavesDe(canal: string): string[] {
  if (canal === "mail") return ["enviados", "aperturas", "clics"];
  if (canal === "sitio") return ["visitas", "visitantes"];
  if (canal === "whatsapp") return ["alcance", "clics", "respuestas"];
  if (canal === "google_ads") return ["impresiones", "clics", "conversiones"];
  return ["alcance", "vistas", "me_gusta", "comentarios", "compartidos", "seguidores"];
}

export const API_CHIP: Record<CanalMetricas["api"], { estado: string; texto: string }> = {
  disponible: { estado: "ok", texto: "conectado" },
  sin_permiso: { estado: "aviso", texto: "falta un permiso" },
  pendiente: { estado: "sin_dato", texto: "sin datos todavía" },
  no_hay: { estado: "sin_dato", texto: "se mira en la plataforma" },
  error: { estado: "error", texto: "no pude leer" },
};

/** Hasta 3 números grandes según el canal; los que falten no se inventan.
 *  (12/11, Franco) Mail: sin campañas de Perfit (enviados 0) se muestran los mails de la Frase del día y los contactos de la lista, sin los ceros de las campañas.
 *  YouTube: minutos vistos y suscriptores nuevos entran entre los grandes. */
export function grandes(d: DatosMetricas, canal = ""): [string, number][] {
  const out: [string, number][] = [];
  const v = (k: string) => (typeof d[k] === "number" ? (d[k] as number) : null);
  let claves = ["alcance", "vistas", "seguidores", "interacciones", "me_gusta", "visitas", "visitantes", "enviados", "aperturas", "clics"];
  if (canal === "youtube") claves = ["vistas", "minutos_vistos", "seguidores_nuevos", "seguidores", "me_gusta", "comentarios"];
  if (canal === "mail") {
    const hayCampanas = (v("enviados") ?? 0) > 0;
    const hayFrase = v("enviados_frase") !== null || v("lista_contactos") !== null;
    claves = hayCampanas ? ["enviados", "aperturas", "clics", "envios_frase", "lista_contactos"] : hayFrase ? ["envios_frase", "lista_contactos", "enviados_frase"] : ["enviados", "aperturas", "clics"];   // (12/11, Franco) primero los envíos (días) y la lista; el total de correos hacía ruido
  }
  if (canal === "sitio") claves = ["visitas", "visitantes", "comentarios", "me_gusta"];
  if (canal === "google_ads") claves = ["impresiones", "clics", "conversiones"]; // (16/12) el CTR va como cabecera, no acá
  // (12/11, Franco) un cero grande no dice nada («0 me gusta» en el sitio): va primero lo que tiene valor; los ceros solo si no hay otra cosa
  const ceros: [string, number][] = [];
  for (const k of claves) {
    const n = v(k);
    if (n === null) continue;
    (n === 0 ? ceros : out).push([k, n]);
    if (out.length === 3) break;
  }
  return out.length ? out : ceros.slice(0, 3);
}

/** (12/11, Franco) El número principal de cada canal, el que se dibuja en la tendencia: alcance en Instagram y Facebook, vistas en YouTube,
 *  visitas en el sitio, mails de la Frase del día (o enviados) en el mail. */
export function clavePrincipal(canal: string, d?: DatosMetricas | null): string | null {
  if (canal === "instagram" || canal === "facebook") return "alcance";
  if (canal === "youtube") return "vistas";
  if (canal === "sitio") return "visitas";
  if (canal === "google_ads") return "clics"; // (16/12) los clics son lo que Ad Grants mira (CTR = clics / impresiones)
  if (canal === "mail") return d && typeof d.enviados_frase === "number" ? "enviados_frase" : d && typeof d.enviados === "number" && d.enviados > 0 ? "enviados" : "enviados_frase";
  return null;
}

export type Variacion = { tipo: "sube" | "baja" | "igual" | "sin"; texto: string; detalle: string };

/** (12/11, Franco) Cuánto cambió un número contra el período anterior: flecha y texto corto. Los chicos (seguidores, lista) o con anterior en 0 van en cantidad;
 *  el resto, en porcentaje. Sin anterior (o sin esa clave en el anterior): «sin comparación todavía». */
export function variacion(k: string, ahora: number, anterior?: Record<string, number> | null): Variacion {
  const antes = anterior?.[k];
  if (typeof antes !== "number") return { tipo: "sin", texto: "sin comparación todavía", detalle: "Todavía no hay una lectura de hace unos 28 días para comparar" };
  const dif = ahora - antes;
  const cantidad = k.startsWith("seguidores") || k === "lista_contactos" || antes === 0;
  const pct = cantidad ? 0 : Math.round((Math.abs(dif) / antes) * 100);
  if (dif === 0 || (!cantidad && pct === 0)) return { tipo: "igual", texto: "= igual que antes", detalle: "Casi igual que en los 28 días anteriores" };
  const sube = dif > 0;
  const cuanto = cantidad ? miles(Math.abs(dif)) : `${pct} %`;
  return { tipo: sube ? "sube" : "baja", texto: `${sube ? "↑ +" : "↓ -"}${cuanto}`, detalle: `${sube ? "Subió" : "Bajó"} ${cuanto} respecto de los 28 días anteriores (antes: ${miles(antes)})` };
}

/** (12/11, Franco) Cuántos días cubren los números del canal (por defecto 28). */
export function diasDelPeriodo(desde?: string | null, hasta?: string | null): number {
  if (desde && hasta) {
    const n = Math.round((Date.parse(hasta.slice(0, 10)) - Date.parse(desde.slice(0, 10))) / 86400000);
    if (Number.isFinite(n) && n > 0) return n;
  }
  return 28;
}

export function rango(desde?: string | null, hasta?: string | null) {
  if (desde && hasta) return `${diaCorto(desde)} al ${diaCorto(hasta)}`;
  return desde ? `desde el ${diaCorto(desde)}` : hasta ? `hasta el ${diaCorto(hasta)}` : "";
}

/** (12/11, Franco) «Últimos 28 días (15/10 al 12/11) · vs. los 28 anteriores» */
export function subtituloPeriodo(canal: CanalMetricas): string | null {
  const u = canal.ultima;
  if (!u) return null;
  const dias = diasDelPeriodo(u.periodo_desde, u.periodo_hasta);
  const r = rango(u.periodo_desde, u.periodo_hasta);
  return `Últimos ${dias} días${u.periodo_desde && u.periodo_hasta && r ? ` (${r})` : ""}${canal.anterior ? ` · vs. los ${dias} anteriores` : ""}`;
}

/** (15/12, Beto) La tasa de cabecera con un decimal y coma: 2 → «2,0». */
export const tasaTexto = (t: number) => t.toFixed(1).replace(".", ",");

/** (12/11, Franco) Los números de una pieza en una línea: «alcance 955 · vistas 1.173», o null si no tiene ninguno de esos.
 *  (15/12, Beto) La tasa de cabecera (guardados + compartidos por cada 100 de alcance) va primero, antes que el alcance: «2,0 por 100 · alcance 955». */
export function numerosPieza(m: Record<string, unknown> | null | undefined, claves = ["tasa_cabecera", "alcance", "vistas", "enviados", "aperturas", "me_gusta", "comentarios", "compartidos", "clics"], tope = 3): string | null {
  if (!m) return null;
  const partes = claves.filter((k) => typeof m[k] === "number").slice(0, tope).map((k) => (k === "tasa_cabecera" ? `${tasaTexto(m[k] as number)} por 100` : `${ETIQUETA[k]} ${miles(m[k] as number)}`));
  return partes.length ? partes.join(" · ") : null;
}

/** (12/11, Franco) La tasa principal del canal, en una frase corta; null si no se pudo calcular. */
export function tasaPrincipal(canal: CanalMetricas): string | null {
  const t = (canal.tasas ?? {}) as Record<string, number | null>;
  const pct = (x: number) => `${Math.round(x * 1000) / 10} %`.replace(".", ",");
  if (t.alcance_sobre_seguidores != null) return `alcance = ${pct(t.alcance_sobre_seguidores)} de los seguidores`;
  if (t.aperturas_sobre_enviados != null) return `aperturas = ${pct(t.aperturas_sobre_enviados)} de los enviados`;
  if (t.visitas_por_dia != null) return `${miles(Math.round(t.visitas_por_dia))} visitas por día`;
  if (t.conversiones_sobre_clics != null) return `conversiones = ${pct(t.conversiones_sobre_clics)} de los clics`; // (16/12) Google Ads; el CTR ya va como cabecera
  return null;
}

/** (16/12, Franco) Lo que Google Ad Grants mira de la cuenta: el CTR de 28 días (fracción, de `tasas.ctr`) y si cumple el 5 % que exige
 *  (`ultima.datos.ad_grants.cumple_5`; null si no hubo CTR). Solo para el canal google_ads; en los demás, null. */
export function adGrants(canal: CanalMetricas): { ctr: number; ctr7d: number | null; cumple5: boolean | null } | null {
  if (canal.clave !== "google_ads") return null;
  const tasas = canal.tasas as Record<string, number | null> | undefined;
  const ctr = tasas?.ctr;
  if (typeof ctr !== "number") return null;
  const ag = (canal.ultima?.datos as Record<string, unknown> | undefined)?.ad_grants as { cumple_5?: boolean | null } | undefined;
  return { ctr, ctr7d: typeof tasas?.ctr_7d === "number" ? tasas.ctr_7d : null, cumple5: typeof ag?.cumple_5 === "boolean" ? ag.cumple_5 : null };
}

/** (16/12, Franco) El crédito mensual de Google Ad Grants (10.000 USD por mes calendario, no se acumula): lo usado este mes, el tope, el día del mes,
 *  la proyección a fin de mes y los meses anteriores (`ultima.datos.credito_mes` y `ultima.datos.meses`). null si la lectura no lo trajo o no es google_ads. */
export type MesCredito = { mes: string; costo: number };
export function creditoAdGrants(canal: CanalMetricas): { usado: number; tope: number; dia: number; diasMes: number; proyeccion: number; meses: MesCredito[] } | null {
  if (canal.clave !== "google_ads") return null;
  const datos = canal.ultima?.datos as Record<string, unknown> | undefined;
  const c = datos?.credito_mes as Record<string, unknown> | undefined;
  const num = (v: unknown): v is number => typeof v === "number" && Number.isFinite(v);
  if (!c || !num(c.usado_usd) || !num(c.tope_usd) || c.tope_usd <= 0 || !num(c.dia) || !num(c.dias_mes)) return null;
  const meses = (Array.isArray(datos?.meses) ? (datos?.meses as Record<string, unknown>[]) : [])
    .filter((m) => typeof m?.mes === "string" && num(m?.costo_usd))
    .map((m) => ({ mes: m.mes as string, costo: m.costo_usd as number }));
  const proyeccion = num(c.proyeccion_usd) ? c.proyeccion_usd : c.dia > 0 ? Math.round((c.usado_usd / c.dia) * c.dias_mes) : 0;
  return { usado: c.usado_usd, tope: c.tope_usd, dia: c.dia, diasMes: c.dias_mes, proyeccion, meses };
}

export const GRUPOS: { clave: GrupoEstado; estado: string; texto: string; columna: string }[] = [
  { clave: "publicada", estado: "publicada", texto: "publicadas", columna: "Publicadas" },
  { clave: "saliendo", estado: "enviando", texto: "saliendo", columna: "Saliendo" },
  { clave: "programada", estado: "programada", texto: "programadas", columna: "Programadas" },
  { clave: "en_aprobacion", estado: "a_aprobar", texto: "en aprobación", columna: "En aprobación" },
  { clave: "borrador", estado: "borrador", texto: "borradores", columna: "Borradores" },
  { clave: "prueba", estado: "prueba", texto: "de prueba", columna: "De prueba" },
  { clave: "cancelada", estado: "cancelada", texto: "canceladas", columna: "Canceladas" },
  { clave: "no_salio", estado: "error", texto: "no salieron", columna: "No salieron" },
];

export function textoActualizar(nombre: string, r: { ok: boolean; piezas: number; error?: string | null }) {
  if (r.ok) return `${nombre}: ${r.piezas} ${r.piezas === 1 ? "pieza leída" : "piezas leídas"}`;
  const motivo = /conectar/i.test(r.error ?? "") ? "falta conectar con WordPress.com" : /permiso|autorizar/i.test(r.error ?? "") ? "falta un permiso en la conexión" : "no pude leer los números";
  return `${nombre}: ${motivo}`;
}

export const mensaje = (e: unknown, defecto: string) => (e instanceof ErrorApi || e instanceof Error ? e.message : defecto);

export function lineaMetricas(p: PiezaCampana): string | null {
  const m = p.metricas;
  if (!m) return null;
  const partes = ["alcance", "vistas", "me_gusta", "comentarios", "guardados", "compartidos", "clics", "interacciones"].filter((k) => typeof m[k] === "number").map((k) => `${ETIQUETA[k]} ${miles(m[k] as number)}`);
  if (typeof m.tasa_cabecera === "number") partes.unshift(`${tasaTexto(m.tasa_cabecera)} por 100 guardan o comparten`); // (15/12) la cabecera, antes que el alcance
  if (partes.length === 0) return null;
  const fuente = m.fuente === "manual" ? "anotado a mano" : `desde ${p.canal_texto}${m.capturado ? ", " + hace(m.capturado) : ""}`;
  return `${partes.join(" · ")} · ${fuente}`;
}
