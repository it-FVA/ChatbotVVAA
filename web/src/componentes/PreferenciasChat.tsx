// (2/12, Franco) «Cómo responde el asistente»: el modal que abre el engranaje a la izquierda del cuadro de escribir, con las diez
// preferencias del chat (GET/PUT /chat/preferencias). Vale para todos los chats de la persona. En cada opción se ve cuál es el valor
// predeterminado: la fila que se aparta se nota y tiene su propio «volver al predeterminado», además del botón general. Reemplaza al
// interruptor «Solo Br. David» del 26/11.
// (3/12, Franco) Ya no guarda en cada cambio: los controles tocan un borrador local y recién «Guardar» hace UN PUT con las claves que
// difieren de lo guardado, después cierra. «Cancelar», Escape, la X o el clic afuera descartan el borrador sin preguntar.
import { useEffect, useRef, useState, type ReactNode } from "react";
import { ErrorApi } from "../api";
import { apiChat, esDefecto, cuantasDistintas, CLAVES_PREFERENCIAS, PREFERENCIAS_DEFECTO, type OpcionesPreferencias, type Preferencias, type RespuestaPreferencias } from "../apiChat";
import type { CanalInfo } from "../tipos";
import { textos } from "../textos";
import type { Idioma } from "../util/fechas";
import { nombreCanal } from "../util/publicar";
import Modal from "./Modal";
import { useToast } from "./Toasts";

interface Props {
  prefs: Preferencias;
  /** null = no se pudieron leer las opciones de la API: se muestran las listas conocidas. */
  opciones: OpcionesPreferencias | null;
  idioma: Idioma;
  canales?: CanalInfo[] | null;
  onGuardado: (r: RespuestaPreferencias) => void;
  onCerrar: () => void;
}

// Si la API no manda explicación para una clave, se usa esta.
const EXPLICACION: Record<keyof Preferencias, string> = {
  solo_david: "Trae solo palabra de Br. David: libros, artículos y clips suyos. Deja afuera a los popes.",
  autores: "Elegí qué otros autores pueden entrar en las respuestas. Si no marcás ninguno, entran todos.",
  citas: "Textuales es copiar la frase tal como está en la fuente. Adaptadas es que el asistente la acomode al mensaje, sin cambiar el sentido.",
  idioma_citas: "En qué idioma se muestran las citas. Como está en el original respeta el idioma de cada fuente.",
  canal_defecto: "Para qué canal arma las piezas cuando no se lo decís. Si preferís, te pregunta cada vez.",
  largo: "Cuánto se extiende cada respuesta.",
  fuentes: "Si las fuentes de cada respuesta se muestran abiertas o quedan plegadas hasta que las pidas.",
  pregunta_final: "Que cada respuesta termine con una pregunta para seguir la conversación.",
  hashtags: "Si propone hashtags en las piezas para redes.",
  modo_campana: "Piensa cada pedido como parte de una campaña: varias piezas con un hilo en común, no una sola.",
};

const ETIQUETAS: Record<string, Record<string, string>> = {
  citas: { textuales: "Textuales, tal como están", adaptadas: "Adaptadas al mensaje" },
  idioma_citas: { original: "Como está en el original", es: "Español", en: "English", de: "Deutsch" },
  largo: { corto: "Corto", normal: "Normal", largo: "Largo" },
  fuentes: { siempre: "Mostrarlas siempre", a_pedido: "Solo si las pido" },
  hashtags: { proponer: "Proponerlos", nunca: "Nunca" },
};
const VALORES: Record<string, string[]> = {
  citas: ["textuales", "adaptadas"],
  idioma_citas: ["original", "es", "en", "de"],
  largo: ["corto", "normal", "largo"],
  fuentes: ["siempre", "a_pedido"],
  hashtags: ["proponer", "nunca"],
};

function etiqueta(clave: string, valor: string) {
  return ETIQUETAS[clave]?.[valor] ?? valor;
}

/** ¿Las dos preferencias valen lo mismo? (autores se compara como lista, sin importar el orden). */
function iguales<K extends keyof Preferencias>(clave: K, a: Preferencias[K], b: Preferencias[K]): boolean {
  if (clave === "autores") {
    const la = [...(a as string[])].sort();
    const lb = [...(b as string[])].sort();
    return la.length === lb.length && la.every((x, i) => x === lb[i]);
  }
  return a === b;
}

/** Las claves del borrador que difieren de lo guardado: eso es lo único que viaja en el PUT. */
export function diferencias(guardadas: Preferencias, borrador: Preferencias): Partial<Preferencias> {
  const salida: Partial<Preferencias> = {};
  for (const k of CLAVES_PREFERENCIAS) {
    if (!iguales(k, guardadas[k], borrador[k])) (salida as Record<string, unknown>)[k] = borrador[k];
  }
  return salida;
}

