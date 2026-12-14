// (14/12, documento de Beto del 12/12: «elegir la portada del reel, hoy queda un cuadro al azar, a veces con los ojos cerrados»)
// La tira de cuadros que dejó la cola (clips.cuadros.tira, 7 cuadros a intervalos regulares del video terminado) y la portada del
// reel: un clic en un cuadro la elige (clips.portada_url), «Subir una portada» manda una imagen propia. Sin elección vale el cuadro
// del medio. Se guarda al instante, sin regenerar: la portada es un dato aparte del video. Al publicar el reel desde Diseñar va como
// cover_url del contenedor de Instagram (canales._instagram_video).
import { useRef, useState } from "react";
import { api, ErrorApi } from "../api";
import type { Cuadros } from "../tipos";
import { Icono } from "./Iconos";
import { useToast } from "./Toasts";

interface Props {
  id: string;
  cuadros: Cuadros | null;
  portada: string | null;
  formato: "horizontal" | "vertical";
  editable: boolean;
  onCambio?: (portada: string | null, efectiva: string | null) => void;
}

export const TIPOS_PORTADA = "image/jpeg,image/png,image/webp";

export default function Portada({ id, cuadros, portada, formato, editable, onCambio }: Props) {
  const { avisar } = useToast();
  const [actual, setActual] = useState<string | null>(portada);
  const [ocupado, setOcupado] = useState(false);
  const archivo = useRef<HTMLInputElement>(null);
  const tira = cuadros?.tira ?? [];
  const medio = tira.length ? tira[Math.floor(tira.length / 2)] : null;
  const efectiva = actual || medio;
  const propia = !!actual && !tira.includes(actual);

  async function guardar(url: string | null) {
    if (!editable || ocupado || url === actual) return;
    setOcupado(true);
    try {
      const r = await api.portada(id, url);
      setActual(r.portada_url);
      onCambio?.(r.portada_url, r.portada_efectiva);
      avisar(r.portada_url ? "Portada elegida." : "Portada sacada: va el cuadro del medio.");
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude guardar la portada.", "error");
    } finally {
      setOcupado(false);
    }
  }

  async function subir(f: File | undefined) {
    if (!f || !editable) return;
    setOcupado(true);
    try {
      const form = new FormData();
      form.append("archivo", f);
      const r = await api.subirPortada(id, form);
      setActual(r.portada_url);
      onCambio?.(r.portada_url, r.portada_efectiva);
      avisar("Portada subida y elegida.");
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude subir la imagen.", "error");
    } finally {
      setOcupado(false);
      if (archivo.current) archivo.current.value = "";
    }
  }

  return (
    <div className="portada" aria-busy={ocupado}>
      {tira.length === 0 && !propia && (
        <p className="suave chico">
          Este recorte es anterior a la tira de cuadros: la cola la arma la próxima vez que lo regeneres (cualquier cambio sirve).
          {editable ? " Mientras tanto podés subir una imagen propia." : ""}
        </p>
      )}
      {tira.length > 0 && (
        <div className={"tira " + formato} role={editable ? "radiogroup" : undefined} aria-label="Cuadros del video">
          {tira.map((u, i) => {
            const elegido = u === efectiva;
            const titulo = `Cuadro ${i + 1} de ${tira.length}` + (u === medio ? " (el del medio: vale si no elegís ninguno)" : "");
            return editable ? (
              <button key={u} type="button" className={"cuadro" + (elegido ? " elegido" : "")} role="radio" aria-checked={elegido} aria-label={titulo} title={titulo} disabled={ocupado} onClick={() => guardar(u === actual ? null : u)}>
                <img src={u} alt="" loading="lazy" />
                {elegido && (
                  <span className="cuadro-marca" aria-hidden="true">
                    <Icono nombre="check" tam={14} /> {actual ? "portada" : "por defecto"}
                  </span>
                )}
              </button>
            ) : (
              <div key={u} className={"cuadro" + (elegido ? " elegido" : "")} title={titulo}>
                <img src={u} alt={titulo} loading="lazy" />
                {elegido && (
                  <span className="cuadro-marca" aria-hidden="true">
                    <Icono nombre="check" tam={14} /> {actual ? "portada" : "por defecto"}
                  </span>
                )}
              </div>
            );
          })}
        </div>
      )}
      {propia && (
        <div className={"portada-propia " + formato}>
          <img src={actual!} alt="Portada propia" />
          <span className="chip amarillo">
            <Icono nombre="check" tam={12} /> imagen propia, es la portada
          </span>
        </div>
      )}
      {editable && (
        <div className="acciones portada-acciones">
          <input ref={archivo} type="file" accept={TIPOS_PORTADA} hidden aria-label="Imagen de portada" onChange={(e) => subir(e.target.files?.[0])} />
          <button type="button" className="boton" disabled={ocupado} onClick={() => archivo.current?.click()} title="Una imagen propia (jpg, png o webp, hasta 5 MB) como portada">
            <Icono nombre="imagen" /> {ocupado ? "Guardando…" : "Subir una portada"}
          </button>
          {actual && (
            <button type="button" className="boton sutil" disabled={ocupado} onClick={() => guardar(null)} title="Sacar la portada elegida: al publicar va el cuadro del medio">
              <Icono nombre="cruz" /> Volver al cuadro del medio
            </button>
          )}
        </div>
      )}
    </div>
  );
}
