// (14/12, documento de Beto del 12/12: «decidir qué parte del cuadro horizontal se conserva al pasar a vertical») Los controles del
// encuadre del RECORTE VERTICAL y su vista previa (no confundir con Encuadre.tsx, la grilla de nueve de las fotos en Diseñar): a la
// izquierda el cuadro horizontal de muestra que dejó la cola (clips.cuadros.horizontal) con la ventana 9:16 dibujada encima; a la
// derecha, cómo sale. «Cuadro entero» es lo de siempre (el cuadro completo, centrado, sobre el mismo video desenfocado); «Llenar la
// pantalla» recorta una ventana 9:16 de toda la altura, y x dice dónde está (0 izquierda, 50 centro, 100 derecha). Lo elegido va a
// clips.edicion["encuadre"] al regenerar; la cola lo aplica (recortar_clip.filtro_vertical).
import { useState } from "react";
import type { Encuadre as Valor } from "../tipos";
import { Icono } from "./Iconos";

export const ENCUADRE_DEFECTO: Valor = { modo: "completo", x: 50 };
const PRESETS: [string, number][] = [
  ["Izquierda", 0],
  ["Centro", 50],
  ["Derecha", 100],
];

/** Dos encuadres son el mismo video: mismo modo y, si recorta, misma posición. */
export function mismoEncuadre(a: Valor | null | undefined, b: Valor | null | undefined) {
  const na = a ?? ENCUADRE_DEFECTO, nb = b ?? ENCUADRE_DEFECTO;
  return na.modo === nb.modo && (na.modo === "completo" || Math.round(na.x) === Math.round(nb.x));
}

export function textoEncuadre(e: Valor | null | undefined) {
  const v = e ?? ENCUADRE_DEFECTO;
  if (v.modo !== "recorte") return "cuadro entero";
  return PRESETS.find(([, x]) => x === v.x)?.[0].toLowerCase() ?? `al ${v.x} %`;
}

export default function EncuadreVertical({ valor, onCambio, cuadro }: { valor: Valor; onCambio: (e: Valor) => void; cuadro: string | null }) {
  const [prop, setProp] = useState(16 / 9); // ancho/alto del cuadro de muestra (16:9 hasta que cargue)
  const recorte = valor.modo === "recorte";
  const x = Math.max(0, Math.min(100, Math.round(valor.x)));
  // ancho de la ventana 9:16 como porcentaje del cuadro, y dónde empieza según x
  const anchoVentana = Math.min(100, (9 / 16 / prop) * 100);
  const izquierda = ((100 - anchoVentana) * x) / 100;

  return (
    <div className="ev">
      <div className="ev-modos" role="radiogroup" aria-label="Encuadre">
        <label className="casilla">
          <input type="radio" name="encuadre-vertical-modo" checked={!recorte} onChange={() => onCambio({ modo: "completo", x: 50 })} />
          <span>
            Cuadro entero
            <span className="suave chico"> Lo de siempre: el cuadro horizontal completo, chico en el medio, sobre el mismo video desenfocado.</span>
          </span>
        </label>
        <label className="casilla">
          <input type="radio" name="encuadre-vertical-modo" checked={recorte} onChange={() => onCambio({ modo: "recorte", x: valor.x ?? 50 })} />
          <span>
            Llenar la pantalla
            <span className="suave chico"> Se conserva una franja vertical de toda la altura y se recorta el resto: elegí qué parte queda.</span>
          </span>
        </label>
      </div>
      {recorte && (
        <div className="ev-posicion">
          <div className="acciones">
            {PRESETS.map(([nombre, px]) => (
              <button key={nombre} type="button" className={"boton chico" + (x === px ? " activo" : "")} aria-pressed={x === px} onClick={() => onCambio({ modo: "recorte", x: px })}>
                {nombre}
              </button>
            ))}
          </div>
          <label className="ev-rango">
            <span className="chico">Posición</span>
            <input type="range" min={0} max={100} step={1} value={x} aria-label="Posición del encuadre" onChange={(e) => onCambio({ modo: "recorte", x: Number(e.target.value) })} />
            <output className="chico">{x} %</output>
          </label>
        </div>
      )}
      <div className="ev-previa" aria-label="Vista previa del encuadre">
        <figure className="ev-original">
          {cuadro ? <img src={cuadro} alt="Un cuadro del video original" onLoad={(e) => e.currentTarget.naturalHeight && setProp(e.currentTarget.naturalWidth / e.currentTarget.naturalHeight)} /> : <div className="ev-sin-cuadro" />}
          {recorte ? <span className="ventana" style={{ left: `${izquierda}%`, width: `${anchoVentana}%` }} aria-hidden="true" /> : <span className="ventana entera" aria-hidden="true" />}
          <figcaption className="suave chico">{cuadro ? "El original: lo claro es lo que se conserva." : "Cuando el recorte se regenere, acá se ve un cuadro real del video."}</figcaption>
        </figure>
        <figure className={"ev-salida" + (recorte ? " recorte" : " completo")}>
          <div className="lienzo">
            {cuadro ? (
              <>
                {!recorte && <img className="fondo" src={cuadro} alt="" aria-hidden="true" />}
                <img className="frente" src={cuadro} alt="Así sale el vertical" style={recorte ? { objectPosition: `${x}% 50%` } : undefined} />
              </>
            ) : (
              <div className="ev-sin-cuadro vertical">
                <Icono nombre="celular" tam={28} />
              </div>
            )}
          </div>
          <figcaption className="suave chico">Así sale, 9:16 ({recorte ? textoEncuadre(valor) : "cuadro entero"}).</figcaption>
        </figure>
      </div>
    </div>
  );
}
