import type { CanalesMetricas } from "../adminApi";
import { miles } from "../comun";

/** (16/12, Franco; lo que pidió Beto el 14/12) «Qué salió»: una sola tabla con cuántas piezas se publicaron en cada canal, por tipo, en el período.
 *  Antes cada canal tenía su tablita adentro de la tarjeta y había que mirar cinco tarjetas para comparar. Sale de `piezas_por_tipo` de cada canal.
 *  (16/12, segunda pasada) Más legible: una barra con la parte de cada canal sobre el total, los tipos con piezas como chips y los que están en cero
 *  apagados y chicos; los canales sin nada van al final, en gris. */
export function QueSalio({ canales, periodoTexto }: { canales: CanalesMetricas | null; periodoTexto?: string | null }) {
  const filas = (canales?.canales ?? []).filter((c) => (c.piezas_por_tipo?.length ?? 0) > 0);
  if (filas.length === 0) return null;
  const totalDe = (c: (typeof filas)[number]) => (c.piezas_por_tipo ?? []).reduce((m, t) => m + t.cantidad, 0);
  const total = filas.reduce((n, c) => n + totalDe(c), 0);
  const ordenadas = [...filas].sort((a, b) => totalDe(b) - totalDe(a) || filas.indexOf(a) - filas.indexOf(b));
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
          {ordenadas.map((c) => {
            const tipos = c.piezas_por_tipo ?? [];
            const n = totalDe(c);
            const parte = total > 0 ? Math.round((n / total) * 100) : 0;
            return (
              <tr key={c.clave} className={n === 0 ? "met-salio-vacia" : undefined}>
                <th scope="row">{c.texto}</th>
                <td className="met-salio-total">
                  <span>{miles(n)}</span>
                  {n > 0 && (
                    <span className="met-salio-barra" role="img" aria-label={`${parte} % de las piezas del período`} title={`${parte} % de las piezas del período`}>
                      <i style={{ width: `${Math.max(parte, 2)}%` }} />
                    </span>
                  )}
                </td>
                <td className="met-salio-tipos">
                  {n === 0 ? (
                    <span className="suave met-salio-nada">nada en este período</span>
                  ) : (
                    <span className="met-salio-lista">
                      {tipos.map((t) => (
                        <span key={t.tipo} className={"met-salio-tipo" + (t.cantidad === 0 ? " met-salio-cero" : "")}>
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
