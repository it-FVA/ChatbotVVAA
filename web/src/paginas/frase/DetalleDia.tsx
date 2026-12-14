// El detalle de un día (ventana): la frase, la vista previa y, para aprobadores, las solapas registradas en solapas/index.ts.
import { diaMes, fechaLarga, horaArgentina } from "../../util/fechas";
import { useCallback, useEffect, useState } from "react";
import { type Dia, type Resumen, apiFrases } from "../../apiFrases";
import { Icono } from "../../componentes/Iconos";
import Modal from "../../componentes/Modal";
import { useToast } from "../../componentes/Toasts";
import { mensajeDe } from "./comun";
import { Buscador } from "./paneles/Buscador";
import { SelectorFormato, TEXTO_FORMATO, useFormatoPrevia } from "./paneles/PreviaFormato";
import { SolicitarCambio } from "./paneles/Solicitudes";
import { SOLAPAS, type Solapa } from "./solapas";

export function DetalleDia({ fecha, version, aprueba, solapaPedida, estiloOpciones, estiloGlobal, practicaActiva = false, onVerMail, onVerWhatsapp, onCerrar, onCambio, ofrecerDeshacer }: { fecha: string; version: number; aprueba: boolean; solapaPedida?: { s: Solapa; n: number } | null; estiloOpciones?: Resumen["estilo_opciones"]; estiloGlobal?: Resumen["estilo_global"]; /** (14/12) el interruptor de la Práctica del día (la segunda historia) */ practicaActiva?: boolean; onVerMail: () => void; onVerWhatsapp: () => void; onCerrar: () => void; onCambio: (nuevaFecha?: string | null) => void; ofrecerDeshacer: (texto: string, hacer: () => Promise<void>) => void }) {
  const { avisar } = useToast();
  const [d, setD] = useState<Dia | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [solapa, setSolapa] = useState<Solapa>(solapaPedida?.s ?? "texto");
  useEffect(() => {
    if (solapaPedida) setSolapa(solapaPedida.s);
  }, [solapaPedida]);
  const [ocupado, setOcupado] = useState(false);
  const [previaOk, setPreviaOk] = useState<boolean | null>(null);
  const [v, setV] = useState(0);
  const [formato, elegirFormato] = useFormatoPrevia();     // (14/12, Julián) historia vertical o cuadrada del mail
  // (15/12, Beto) el aviso del velo automático de la vista previa, junto a la imagen (acá se cambia el diseño del día)
  const [avisoImagen, setAvisoImagen] = useState<string | null>(null);
  const fid = d?.frase?.id ?? null;
  const fotoFrase = d?.frase?.imagen_url ?? null;
  useEffect(() => {
    if (!fid || previaOk === false) {
      setAvisoImagen(null);
      return;
    }
    let vivo = true;
    apiFrases
      .previaInfo(fid, formato)
      .then((i) => vivo && setAvisoImagen(i.aviso))
      .catch(() => vivo && setAvisoImagen(null));
    return () => {
      vivo = false;
    };
  }, [fid, fotoFrase, v, formato, previaOk]);

  const cargar = useCallback(() => {
    apiFrases
      .dia(fecha)
      .then((x) => {
        setD(x);
        setError(null);
        setPreviaOk(null);
      })
      .catch((e) => setError(mensajeDe(e)));
  }, [fecha]);
  useEffect(cargar, [cargar, version]);

  async function correr(accion: () => Promise<string | void>, despues?: string | null, deshacerCon?: { texto: string; hacer: () => Promise<void> }) {
    setOcupado(true);
    try {
      const msg = await accion();
      if (msg) avisar(msg);
      if (deshacerCon) ofrecerDeshacer(deshacerCon.texto, deshacerCon.hacer);
      setV((x) => x + 1);
      onCambio(despues);
    } catch (e) {
      avisar(mensajeDe(e), "error");
    } finally {
      setOcupado(false);
    }
  }

  const f = d?.frase ?? null;
  const SolapaActiva = (SOLAPAS.find((x) => x.clave === solapa) ?? SOLAPAS[0]).Componente;
  const titulo = `${d ? d.dia[0].toUpperCase() + d.dia.slice(1) + " " : ""}${fechaLarga(fecha)}`;

  return (
    <Modal titulo={titulo} onCerrar={onCerrar} ancho={760}>
      {error && <div className="aviso error">{error}</div>}
      {!d && !error && <p className="suave">Cargando…</p>}
      {d && !f && !aprueba && (
        <>
          <p className="suave">Este día no tiene frase{d.pasado ? " y ya pasó." : " todavía: se asigna sola la siguiente de la rotación. Si querés que salga una en particular, pedila:"}</p>
          {!d.pasado && <SolicitarCambio fecha={fecha} actual={null} onHecho={() => onCambio()} />}
        </>
      )}
      {d && !f && aprueba && (
        <>
          <p className="suave">Este día no tiene frase{d.pasado ? " y ya pasó." : ". Elegí una de las validadas sin día:"}</p>
          {!d.pasado && (
            <Buscador
              onElegir={(fr) =>
                correr(
                  async () => (await apiFrases.mover(fr.id, fecha)).mensaje,
                  undefined,
                  { texto: `Asignada al ${diaMes(fecha)}.`, hacer: async () => void (await apiFrases.sacar(fr.id)) },
                )
              }
              textoBoton="Asignar a este día"
              ocupado={ocupado}
            />
          )}
        </>
      )}
      {d && f && (
        <div className="fd-detalle">
          <div className="fd-detalle-izq">
            <blockquote className="fd-cita">{f.texto}</blockquote>
            {f.practica ? (
              <p className="fd-practica">
                <strong>Práctica del día:</strong> {f.practica}
                <span className="suave chico"> · {practicaActiva ? "sale como segunda historia un minuto después de la frase, y en el mail" : "la Práctica del día está apagada: ese día sale solo la frase"}</span>
              </p>
            ) : (
              practicaActiva && <p className="fd-practica suave chico">Sin práctica del día: ese día sale solo la frase.{aprueba && !f.cerrada && !d.pasado ? " Se carga en la solapa «Texto»." : ""}</p>
            )}
            <p className="chico">
              <strong>{f.autor || "(sin autor)"}</strong> · {f.estado === "saltada" ? "⏭ " : ""}
              {f.estado_texto}
              {f.repetida && ` · ↻ ya salió ${f.veces_publicada} ${f.veces_publicada === 1 ? "vez" : "veces"} (última ${String(f.ultima_publicada).slice(0, 10)})`}
              {f.fuente && ` · fuente: ${f.fuente}`}
              {f.tema && ` · tema: ${f.tema}`}
            </p>
            {d.cola && (
              <p className="suave chico">
                Programada: estado <strong>{d.cola.estado}</strong>, sale el {horaArgentina(d.cola.fecha_programada)}
                {d.cola.permalink && (
                  <>
                    {" "}
                    ·{" "}
                    <a href={d.cola.permalink} target="_blank" rel="noreferrer">
                      ver publicación
                    </a>
                  </>
                )}
              </p>
            )}
            {f.cerrada ? (
              <div className="aviso chico">
                <Icono nombre="info" tam={16} /> Esta frase ya está programada o ya salió: {aprueba ? "no se mueve ni se edita desde acá. Para frenarla, cancelá la pieza en Aprobación → Programadas." : "ese día ya no se puede cambiar."}
              </div>
            ) : d.pasado ? (
              <div className="aviso chico">
                <Icono nombre="info" tam={16} /> Ese día ya pasó.
              </div>
            ) : null}
          </div>
          <div className="fd-detalle-der">
            <div className="fd-previa">
              <SelectorFormato valor={formato} onElegir={elegirFormato} />
              {previaOk === false ? (
                <p className="suave chico">Sin foto para la vista previa: elegí una en «Foto de fondo» o cargá una por defecto en Configuración.</p>
              ) : (
                <div className={"fd-previa-par" + (f.practica ? " dos" : "")}>
                  <img className={"fd-previa-" + formato} src={apiFrases.previaUrl(f.id, `${v}-${f.imagen_url || ""}`, undefined, formato)} alt={formato === "historia" ? "Así saldría la historia" : "Así saldría la imagen cuadrada"} onLoad={() => setPreviaOk(true)} onError={() => setPreviaOk(false)} />
                  {/* (14/12, weekly) la segunda historia: la práctica del día sobre placa de color, junto a la primera */}
                  {f.practica && <img className={"fd-previa-" + formato + " fd-previa-practica"} src={apiFrases.practicaUrl(f.id, v, formato)} alt="Así saldría la segunda historia: la práctica del día" title={practicaActiva ? "Sale un minuto después de la frase" : "La Práctica del día está apagada: es solo la vista previa"} />}
                </div>
              )}
              {d.foto?.url && previaOk !== false && (
                <span className="suave chico">
                  {TEXTO_FORMATO[formato]} · foto: {d.foto.de_donde}
                  {f.practica ? " · a la derecha, la segunda historia (práctica)" : ""}
                </span>
              )}
              {avisoImagen && previaOk !== false && (
                <p className="aviso chico fd-aviso-velo" role="status">
                  <Icono nombre="info" tam={14} /> {avisoImagen}
                </p>
              )}
              <div className="fd-previa-botones">
                <button type="button" className="boton chico" onClick={onVerMail} title="El mail de ese día, armado con la plantilla">
                  <Icono nombre="sobre" tam={15} /> Ver el mail
                </button>
                <button type="button" className="boton chico" onClick={onVerWhatsapp} title="Cómo saldría en el grupo de WhatsApp de la comunidad (prototipo, todavía no se manda)">
                  <Icono nombre="celular" tam={15} /> Ver el WhatsApp
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {d && f && !f.cerrada && !d.pasado && !aprueba && (
        <>
          <h3 className="fd-sub">Pedir un cambio para este día</h3>
          <SolicitarCambio fecha={fecha} actual={f} onHecho={() => onCambio()} />
        </>
      )}

      {d && f && !f.cerrada && !d.pasado && aprueba && (
        <>
          <div className="solapas chico fd-solapas" role="tablist">
            {SOLAPAS.map((x) => (
              <button key={x.clave} role="tab" aria-selected={solapa === x.clave} className={"solapa" + (solapa === x.clave ? " activa" : "")} onClick={() => setSolapa(x.clave)}>
                {x.titulo}
              </button>
            ))}
          </div>
          <SolapaActiva f={f} fecha={fecha} d={d} ocupado={ocupado} correr={correr} estiloOpciones={estiloOpciones} estiloGlobal={estiloGlobal} />
        </>
      )}
    </Modal>
  );
}
