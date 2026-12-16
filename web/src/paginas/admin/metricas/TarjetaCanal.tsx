import { useEffect, useState, type FormEvent } from "react";
import { BASE } from "../../../api";
import { Icono } from "../../../componentes/Iconos";
import { fechaCompleta, hace } from "../../../util/fechas";
import { adminApi, type CanalMetricas, type PiezaCanal, type SerieCanal } from "../adminApi";
import { AvisoError, EstadoChip, IconoAdmin, diaCorto, miles } from "../comun";
import { Linea } from "../Graficos";
import { API_CHIP, ETIQUETA, ETIQUETA_GRANDE, ICONO_CANAL, adGrants, clavePrincipal, creditoAdGrants, clavesDe, diasDelPeriodo, grandes, mensaje, numerosPieza, rango, subtituloPeriodo, tasaPrincipal, tasaTexto, variacion } from "./util";

const MES_CORTO = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

/** (16/12, Franco) «2026-06» → «jun». */
function mesCorto(mes: string): string {
  return MES_CORTO[Number(mes.slice(5, 7)) - 1] ?? mes;
}

const NOTA_CARGA = "Para lo que la plataforma no nos deja leer solo: copiá acá lo que ves en sus estadísticas, con el período.";

/** (16/12, Franco) La tarjeta de canal, compacta: chip, tasa de cabecera, hasta tres números con su variación y la tendencia. Lo demás
 *  («Lo último que salió», «La que mejor anduvo», lo anotado a mano, conectar y cargar a mano) va detrás de «Ver detalle». Antes todo
 *  estaba a la vista y la tarjeta tenía ocho bloques. La tablita de piezas por tipo pasó a «Qué salió», arriba, para comparar canales de un vistazo. */
