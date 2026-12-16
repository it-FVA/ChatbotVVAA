import { useMemo, useState } from "react";
import type { PiezaTabla, PiezasTabla } from "../adminApi";
import { AvisoError, Cargando, diaCorto, miles } from "../comun";
import { tasaTexto } from "./util";

type ColumnaTabla = { clave: string; texto: string; num?: boolean; valor: (p: PiezaTabla) => string | number | null | undefined; ver?: (p: PiezaTabla) => string };
const HORA = (h: number | null | undefined) => (typeof h === "number" ? `${String(h).padStart(2, "0")} h` : "");
export const COLUMNAS_TABLA: ColumnaTabla[] = [
  { clave: "fecha", texto: "Fecha", valor: (p) => p.fecha ?? "", ver: (p) => (p.fecha ? diaCorto(p.fecha.slice(0, 10)) : "") },
  { clave: "titulo", texto: "Pieza", valor: (p) => p.titulo },
  { clave: "canal", texto: "Canal", valor: (p) => p.canal_texto },
  { clave: "tasa", texto: "Tasa por 100", num: true, valor: (p) => p.tasa_cabecera, ver: (p) => (p.tasa_cabecera != null ? tasaTexto(p.tasa_cabecera) : "·") },
  { clave: "alcance", texto: "Alcance", num: true, valor: (p) => p.metricas?.alcance, ver: (p) => (typeof p.metricas?.alcance === "number" ? miles(p.metricas.alcance) : "·") },
  { clave: "guardados", texto: "Guardados", num: true, valor: (p) => p.metricas?.guardados, ver: (p) => (typeof p.metricas?.guardados === "number" ? miles(p.metricas.guardados) : "·") },
  { clave: "compartidos", texto: "Compartidos", num: true, valor: (p) => p.metricas?.compartidos, ver: (p) => (typeof p.metricas?.compartidos === "number" ? miles(p.metricas.compartidos) : "·") },
  { clave: "visitas", texto: "Visitas al sitio", num: true, valor: (p) => p.visitas_sitio, ver: (p) => (typeof p.visitas_sitio === "number" ? miles(p.visitas_sitio) : "·") },
  { clave: "tipo", texto: "Tipo", valor: (p) => p.atributos.tipo },
  { clave: "formato", texto: "Formato", valor: (p) => p.atributos.formato },
  { clave: "fondo", texto: "Fondo", valor: (p) => p.atributos.fondo },
  { clave: "plantilla", texto: "Plantilla", valor: (p) => p.atributos.plantilla, ver: (p) => (p.atributos.plantilla && p.atributos.plantilla !== "sin plantilla" ? p.atributos.plantilla.slice(0, 8) : (p.atributos.plantilla ?? "")) },
  { clave: "campana", texto: "Campaña", valor: (p) => p.atributos.campana ?? "", ver: (p) => p.atributos.campana ?? "sin campaña" },
  { clave: "autor", texto: "Autor", valor: (p) => p.atributos.autor },
  { clave: "tema", texto: "Tema", valor: (p) => p.atributos.tema },
  { clave: "largo", texto: "Largo", valor: (p) => p.atributos.palabras, ver: (p) => p.atributos.largo ?? "" },
  { clave: "hora", texto: "Hora", num: true, valor: (p) => p.atributos.hora, ver: (p) => HORA(p.atributos.hora) },
];

const FRASE = "frase_del_dia";

/** (15/12, Beto) La tabla de piezas: una fila por pieza publicada del período, con la tasa de cabecera y sus atributos como columnas ordenables
 *  (clic en el encabezado; otro clic invierte). Sin gráficos: es para mirar los cortes cuando haya unas 100 piezas.
 *  (16/12, Franco) Con filtros: la Frase del día automática va oculta por defecto (eran 74 de 104 filas y tapaban el resto), y se filtra por canal y formato. */
