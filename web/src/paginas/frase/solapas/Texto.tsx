// Solapa «Texto» del detalle del día.
import { useEffect, useState } from "react";
import { type Frase, apiFrases } from "../../../apiFrases";
import { Icono } from "../../../componentes/Iconos";
import type { PropsSolapa } from "./index";

export function EditarTexto({ f, ocupado, onGuardar }: { f: Frase; ocupado: boolean; onGuardar: (texto: string, autor: string, practica: string) => void }) {
  const [texto, setTexto] = useState(f.texto);
  const [autor, setAutor] = useState(f.autor || "");
  const [practica, setPractica] = useState(f.practica || ""); // (14/12, weekly) la práctica del día, editable como el texto
  useEffect(() => {
    setTexto(f.texto);
    setAutor(f.autor || "");
    setPractica(f.practica || "");
  }, [f]);
  const sinCambios = texto.trim() === f.texto && autor.trim() === (f.autor || "") && practica.trim() === (f.practica || "");
  return (
    <div className="fd-form">
      <label>
        Frase
        <textarea value={texto} onChange={(e) => setTexto(e.target.value)} rows={4} />
      </label>
      <label>
        Autor
        <input value={autor} onChange={(e) => setAutor(e.target.value)} />
      </label>
      <label>
        Práctica del día <span className="suave chico">(la segunda historia, sobre placa de color, y el bloque del mail; vacía = ese día sale solo la frase)</span>
        <textarea value={practica} onChange={(e) => setPractica(e.target.value)} rows={3} placeholder="Hoy, antes de dormir, anotá tres cosas chicas por las que estés agradecido." />
      </label>
      <div className="acciones">
        <button type="button" className="boton primario" onClick={() => onGuardar(texto, autor, practica)} disabled={ocupado || sinCambios || !texto.trim()}>
          <Icono nombre="check" tam={15} /> Guardar el texto
        </button>
      </div>
    </div>
  );
}

export default function Texto({ f, ocupado, correr }: PropsSolapa) {
  return (
    <EditarTexto
      f={f}
      ocupado={ocupado}
      onGuardar={(texto, autor, practica) =>
        correr(async () => ((await apiFrases.editar(f.id, { texto, autor, ...(practica.trim() ? { practica: practica.trim() } : { quitar_practica: true }) })), "Guardado."))
      }
    />
  );
}
