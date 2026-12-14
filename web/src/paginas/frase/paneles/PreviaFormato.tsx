// (14/12, weekly: pedido de Julián) La vista previa de la frase en los dos formatos que salen de verdad: la historia vertical de Instagram
// (1080×1920, la que importa para ver el recorte de cada foto apaisada) y la cuadrada del mail y el posteo (1080×1080). La elección se
// recuerda en el navegador y la comparten la tarjeta «Mañana», el detalle del día y las propuestas de foto.
import { useCallback, useEffect, useState } from "react";

export type FormatoPrevia = "historia" | "cuadrado";
export const FORMATOS_PREVIA: FormatoPrevia[] = ["historia", "cuadrado"];
export const TEXTO_FORMATO: Record<FormatoPrevia, string> = { historia: "Historia de Instagram (1080×1920)", cuadrado: "Cuadrada: mail y posteo (1080×1080)" };
const CLAVE = "fd-previa-formato";
const EVENTO = "fd-previa-formato";

function leer(): FormatoPrevia {
  try {
    return localStorage.getItem(CLAVE) === "cuadrado" ? "cuadrado" : "historia";
  } catch {
    return "historia";
  }
}

/** El formato elegido para las vistas previas (historia por defecto). Cambiarlo en un lugar lo cambia en todos: se avisa por un evento en window. */
export function useFormatoPrevia(): [FormatoPrevia, (f: FormatoPrevia) => void] {
  const [formato, setFormato] = useState<FormatoPrevia>(leer);
  useEffect(() => {
    const al = () => setFormato(leer());
    window.addEventListener(EVENTO, al);
    return () => window.removeEventListener(EVENTO, al);
  }, []);
  const elegir = useCallback((f: FormatoPrevia) => {
    try {
      localStorage.setItem(CLAVE, f);
    } catch {
      /* sin almacenamiento: queda para esta vista */
    }
    setFormato(f);
    window.dispatchEvent(new Event(EVENTO));
  }, []);
  return [formato, elegir];
}

/** Dos botones: Historia · Cuadrada. */
export function SelectorFormato({ valor, onElegir }: { valor: FormatoPrevia; onElegir: (f: FormatoPrevia) => void }) {
  return (
    <div className="fd-formato" role="group" aria-label="Formato de la vista previa">
      {FORMATOS_PREVIA.map((k) => (
        <button key={k} type="button" className={"boton chico" + (valor === k ? " activo" : "")} aria-pressed={valor === k} title={TEXTO_FORMATO[k]} onClick={() => onElegir(k)}>
          {k === "historia" ? "Historia" : "Cuadrada"}
        </button>
      ))}
    </div>
  );
}