export default function PreferenciasChat({ prefs, opciones, idioma, canales, onGuardado, onCerrar }: Props) {
  const t = textos(idioma);
  const { avisar } = useToast();
  const [borrador, setBorrador] = useState<Preferencias>(prefs);
  const [estado, setEstado] = useState<"" | "guardando" | "guardado">("");
  const temporizador = useRef<number | null>(null);
  useEffect(() => () => {
    if (temporizador.current) window.clearTimeout(temporizador.current);
  }, []);

  const cambios = diferencias(prefs, borrador);
  const hayCambios = Object.keys(cambios).length > 0;

  // Si lo guardado cambia desde afuera (otra pestaña, la migración) y acá no se tocó nada, el borrador sigue a lo guardado.
  const prefsAnteriores = useRef(prefs);
  useEffect(() => {
    if (prefsAnteriores.current === prefs) return;
    const sinTocar = Object.keys(diferencias(prefsAnteriores.current, borrador)).length === 0;
    prefsAnteriores.current = prefs;
    if (sinTocar) setBorrador(prefs);
  }, [prefs, borrador]);

  function tocar(parcial: Partial<Preferencias>) {
    setBorrador((b) => ({ ...b, ...parcial }));
  }

  async function guardar() {
    if (!hayCambios || estado === "guardando") return;
    setEstado("guardando");
    try {
      const r = await apiChat.guardarPreferencias(cambios);
      onGuardado(r);
      setEstado("guardado");
      if (temporizador.current) window.clearTimeout(temporizador.current);
      temporizador.current = window.setTimeout(() => setEstado(""), 2500);
      onCerrar();
    } catch (e) {
      setEstado("");
      avisar(e instanceof ErrorApi ? e.message : t("prefsNoGuardo"), "error");
    }
  }

  const explica = (k: keyof Preferencias) => opciones?.explicaciones?.[k] || EXPLICACION[k];
  const valores = (k: "citas" | "idioma_citas" | "largo" | "fuentes" | "hashtags") => {
    const lista = k === "idioma_citas" ? opciones?.idiomas_citas : k === "largo" ? opciones?.largos : opciones?.[k];
    return lista && lista.length ? lista : VALORES[k];
  };
  const distintas = cuantasDistintas(borrador);

  // La fila: nombre, «volver al predeterminado» si se apartó, explicación y el control. Son funciones que devuelven JSX, no componentes:
  // si fueran componentes definidos acá adentro, React los recrearía en cada render y el foco se iría del control que se acaba de tocar.
  function fila(clave: keyof Preferencias, nombre: string, children: ReactNode) {
    const def = esDefecto(clave, borrador[clave]);
    return (
      <section className={"pref" + (def ? "" : " distinta")} aria-labelledby={`pref-${clave}`}>
        <div className="pref-cabecera">
          <h4 id={`pref-${clave}`}>{nombre}</h4>
          {!def && (
            <button type="button" className="pref-volver" onClick={() => tocar({ [clave]: PREFERENCIAS_DEFECTO[clave] })}>
              {t("prefsVolverUna")}
            </button>
          )}
        </div>
        <p className="pref-explica suave chico">{explica(clave)}</p>
        <div className="pref-control">{children}</div>
      </section>
    );
  }

  const siempre = <span className="pref-siempre suave">{t("prefsDeSiempre")}</span>;

  function interruptor(clave: "solo_david" | "pregunta_final" | "modo_campana") {
    const v = borrador[clave];
    const def = PREFERENCIAS_DEFECTO[clave];
    return (
      <div className="pref-interruptor">
        <button type="button" role="switch" aria-checked={v} aria-labelledby={`pref-${clave}`} className={"interruptor" + (v ? " encendido" : "")} onClick={() => tocar({ [clave]: !v })}>
          <span className="interruptor-pista" aria-hidden="true">
            <span className="interruptor-perilla" />
          </span>
          <span className="interruptor-texto">{v ? "Sí" : "No"}</span>
        </button>
        {v === def ? siempre : <span className="pref-siempre suave">(predeterminado: {def ? "sí" : "no"})</span>}
      </div>
    );
  }

  function radios(clave: "citas" | "largo" | "fuentes" | "hashtags") {
    return (
      <div className="pref-radios" role="radiogroup" aria-labelledby={`pref-${clave}`}>
        {valores(clave).map((v) => (
          <label key={v} className="radio pref-radio">
            <input type="radio" name={`pref-${clave}`} value={v} checked={borrador[clave] === v} onChange={() => tocar({ [clave]: v } as Partial<Preferencias>)} />
            <span>
              {etiqueta(clave, v)} {v === PREFERENCIAS_DEFECTO[clave] && siempre}
            </span>
          </label>
        ))}
      </div>
    );
  }

  const autoresTodos = borrador.autores.length === 0;
  function alternarAutor(nombre: string) {
    const lista = borrador.autores.includes(nombre) ? borrador.autores.filter((a) => a !== nombre) : [...borrador.autores, nombre];
    tocar({ autores: lista });
  }
  const canalesLista = opciones?.canales ?? [];

  const textoEstado = hayCambios && estado === "" ? t("prefsSinGuardar") : estado === "guardando" ? t("prefsGuardando") : estado === "guardado" ? t("prefsGuardado") : distintas > 0 ? t("prefsActivas")(distintas) : "";

  return (
    <Modal titulo={t("prefsTitulo")} onCerrar={onCerrar} ancho={560}>
      <div className="prefs">
        <p className="prefs-intro suave">{t("prefsIntro")}</p>
        {!opciones && <div className="aviso error chico">{t("prefsNoCargo")}</div>}

        {fila("solo_david", t("prefSoloDavid"), interruptor("solo_david"))}

        {fila(
          "autores",
          t("prefAutores"),
          <fieldset className="pref-autores" disabled={borrador.solo_david} aria-labelledby="pref-autores">
            {borrador.solo_david && <p className="suave chico pref-nota">Mientras esté «Solo Br. David», los popes quedan afuera y esta lista no se usa.</p>}
            <label className="casilla">
              <input type="checkbox" checked={autoresTodos} onChange={() => tocar({ autores: [] })} disabled={autoresTodos} />
              <span>
                Todos {siempre}
              </span>
            </label>
            {(opciones?.autores ?? []).map((a) => (
              <label key={a.nombre} className="casilla">
                <input type="checkbox" checked={borrador.autores.includes(a.nombre)} onChange={() => alternarAutor(a.nombre)} />
                <span>
                  {a.etiqueta ?? a.nombre} <span className="suave chico">· {a.fragmentos} fragmentos</span>
                </span>
              </label>
            ))}
            {opciones && opciones.autores.length === 0 && <p className="suave chico pref-nota">Todavía no hay popes cargados en el material.</p>}
          </fieldset>,
        )}

        {fila("citas", t("prefCitas"), radios("citas"))}

        {fila(
          "idioma_citas",
          t("prefIdiomaCitas"),
          <select value={borrador.idioma_citas} aria-labelledby="pref-idioma_citas" onChange={(e) => tocar({ idioma_citas: e.target.value as Preferencias["idioma_citas"] })}>
            {valores("idioma_citas").map((v) => (
              <option key={v} value={v}>
                {etiqueta("idioma_citas", v)}
                {v === PREFERENCIAS_DEFECTO.idioma_citas ? ` ${t("prefsDeSiempre")}` : ""}
              </option>
            ))}
          </select>,
        )}

        {fila(
          "canal_defecto",
          t("prefCanal"),
          <select value={borrador.canal_defecto} aria-labelledby="pref-canal_defecto" onChange={(e) => tocar({ canal_defecto: e.target.value })}>
            <option value="">Que me pregunte {t("prefsDeSiempre")}</option>
            {canalesLista.map((c) => (
              <option key={c} value={c}>
                {nombreCanal(canales, c)}
              </option>
            ))}
            {borrador.canal_defecto && !canalesLista.includes(borrador.canal_defecto) && <option value={borrador.canal_defecto}>{nombreCanal(canales, borrador.canal_defecto)}</option>}
          </select>,
        )}

        {fila("largo", t("prefLargo"), radios("largo"))}

        {fila("fuentes", t("prefFuentes"), radios("fuentes"))}

        {fila("pregunta_final", t("prefPreguntaFinal"), interruptor("pregunta_final"))}

        {fila("hashtags", t("prefHashtags"), radios("hashtags"))}

        {fila("modo_campana", t("prefModoCampana"), interruptor("modo_campana"))}

        <div className="prefs-pie">
          <span className={"prefs-estado chico" + (hayCambios && estado === "" ? " prefs-estado-pendiente" : " suave")} role="status">
            {textoEstado}
          </span>
          <div className="prefs-acciones">
            <button type="button" className="boton sutil chico" onClick={() => setBorrador({ ...PREFERENCIAS_DEFECTO })} disabled={distintas === 0 || estado === "guardando"}>
              {t("prefsVolverTodo")}
            </button>
            <button type="button" className="boton sutil chico" onClick={onCerrar} disabled={estado === "guardando"}>
              {t("cancelar")}
            </button>
            <button type="button" className="boton primario chico" onClick={guardar} disabled={!hayCambios || estado === "guardando"}>
              {t("prefsGuardar")}
            </button>
          </div>
        </div>
      </div>
    </Modal>
  );
}