export function TablaPiezas({ datos, error }: { datos: PiezasTabla | null; error: string | null }) {
  const [orden, setOrden] = useState<{ clave: string; asc: boolean }>({ clave: "fecha", asc: false });
  const [conFrase, setConFrase] = useState(false);
  const [canal, setCanal] = useState("");
  const [formato, setFormato] = useState("");
  const canales = useMemo(() => Array.from(new Map((datos?.piezas ?? []).map((p) => [String(p.canal ?? ""), String(p.canal_texto ?? p.canal ?? "")])).entries()), [datos]);
  const formatos = useMemo(() => Array.from(new Set((datos?.piezas ?? []).map((p) => p.atributos.formato).filter((f): f is string => typeof f === "string" && f.length > 0))), [datos]);
  const nFrase = useMemo(() => (datos?.piezas ?? []).filter((p) => p.atributos.campana_id === FRASE).length, [datos]);
  const filas = useMemo(() => {
    if (!datos) return [];
    const col = COLUMNAS_TABLA.find((c) => c.clave === orden.clave) ?? COLUMNAS_TABLA[0];
    const v = (p: PiezaTabla) => col.valor(p);
    return datos.piezas
      .filter((p) => (conFrase || p.atributos.campana_id !== FRASE) && (!canal || p.canal === canal) && (!formato || p.atributos.formato === formato))
      .sort((a, b) => {
        const x = v(a), y = v(b);
        const vacioX = x == null || x === "", vacioY = y == null || y === "";
        if (vacioX && vacioY) return 0;
        if (vacioX) return 1; // lo vacío siempre al final
        if (vacioY) return -1;
        const r = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), "es");
        return orden.asc ? r : -r;
      });
  }, [datos, orden, conFrase, canal, formato]);
  if (error) return <AvisoError texto={error} />;
  if (!datos) return <Cargando filas={3} />;
  if (datos.piezas.length === 0) return <p className="suave chico">No hay piezas publicadas en este período.</p>;
  const tasa = filas.map((p) => p.tasa_cabecera).filter((t): t is number => typeof t === "number");
  const promedio = tasa.length ? tasa.reduce((a, b) => a + b, 0) / tasa.length : null;
  return (
    <div className="met-piezas-tabla-caja">
      <div className="met-filtros" role="group" aria-label="Filtros de la tabla">
        <label className="chico">
          <input type="checkbox" checked={conFrase} onChange={(e) => setConFrase(e.target.checked)} /> Mostrar la Frase del día automática{nFrase ? ` (${nFrase})` : ""}
        </label>
        <select value={canal} onChange={(e) => setCanal(e.target.value)} aria-label="Canal">
          <option value="">todos los canales</option>
          {canales.map(([k, t]) => (
            <option key={k} value={k}>
              {t}
            </option>
          ))}
        </select>
        <select value={formato} onChange={(e) => setFormato(e.target.value)} aria-label="Formato">
          <option value="">todos los formatos</option>
          {formatos.map((f) => (
            <option key={f} value={f}>
              {f}
            </option>
          ))}
        </select>
      </div>
      {filas.length === 0 ? (
        <p className="suave chico">Ninguna pieza con esos filtros{!conFrase && nFrase ? " (la Frase del día está oculta)" : ""}.</p>
      ) : (
        <table className="met-piezas-tabla" aria-label="Piezas publicadas con su tasa y sus atributos">
          <thead>
            <tr>
              {COLUMNAS_TABLA.map((c) => (
                <th key={c.clave} scope="col" className={c.num ? "num" : undefined} aria-sort={orden.clave === c.clave ? (orden.asc ? "ascending" : "descending") : "none"}>
                  <button type="button" aria-pressed={orden.clave === c.clave} onClick={() => setOrden((o) => ({ clave: c.clave, asc: o.clave === c.clave ? !o.asc : c.num ? false : true }))}>
                    {c.texto}
                    {orden.clave === c.clave ? (orden.asc ? " ↑" : " ↓") : ""}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filas.map((p) => (
              <tr key={p.id}>
                {COLUMNAS_TABLA.map((c) => {
                  const texto = c.ver ? c.ver(p) : String(c.valor(p) ?? "");
                  return (
                    <td key={c.clave} className={[c.num ? "num" : "", c.clave === "tasa" ? "met-tasa-celda" : "", c.clave === "titulo" ? "met-titulo" : ""].filter(Boolean).join(" ") || undefined} title={c.clave === "titulo" ? p.titulo : c.clave === "plantilla" ? (p.atributos.plantilla ?? undefined) : undefined}>
                      {c.clave === "titulo" && p.ver_url ? (
                        <a href={p.ver_url} target="_blank" rel="noopener noreferrer">
                          {p.titulo || "(sin título)"}
                        </a>
                      ) : (
                        texto
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="suave chico">
        {filas.length} {filas.length === 1 ? "pieza" : "piezas"}
        {filas.length !== datos.piezas.length ? ` de ${datos.piezas.length}` : ""}
        {promedio != null ? ` · tasa promedio ${tasaTexto(promedio)} por 100` : ""} · la tasa es guardados más compartidos por cada 100 personas alcanzadas; las visitas al sitio llegan por los enlaces con UTM de cada pieza.
      </p>
    </div>
  );
}
