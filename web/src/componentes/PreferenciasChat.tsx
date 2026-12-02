// (2/12, Franco) «Cómo responde el asistente»: el modal que abre el engranaje a la izquierda del cuadro de escribir, con las diez
// preferencias del chat (GET/PUT /chat/preferencias). Cada cambio se guarda solo (un PUT con lo que cambió) y vale para todos los
// chats de la persona. En cada opción se ve cuál es «lo de siempre» (el valor por defecto): la fila que se aparta se nota y tiene su
// propio «volver a lo de siempre», además del botón general. Reemplaza al interruptor «Solo Br. David» del 26/11.
import { useEffect, useRef, useState, type ReactNode } from "react";
import { ErrorApi } from "../api";
import { apiChat, esDefecto, cuantasDistintas, PREFERENCIAS_DEFECTO, type OpcionesPreferencias, type Preferencias, type RespuestaPreferencias } from "../apiChat";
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

export default function PreferenciasChat({ prefs, opciones, idioma, canales, onGuardado, onCerrar }: Props) {
  const t = textos(idioma);
  const { avisar } = useToast();
  const [estado, setEstado] = useState<"" | "guardando" | "guardado">("");
  const temporizador = useRef<number | null>(null);
  useEffect(() => () => {
    if (temporizador.current) window.clearTimeout(temporizador.current);
  }, []);

  async function guardar(parcial: Partial<Preferencias>) {
    setEstado("guardando");
    try {
      onGuardado(await apiChat.guardarPreferencias(parcial));
      setEstado("guardado");
      if (temporizador.current) window.clearTimeout(temporizador.current);
      temporizador.current = window.setTimeout(() => setEstado(""), 2500);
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
  const distintas = cuantasDistintas(prefs);

  // La fila: nombre, «volver a lo de siempre» si se apartó, explicación y el control. Son funciones que devuelven JSX, no componentes:
  // si fueran componentes definidos acá adentro, React los recrearía en cada render y el foco se iría del control que se acaba de tocar.
  function fila(clave: keyof Preferencias, nombre: string, children: ReactNode) {
    const def = esDefecto(clave, prefs[clave]);
    return (
      <section className={"pref" + (def ? "" : " distinta")} aria-labelledby={`pref-${clave}`}>
        <div className="pref-cabecera">
          <h4 id={`pref-${clave}`}>{nombre}</h4>
          {!def && (
            <button type="button" className="pref-volver" onClick={() => guardar({ [clave]: PREFERENCIAS_DEFECTO[clave] })}>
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
    const v = prefs[clave];
    const def = PREFERENCIAS_DEFECTO[clave];
    return (
      <div className="pref-interruptor">
        <button type="button" role="switch" aria-checked={v} aria-labelledby={`pref-${clave}`} className={"interruptor" + (v ? " encendido" : "")} onClick={() => guardar({ [clave]: !v })}>
          <span className="interruptor-pista" aria-hidden="true">
            <span className="interruptor-perilla" />
          </span>
          <span className="interruptor-texto">{v ? "Sí" : "No"}</span>
        </button>
        {v === def ? siempre : <span className="pref-siempre suave">(lo de siempre: {def ? "sí" : "no"})</span>}
      </div>
    );
  }

  function radios(clave: "citas" | "largo" | "fuentes" | "hashtags") {
    return (
      <div className="pref-radios" role="radiogroup" aria-labelledby={`pref-${clave}`}>
        {valores(clave).map((v) => (
          <label key={v} className="radio pref-radio">
            <input type="radio" name={`pref-${clave}`} value={v} checked={prefs[clave] === v} onChange={() => guardar({ [clave]: v } as Partial<Preferencias>)} />
            <span>
              {etiqueta(clave, v)} {v === PREFERENCIAS_DEFECTO[clave] && siempre}
            </span>
          </label>
        ))}
      </div>
    );
  }

  const autoresTodos = prefs.autores.length === 0;
  function alternarAutor(nombre: string) {
    const lista = prefs.autores.includes(nombre) ? prefs.autores.filter((a) => a !== nombre) : [...prefs.autores, nombre];
    guardar({ autores: lista });
  }
  const canalesLista = opciones?.canales ?? [];

  return (
    <Modal titulo={t("prefsTitulo")} onCerrar={onCerrar} ancho={560}>
      <div className="prefs">
        <p className="prefs-intro suave">{t("prefsIntro")}</p>
        {!opciones && <div className="aviso error chico">{t("prefsNoCargo")}</div>}

        {fila("solo_david", t("prefSoloDavid"), interruptor("solo_david"))}

        {fila(
          "autores",
          t("prefAutores"),
          <fieldset className="pref-autores" disabled={prefs.solo_david} aria-labelledby="pref-autores">
            {prefs.solo_david && <p className="suave chico pref-nota">Mientras esté «Solo Br. David», los popes quedan afuera y esta lista no se usa.</p>}
            <label className="casilla">
              <input type="checkbox" checked={autoresTodos} onChange={() => guardar({ autores: [] })} disabled={autoresTodos} />
              <span>
                Todos {siempre}
              </span>
            </label>
            {(opciones?.autores ?? []).map((a) => (
              <label key={a.nombre} className="casilla">
                <input type="checkbox" checked={prefs.autores.includes(a.nombre)} onChange={() => alternarAutor(a.nombre)} />
                <span>
                  {a.nombre} <span className="suave chico">· {a.fragmentos} fragmentos</span>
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
          <select value={prefs.idioma_citas} aria-labelledby="pref-idioma_citas" onChange={(e) => guardar({ idioma_citas: e.target.value as Preferencias["idioma_citas"] })}>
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
          <select value={prefs.canal_defecto} aria-labelledby="pref-canal_defecto" onChange={(e) => guardar({ canal_defecto: e.target.value })}>
            <option value="">Que me pregunte {t("prefsDeSiempre")}</option>
            {canalesLista.map((c) => (
              <option key={c} value={c}>
                {nombreCanal(canales, c)}
              </option>
            ))}
            {prefs.canal_defecto && !canalesLista.includes(prefs.canal_defecto) && <option value={prefs.canal_defecto}>{nombreCanal(canales, prefs.canal_defecto)}</option>}
          </select>,
        )}

        {fila("largo", t("prefLargo"), radios("largo"))}

        {fila("fuentes", t("prefFuentes"), radios("fuentes"))}

        {fila("pregunta_final", t("prefPreguntaFinal"), interruptor("pregunta_final"))}

        {fila("hashtags", t("prefHashtags"), radios("hashtags"))}

        {fila("modo_campana", t("prefModoCampana"), interruptor("modo_campana"))}

        <div className="prefs-pie">
          <span className="prefs-estado suave chico" role="status">
            {estado === "guardando" ? t("prefsGuardando") : estado === "guardado" ? t("prefsGuardado") : distintas > 0 ? t("prefsActivas")(distintas) : ""}
          </span>
          <button type="button" className="boton sutil chico" onClick={() => guardar({ ...PREFERENCIAS_DEFECTO })} disabled={distintas === 0 || estado === "guardando"}>
            {t("prefsVolverTodo")}
          </button>
        </div>
      </div>
    </Modal>
  );
}