export function TarjetaCanal({ canal, alGuardar, alDesconectar }: { canal: CanalMetricas; alGuardar: () => Promise<void>; alDesconectar: () => void }) {
  const [abierto, setAbierto] = useState(false);
  const chip = API_CHIP[canal.api] ?? API_CHIP.error;
  const nums = canal.ultima ? grandes(canal.ultima.datos, canal.clave) : [];
  const tasa = tasaPrincipal(canal);
  const subtitulo = subtituloPeriodo(canal);
  const [serie, setSerie] = useState<SerieCanal | null>(null);
  const principal = clavePrincipal(canal.clave, canal.ultima?.datos);
  const capturado = canal.ultima?.capturado;
  useEffect(() => {
    // la tendencia es un extra: si no se puede leer, la tarjeta sale igual sin ella
    if (!principal || !capturado) return;
    let vivo = true;
    adminApi
      .serieMetricas(canal.clave, 28)
      .then((r) => vivo && setSerie(r))
      .catch(() => {});
    return () => {
      vivo = false;
    };
  }, [canal.clave, principal, capturado]);
  const ultimas = canal.ultimas_piezas ?? [];
  const manual = canal.manual;
  const manualNums = manual ? Object.entries(manual.datos).filter(([k, v]) => typeof v === "number" && ETIQUETA[k]) : [];
  const conectado = canal.api === "disponible"; // si la plataforma los lee sola, no se carga a mano
  const cabeceraTasa = (canal.tasas as Record<string, number | null> | undefined)?.cabecera_por_100_alcance;
  const credito = creditoAdGrants(canal);
  const mesesAnteriores = credito && credito.meses.length >= 2 ? credito.meses.slice(0, -1) : [];      // el último es el mes en curso: no va en «anteriores»
  const ads = adGrants(canal); // (16/12) Google Ads: la cabecera es el CTR, y Ad Grants exige 5 %
  const hayDetalle = ultimas.length > 0 || !!canal.mejor_pieza || manualNums.length > 0 || !conectado || !!canal.conectar_url || !!canal.enlace || !!canal.conectado;
  return (
    <article className="tarjeta met-canal" data-ayuda="metricas.canal" aria-label={canal.texto}>
      <header className="met-canal-cab">
        <h3>
          <Icono nombre={ICONO_CANAL[canal.clave] ?? "megafono"} tam={18} /> {canal.texto}
        </h3>
        {canal.api === "no_hay" && canal.enlace ? (
          <a className="met-enlace-chip" href={canal.enlace} target="_blank" rel="noopener noreferrer">
            {canal.enlace_texto ?? "Abrir"} <IconoAdmin nombre="externo" tam={12} />
          </a>
        ) : (
          <EstadoChip estado={chip.estado} texto={chip.texto} />
        )}
      </header>
      {canal.api !== "disponible" && canal.nota_api && <p className="suave chico met-nota">{canal.nota_api}</p>}
      {/* (15/12, Beto) la métrica de cabecera va antes que el alcance: guardados + compartidos por cada 100 personas alcanzadas, promedio de las piezas de 28 días */}
      {typeof cabeceraTasa === "number" && (
        <div className="met-cabecera" title="Guardados más compartidos por cada 100 personas alcanzadas, promedio de las piezas publicadas en los últimos 28 días">
          <span className="metrica-valor">{tasaTexto(cabeceraTasa)}</span>
          <span className="metrica-etiqueta">guardan o comparten por cada 100 que la ven</span>
        </div>
      )}
      {/* (16/12, Franco) Google Ads: la tasa de cabecera es el CTR de 28 días (clics por cada 100 impresiones). Google Ad Grants exige 5 % mensual: si no llega, se avisa. */}
      {/* (16/12, Franco) el riesgo se ve, no solo se lee: el CTR en rojo o verde, una barra hasta el 5 % que pide Ad Grants y la flecha de los últimos 7 días */}
      {ads && (
        <div className={"met-cabecera met-ctr" + (ads.cumple5 === false ? " met-ctr-riesgo" : ads.cumple5 === true ? " met-ctr-ok" : "")} title="Clics por cada 100 impresiones (CTR) en los últimos 28 días. Google Ad Grants exige un CTR de 5 % por mes">
          <span className="metrica-valor">{tasaTexto(ads.ctr * 100)} %</span>
          <span className="metrica-etiqueta">de CTR: clics por cada 100 impresiones</span>
          <div className="met-ctr-barra" role="img" aria-label={`CTR ${tasaTexto(ads.ctr * 100)} % sobre un mínimo de 5 %`}>
            <i style={{ width: `${Math.min(100, Math.round((ads.ctr / 0.1) * 100))}%` }} />
            <span className="met-ctr-meta" style={{ left: "50%" }} title="5 %, lo que pide Ad Grants" />
          </div>
          {ads.ctr7d !== null && (
            <span className={"chico met-ctr-tendencia " + (ads.ctr7d > ads.ctr ? "sube" : ads.ctr7d < ads.ctr ? "baja" : "igual")}>
              {ads.ctr7d > ads.ctr ? "↑" : ads.ctr7d < ads.ctr ? "↓" : "="} últimos 7 días: {tasaTexto(ads.ctr7d * 100)} %{ads.ctr7d > ads.ctr ? ", mejorando" : ads.ctr7d < ads.ctr ? ", empeorando" : ""}
            </span>
          )}
        </div>
      )}
      {/* (16/12, Franco) las advertencias tienen que explicarse solas: qué mide Google, qué pasa si no se cumple y qué lo mueve */}
      {ads?.cumple5 === false && (
        <div className="aviso chico met-aviso met-aviso-ads" role="status">
          <p>
            <Icono nombre="alerta" tam={14} /> <b>CTR de {tasaTexto(ads.ctr * 100)} % en 28 días. Google Ad Grants pide 5 % por mes.</b>
          </p>
          <p>
            Ad Grants es el programa de Google que paga estos anuncios sin costo para la Fundación. Cada mes mira los clics por cada 100 impresiones de toda la cuenta: dos
            meses seguidos por debajo de 5 % y la cuenta se desactiva. Sube cuando se detienen las campañas que se muestran mucho y reciben pocos clics, y con palabras
            clave más precisas.
          </p>
        </div>
      )}
      {ads?.cumple5 === true && (
        <p className="suave chico met-aviso-ok" role="status">
          Cumple el 5 % de CTR por mes que pide Google Ad Grants.
        </p>
      )}
      {/* (16/12, Franco) cuánto del crédito mensual de Ad Grants (lo regala Google, no se acumula) se está usando: usado contra el tope, la proyección y los meses anteriores */}
      {credito && (
        <div className="met-credito">
          <div className="met-credito-titulo chico">Crédito de Google Ad Grants este mes</div>
          <div className="met-credito-cifra">
            <span className="metrica-valor">{miles(credito.usado)} de {miles(credito.tope)} USD</span>
            <span className="suave chico">{Math.round((credito.usado / credito.tope) * 100)} % · día {credito.dia} de {credito.diasMes}</span>
          </div>
          <div className="met-credito-barra" role="img" aria-label={`Crédito usado: ${miles(credito.usado)} de ${miles(credito.tope)} USD`}>
            <i style={{ width: `${Math.min(100, Math.round((credito.usado / credito.tope) * 100))}%` }} />
          </div>
          <p className="chico met-credito-frase">
            {credito.dia <= 2
              ? "Recién empieza el mes."
              : credito.proyeccion < credito.tope * 0.8
                ? `A este ritmo el mes termina en ${miles(credito.proyeccion)} USD: quedan unos ${miles(Math.max(0, credito.tope - credito.proyeccion))} sin usar. Es plata que Google regala y no se acumula.`
                : "A este ritmo el mes termina cerca del tope."}
          </p>
          {mesesAnteriores.length > 0 && (
            <p className="suave chico met-credito-meses">Meses anteriores: {mesesAnteriores.map((m) => `${mesCorto(m.mes)} ${miles(m.costo)}`).join(" · ")}</p>
          )}
        </div>
      )}
      {canal.ultima && nums.length > 0 ? (
        <>
          {subtitulo && <div className="suave chico met-periodo">{subtitulo}</div>}
          <div className="met-numeros">
            {nums.map(([k, n]) => {
              const v = variacion(k, n, canal.anterior?.datos);
              return (
                <div key={k} className="met-numero">
                  <div className="metrica-valor">{miles(n)}</div>
                  <div className="metrica-etiqueta">{ETIQUETA_GRANDE[k] ?? ETIQUETA[k]}</div>
                  <span className={"met-var " + v.tipo} title={v.detalle}>
                    {v.texto}
                  </span>
                </div>
              );
            })}
          </div>
          {principal && <Tendencia serie={serie} clave={principal} dias={diasDelPeriodo(canal.ultima.periodo_desde, canal.ultima.periodo_hasta)} />}
          <div className="met-pie">
            {tasa && <div className="suave chico met-tasa">{tasa}</div>}
            {canal.clave === "mail" && (canal.ultima.datos.enviados_frase !== undefined || canal.ultima.datos.lista_contactos !== undefined) && (
              <div className="suave chico met-nota">Las aperturas de la Frase del día no las da Perfit por ahora; las campañas sí.</div>
            )}
            <div className="suave chico">Leído {hace(canal.ultima.capturado)}</div>
          </div>
        </>
      ) : (
        manualNums.length === 0 && <p className="suave chico met-nota">Sin números leídos todavía.</p>
      )}
      {hayDetalle && (
        <details className="met-canal-mas" open={abierto} onToggle={(e) => setAbierto((e.target as HTMLDetailsElement).open)}>
          <summary>
            <IconoAdmin nombre="chevron" tam={14} style={{ transform: abierto ? "rotate(90deg)" : undefined }} /> {abierto ? "Menos" : "Ver detalle"}
            {!abierto && ultimas.length > 0 && <span className="suave chico"> · lo último que salió, la que mejor anduvo</span>}
          </summary>
          <div className="met-canal-detalle">
            {ultimas.length > 0 && (
              <div className="met-bloque">
                <h4>Lo último que salió</h4>
                <ul className="met-lista-piezas">
                  {ultimas.map((p) => (
                    <FilaPiezaCanal key={p.id} pieza={p} />
                  ))}
                </ul>
              </div>
            )}
            {canal.mejor_pieza && (
              <div className="met-bloque">
                <h4>La que mejor anduvo</h4>
                <ul className="met-lista-piezas">
                  <FilaPiezaCanal pieza={canal.mejor_pieza} />
                </ul>
              </div>
            )}
            {manual && manualNums.length > 0 && (
              <div className="met-manual">
                <strong className="chico">Anotado a mano</strong>
                <div className="met-manual-nums">
                  {manualNums.map(([k, n]) => (
                    <span key={k}>
                      {ETIQUETA[k]} <b>{miles(n as number)}</b>
                    </span>
                  ))}
                </div>
                <div className="suave chico">
                  {rango(manual.periodo_desde, manual.periodo_hasta) ? `${rango(manual.periodo_desde, manual.periodo_hasta)} · ` : ""}
                  {manual.por ? `por ${manual.por}, ` : ""}
                  el {fechaCompleta(manual.capturado, false)}
                </div>
                {manual.nota && <div className="chico">{manual.nota}</div>}
              </div>
            )}
            <Acciones canal={canal} conectado={conectado} alGuardar={alGuardar} alDesconectar={alDesconectar} />
          </div>
        </details>
      )}
    </article>
  );
}

