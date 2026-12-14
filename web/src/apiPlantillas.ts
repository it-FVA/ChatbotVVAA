// Cliente de las plantillas de campaña (api/plantillas_rutas.py). Misma cookie de sesión que el resto.
import { pedir } from "./api";
import type { Publicacion } from "./tiposPublicar";
import type { ListaPlantillas, Plantilla, PlantillaCambios, PlantillaNueva, ProyectoParaPlantilla, VariablePlantilla, VariablesPlantilla } from "./tiposPlantillas";

export interface RespuestaAplicar {
  ok: boolean;
  id: string;
  plantilla_id: string;
  plantilla_nombre: string;
  avisos: string[];
  recompuesta: boolean;
  pieza: Publicacion;
  mensaje: string;
}

export const apiPlantillas = {
  listar: (todas = false, proyecto_id?: string | null) => pedir<ListaPlantillas>(`/plantillas?${todas ? "todas=1&" : ""}${proyecto_id ? "proyecto_id=" + encodeURIComponent(proyecto_id) : ""}`),
  variables: () => pedir<VariablesPlantilla>("/plantillas/variables"),
  proyectos: () => pedir<{ proyectos: ProyectoParaPlantilla[] }>("/plantillas/proyectos"),
  una: (id: string) => pedir<Plantilla>(`/plantillas/${encodeURIComponent(id)}`),
  crear: (datos: PlantillaNueva) => pedir<Plantilla>("/plantillas", { method: "POST", body: JSON.stringify(datos) }),
  desdePieza: (pid: string, datos: { nombre: string; descripcion?: string | null; proyecto_id?: string | null; canales?: string[]; variables?: VariablePlantilla[]; por_defecto?: boolean }) =>
    pedir<Plantilla>(`/plantillas/desde-pieza/${encodeURIComponent(pid)}`, { method: "POST", body: JSON.stringify(datos) }),
  editar: (id: string, cambios: PlantillaCambios) => pedir<Plantilla>(`/plantillas/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify(cambios) }),
  desactivar: (id: string) => pedir<{ ok: boolean; id: string; activa: boolean }>(`/plantillas/${encodeURIComponent(id)}`, { method: "DELETE" }),
  /** Recompone una pieza existente con la plantilla, conservando foto, texto y fecha. */
  aplicar: (pid: string, plantilla_id: string) => pedir<RespuestaAplicar>(`/publicaciones/${encodeURIComponent(pid)}/aplicar-plantilla`, { method: "POST", body: JSON.stringify({ plantilla_id }) }),
};
