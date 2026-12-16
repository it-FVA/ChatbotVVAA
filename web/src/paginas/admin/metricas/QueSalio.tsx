import type { CanalesMetricas } from "../adminApi";
import { miles } from "../comun";

/** (16/12, Franco; lo que pidió Beto el 14/12) «Qué salió»: una sola tabla con cuántas piezas se publicaron en cada canal, por tipo, en el período.
 *  Antes cada canal tenía su tablita adentro de la tarjeta y había que mirar cinco tarjetas para comparar. Sale de `piezas_por_tipo` de cada canal. */
export function QueSalio({ canales, periodoTexto }: { canales: CanalesMetricas | null; periodoTexto?: string | null }) {
  const filas = (canales?.canales ?? []).filter((c) => (c.piezas_por_tipo?.length ?? 0) > 0);
  if (filas.length === 0) return null;
  const total = filas.reduce((n, c) => n + (c.piezas_por_tipo ?? []).reduce((m, t) => m + t.cantidad, 0), 0);
  return (
    <section className="tarjeta met-salio" id="que-salio" aria-label="Qué salió">
      <header className="met-salio-cab">
        <h3>
          Qué salió{periodoTexto ? ` · ${periodoTexto}` : ""}
          <span className="suave"> · {miles(total)} {total === 1 ? "pieza" : "piezas"}</span>
        </h3>
        <span className="suave chico">Publicadas de verdad, por canal y tipo. La Frase del día cuenta como una más.</span>
      </header>
      <table className="met-salio-tabla" aria-label="Qué salió por canal y tipo">
        <tbody>
          {filas.map((c) => {
            const tipos = c.piezas_por_tipo ?? [];
            const n = tipos.reduce((m, t) => m + t.cantidad, 0);
            return (
              <tr key={c.clave} className={n === 0 ? "suave" : undefined}>
                <th scope="row">{c.texto}</th>
                <td className="met-salio-total">{miles(n)}</td>
                <td className="met-salio-tipos">
                  {n === 0 ? (
                    <span className="suave">nada en este período</span>
                  ) : (
                    <span className="met-salio-lista">
                      {tipos.map((t) => (
                        <span key={t.tipo} className={"met-salio-tipo" + (t.cantidad === 0 ? " suave" : "")}>
                          <b>{miles(t.cantidad)}</b> {t.texto}
                        </span>
                      ))}
                    </span>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </section>
  );
}