function Acciones({ canal, conectado, alGuardar, alDesconectar }: { canal: CanalMetricas; conectado: boolean; alGuardar: () => Promise<void>; alDesconectar: () => void }) {
  const [anotando, setAnotando] = useState(false);
  return (
    <>
      <div className="met-acciones">
        {/* (8/11, Franco) Sitio web: «Conectar» es un link normal a la API (redirige a WordPress.com con la cookie de admin), no un fetch */}
        {canal.conectar_url && !canal.conectado && (
          <a className="boton primario chico" href={`${BASE}${canal.conectar_url}`}>
            <IconoAdmin nombre="externo" tam={14} /> Conectar con WordPress.com
          </a>
        )}
        {canal.conectar_url && canal.conectado && canal.api === "error" && (
          <a className="boton chico" href={`${BASE}${canal.conectar_url}`}>
            Volver a conectar con WordPress.com
          </a>
        )}
        {canal.enlace && (
          <a className="boton chico" href={canal.enlace} target="_blank" rel="noopener noreferrer">
            {canal.enlace_texto ?? "Abrir"} <IconoAdmin nombre="externo" tam={14} />
          </a>
        )}
        {!conectado && (
          <button className="boton chico" onClick={() => setAnotando((a) => !a)} aria-expanded={anotando} data-ayuda="metricas.anotar">
            <IconoAdmin nombre="lapiz" tam={14} /> Cargar números a mano
          </button>
        )}
      </div>
      {canal.conectado && (
        <button type="button" className="met-desconectar" onClick={alDesconectar}>
          Desconectar
        </button>
      )}
      {!conectado && <p className="suave chico met-nota-carga">{NOTA_CARGA}</p>}
      {/* (8/11, Franco) si la plataforma los lee sola no se ofrece cargarlos a mano: confundía («¿para qué, si es automático?») */}
      {anotando && (
        <FormularioAnotar
          canal={canal}
          alCerrar={() => setAnotando(false)}
          alGuardar={async () => {
            await alGuardar();
            setAnotando(false);
          }}
        />
      )}
    </>
  );
}

