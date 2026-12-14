// (15/12, documento de Beto) Encuadre de la foto: grilla de nueve posiciones (qué parte de la foto queda al recortarla al formato) y
// una barra de acercamiento (1 = la foto entera, hasta `max`). Lo usan Diseñar (paso 2) y la solapa «Diseño» de la Frase del día.
// El recorte lo hace la API (imagen.componer_imagen, ENCUADRES / ACERCAMIENTO_MAX): acá solo se eligen los valores.
import { useEffect, useState } from "react";

/** = imagen.ENCUADRES, en el orden de la grilla (fila por fila). */
export const ENCUADRES = ["arriba izquierda", "arriba centro", "arriba derecha", "centro izquierda", "centro", "centro derecha", "abajo izquierda", "abajo centro", "abajo derecha"] as const;
export const ACERCAMIENTO_MAX = 3;

export default function Encuadre({ valor, acercamiento, max = ACERCAMIENTO_MAX, encuadres, deshabilitado = false, alSoltar = false, nota, onEncuadre, onAcercamiento }: {
  valor: string;
  acercamiento: number;
  max?: number;
  /** las posiciones que ofrece la API (opciones.encuadres); sin lista, las nueve de siempre */
  encuadres?: readonly string[] | string[];
  deshabilitado?: boolean;
  /** true: el acercamiento se avisa recién al soltar la barra (la Frase del día guarda en cada cambio); false: en vivo (Diseñar tiene su propio retardo) */
  alSoltar?: boolean;
  nota?: string;
  onEncuadre: (v: string) => void;
  onAcercamiento: (z: number) => void;
}) {
  // siempre en el orden de la grilla (la API lista «centro» primero); la lista de la API solo dice cuáles existen
  const lista = encuadres?.length ? ENCUADRES.filter((k) => encuadres.includes(k)) : ENCUADRES;
  const [z, setZ] = useState(acercamiento);
  useEffect(() => setZ(acercamiento), [acercamiento]);
  const redondo = (n: number) => Math.round(n * 10) / 10;
  const cambiar = (n: number) => {
    setZ(n);
    if (!alSoltar) onAcercamiento(n);
  };
  const soltar = () => {
    if (alSoltar && redondo(z) !== redondo(acercamiento)) onAcercamiento(redondo(z));
  };
  return (
    <div className="encuadre">
      <span className="encuadre-titulo">
        Encuadre <span className="suave chico">(qué parte de la foto queda{nota ? `; ${nota}` : ""})</span>
      </span>
      <div className="encuadre-fila">
        <div className="encuadre-grilla" role="radiogroup" aria-label="Encuadre">
          {lista.map((k) => (
            <button key={k} type="button" role="radio" aria-checked={valor === k} aria-label={k} title={k} className={"encuadre-celda" + (valor === k ? " on" : "")} disabled={deshabilitado} onClick={() => onEncuadre(k)}>
              <span />
            </button>
          ))}
        </div>
        <label className="encuadre-zoom">
          <span>
            Acercamiento <strong>{redondo(z).toFixed(1)}×</strong>
          </span>
          <input
            type="range"
            min={1}
            max={max}
            step={0.1}
            value={z}
            disabled={deshabilitado}
            aria-label="Acercamiento"
            onChange={(e) => cambiar(Number(e.target.value))}
            onPointerUp={soltar}
            onKeyUp={soltar}
            onBlur={soltar}
          />
          <span className="suave chico">1× es la foto entera recortada al formato; más, se acerca al punto elegido en la grilla.</span>
        </label>
      </div>
    </div>
  );
}
