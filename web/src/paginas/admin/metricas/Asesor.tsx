import { useCallback, useEffect, useRef, useState } from "react";
import { aHtml } from "../../../util/markdown";
import { fechaCompleta } from "../../../util/fechas";
import { adminApi, type Apertura, type MensajeAsesor } from "../adminApi";
import { AvisoError, IconoAdmin } from "../comun";
import { mensaje, type Turno } from "./util";

export const SUGERENCIAS = ["¿Cómo nos fue esta semana?", "¿Qué campaña rindió mejor?", "¿Qué canal conviene para la próxima campaña?"];

/** (16/12, Franco) La apertura se parte en dos: lo que se ve siempre («En una línea» y «Lo que más importa») y el resto, plegado
 *  («Campañas», «Gente propia», «Para mirar», «Una cosa para esta semana»). Antes ocupaba media pantalla. */
export function partirApertura(texto: string): { arriba: string; resto: string } {
  const corte = texto.search(/\*\*(Campañas|Gente propia|Para mirar|Falta cargar|Sugerencia|Una cosa para esta semana):\*\*/);
  if (corte <= 0) return { arriba: texto, resto: "" };
  return { arriba: texto.slice(0, corte).trim(), resto: texto.slice(corte).trim() };
}

export function Asesor({ dias, charla, agregar }: { dias: number; charla: Turno[]; agregar: (...t: Turno[]) => void }) {
  const [apertura, setApertura] = useState<Apertura | null>(null);
  const [errorApertura, setErrorApertura] = useState<string | null>(null);
  const [texto, setTexto] = useState("");
  const [pensando, setPensando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fin = useRef<HTMLDivElement>(null);

  // la apertura se pide al entrar (la API la rehace sola si cambiaron los datos) y con «Volver a mirar» (8/11, Franco)
  const [remirando, setRemirando] = useState(false);
  const pedirApertura = useCallback((forzar = false) => {
    let vivo = true;
    if (forzar) setRemirando(true);
    adminApi
      .asesorApertura(dias, forzar)
      .then((a) => vivo && setApertura(a))
      .catch((e) => vivo && setErrorApertura(mensaje(e, "No pude armar el mensaje de hoy.")))
      .finally(() => vivo && setRemirando(false));
    return () => {
      vivo = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    return pedirApertura(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (charla.length) fin.current?.scrollIntoView?.({ block: "nearest" });
  }, [charla.length, pensando]);

  async function preguntar(q: string) {
    const pregunta = q.trim();
    if (!pregunta || pensando) return;
    const nuevo: Turno = { rol: "usuario", texto: pregunta };
    const previos: MensajeAsesor[] = [...charla, nuevo].map((m) => ({ rol: m.rol, texto: m.texto }));
    agregar(nuevo);
    setTexto("");
    setPensando(true);
    setError(null);
    try {
      const r = await adminApi.preguntarAsesor(previos, dias);
      agregar({ rol: "asesor", texto: r.texto, fuentes: r.fuentes, falto: r.falto });
    } catch (e) {
      setError(mensaje(e, "No pude responder."));
    } finally {
      setPensando(false);
    }
  }

  const partes = apertura ? partirApertura(apertura.texto) : null;
  const sugeridas = apertura?.sugeridas?.length ? apertura.sugeridas : SUGERENCIAS;

  return (
    <section className="tarjeta met-asesor" id="resumen" data-ayuda="metricas.asesor" aria-label="Tu asesor de campañas">
      <header className="met-asesor-cab">
        <h2 className="met-asesor-titulo">
          <IconoAdmin nombre="info" /> Tu asesor de campañas
        </h2>
        <span className="suave chico">Lo escribe una IA a partir de los números de la plataforma. Cada respuesta dice de dónde salen y qué le faltó.</span>
      </header>
      {!apertura && !errorApertura && (
        <p className="suave chico" role="status">
          Mirando las campañas y sus números…
        </p>
      )}
      {errorApertura && <AvisoError texto={errorApertura} />}
      {apertura && partes && (
        <div className="met-apertura">
          <div className="suave chico met-apertura-cuando">
            {apertura.nuevo ? "hoy" : `del ${fechaCompleta(apertura.capturado, false)}`} ·{" "}
            <button type="button" className="enlace" onClick={() => pedirApertura(true)} disabled={remirando}>
              {remirando ? "mirando de nuevo…" : "volver a mirar ahora"}
            </button>
          </div>
          <div className="msj-md met-texto" dangerouslySetInnerHTML={{ __html: aHtml(partes.arriba) }} />
          {partes.resto && (
            <details className="met-det met-apertura-resto">
              <summary>Campañas, gente propia y una cosa para esta semana</summary>
              <div className="msj-md met-texto" dangerouslySetInnerHTML={{ __html: aHtml(partes.resto) }} />
            </details>
          )}
          <FuentesYFalto fuentes={apertura.fuentes} falto={apertura.falto} />
        </div>
      )}
      {charla.length > 0 && (
        <div className="met-charla" aria-live="polite">
          {charla.map((m, i) =>
            m.rol === "usuario" ? (
              <div key={i} className="met-burbuja usuario">
                {m.texto}
              </div>
            ) : (
              <BurbujaAsesor key={i} t={m} />
            ),
          )}
          <div ref={fin} />
        </div>
      )}
      {pensando && (
        <p className="suave chico" role="status">
          Mirando las campañas y sus números…
        </p>
      )}
      {error && <AvisoError texto={error} />}
      <form
        className="met-pregunta"
        onSubmit={(e) => {
          e.preventDefault();
          preguntar(texto);
        }}
      >
        <input type="text" value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Preguntale algo sobre las campañas" aria-label="Tu pregunta" disabled={pensando} />
        <button type="submit" className="boton chico primario" disabled={pensando || !texto.trim()}>
          Preguntar
        </button>
      </form>
      {charla.length === 0 && (
        <div className="met-sugerencias">
          {sugeridas.map((s) => (
            <button key={s} type="button" className="boton chico" onClick={() => preguntar(s)} disabled={pensando}>
              {s}
            </button>
          ))}
        </div>
      )}
    </section>
  );
}

function FuentesYFalto({ fuentes, falto }: { fuentes?: string[]; falto?: string[] }) {
  return (
    <>
      {(fuentes?.length ?? 0) > 0 && (
        <details className="met-det">
          <summary>De dónde salen los números</summary>
          <ul className="met-lista">
            {fuentes!.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </details>
      )}
      {(falto?.length ?? 0) > 0 && (
        <details className="met-det">
          <summary>Lo que faltó</summary>
          <ul className="met-lista">
            {falto!.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </details>
      )}
    </>
  );
}

export function BurbujaAsesor({ t, cabecera }: { t: Turno; cabecera?: string }) {
  return (
    <div className="met-burbuja asesor">
      {cabecera && <div className="suave chico">{cabecera}</div>}
      <div className="msj-md met-texto" dangerouslySetInnerHTML={{ __html: aHtml(t.texto) }} />
      <FuentesYFalto fuentes={t.fuentes} falto={t.falto} />
    </div>
  );
}