/** (12/11, Franco) La tendencia del número principal: una línea chica, un punto por día. Con menos de 7 puntos se dice que es lo que se mide desde que empezamos. */
export function Tendencia({ serie, clave, dias }: { serie: SerieCanal | null; clave: string; dias: number }) {
  const nombre = ETIQUETA_GRANDE[clave] ?? ETIQUETA[clave];
  const puntos = (serie?.puntos ?? [])
    .filter((p) => typeof p.datos[clave] === "number")
    .map((p) => ({ etiqueta: diaCorto(p.dia), valor: p.datos[clave], titulo: `${diaCorto(p.dia)}: ${miles(p.datos[clave])} ${nombre} en los ${dias} días hasta ese día` }));
  if (puntos.length === 0) return null;
  if (puntos.length === 1) return <div className="suave chico met-tendencia">Un solo día medido por ahora: la tendencia aparece con el siguiente.</div>;
  return (
    <div className="met-tendencia">
      <Linea puntos={puntos} titulo={`Tendencia: ${nombre}, un punto por día`} formato={miles} />
      <div className="suave chico">{puntos.length < 7 ? "tendencia desde que empezamos a medir" : `${nombre}: total de ${dias} días, medido cada día`}</div>
    </div>
  );
}

/** (12/11, Franco) Una pieza en «Lo último que salió» / «La que mejor anduvo»: título (con link si lo hay), formato y fecha, y sus números en una línea. */
function FilaPiezaCanal({ pieza }: { pieza: PiezaCanal }) {
  const nums = numerosPieza(pieza.metricas as Record<string, unknown> | null);
  const fecha = pieza.fecha ? diaCorto(pieza.fecha.slice(0, 10)) : null;
  const detalle = [pieza.formato, fecha, pieza.campana].filter(Boolean).join(" · ");
  return (
    <li>
      {pieza.ver_url ? (
        <a href={pieza.ver_url} target="_blank" rel="noopener noreferrer">
          {pieza.titulo || "(sin título)"}
        </a>
      ) : (
        <span className="met-pieza-titulo">{pieza.titulo || "(sin título)"}</span>
      )}
      {detalle && <span className="suave chico"> · {detalle}</span>}
      <div className="met-pieza-nums">{nums ?? "sin números todavía"}</div>
    </li>
  );
}

function FormularioAnotar({ canal, alCerrar, alGuardar }: { canal: CanalMetricas; alCerrar: () => void; alGuardar: () => Promise<void> }) {
  const [desde, setDesde] = useState("");
  const [hasta, setHasta] = useState("");
  const [valores, setValores] = useState<Record<string, string>>({});
  const [nota, setNota] = useState("");
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    const datos: Record<string, number> = {};
    for (const [k, v] of Object.entries(valores)) {
      if (v.trim() === "") continue;
      const n = Number(v);
      if (!Number.isInteger(n) || n < 0) {
        setError(`«${ETIQUETA[k]}» tiene que ser un número entero, de cero para arriba.`);
        return;
      }
      datos[k] = n;
    }
    if (Object.keys(datos).length === 0) {
      setError("Cargá al menos un número.");
      return;
    }
    setGuardando(true);
    setError(null);
    try {
      await adminApi.anotarMetrica({ ambito: "canal", ref: canal.clave, canal: canal.clave, periodo_desde: desde || null, periodo_hasta: hasta || null, datos, nota: nota.trim() || null });
      await alGuardar();
    } catch (err) {
      setError(mensaje(err, "No pude guardar los números."));
      setGuardando(false);
    }
  }

  return (
    <form className="met-form" onSubmit={enviar} aria-label={`Cargar números de ${canal.texto}`}>
      <div className="met-form-fechas">
        <label>
          Desde
          <input type="date" value={desde} onChange={(e) => setDesde(e.target.value)} />
        </label>
        <label>
          Hasta
          <input type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} />
        </label>
      </div>
      <div className="met-form-campos">
        {clavesDe(canal.clave).map((k) => (
          <label key={k}>
            {ETIQUETA[k][0].toUpperCase() + ETIQUETA[k].slice(1)}
            <input type="number" min={0} step={1} inputMode="numeric" value={valores[k] ?? ""} onChange={(e) => setValores((v) => ({ ...v, [k]: e.target.value }))} />
          </label>
        ))}
      </div>
      <label>
        Nota
        <input type="text" value={nota} onChange={(e) => setNota(e.target.value)} placeholder="De dónde sacaste los números (opcional)" />
      </label>
      {error && <AvisoError texto={error} />}
      <div className="met-acciones">
        <button type="submit" className="boton chico primario" disabled={guardando}>
          {guardando ? "Guardando…" : "Guardar"}
        </button>
        <button type="button" className="boton chico" onClick={alCerrar} disabled={guardando}>
          Cancelar
        </button>
      </div>
    </form>
  );
}
