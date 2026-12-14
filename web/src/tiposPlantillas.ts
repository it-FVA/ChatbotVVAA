// (14/12, weekly) Plantillas de campaña: lo que devuelve api/plantillas_rutas.py. Una plantilla es un diseño base con nombre: fija casi
// todos los valores de Diseñar (`parametros`, claves = campos de la pieza) y deja pocas `variables` para la persona.

/** Las variables posibles (api/plantillas.VARIABLES): qué puede tocar la persona aunque haya plantilla. */
export type VariablePlantilla = "foto" | "texto" | "frase" | "bajada" | "firma" | "fecha" | "canal";

export interface ParametrosPlantilla {
  formato?: Record<string, string>; // por canal: {instagram: "vertical", facebook: "cuadrado"}
  tipografia?: string;
  peso?: string;
  tamano?: string;
  color?: string;
  posicion?: string;
  alineacion?: string;
  logo?: string;
  posicion_logo?: string;
  firma?: string;
  usar_compuesta?: boolean;
  subtitulo?: string;
  encuadre?: string; // (15/12, Beto) grilla de nueve
  acercamiento?: number; // (15/12) 1 a acercamiento_max
  velo_auto?: boolean; // (15/12) el velo sube solo si la foto es clara
}

export interface Plantilla {
  id: string;
  nombre: string;
  descripcion: string | null;
  proyecto_id: string | null;
  proyecto_nombre: string | null;
  canales: string[];
  canales_texto: string[];
  parametros: ParametrosPlantilla;
  variables: VariablePlantilla[];
  por_defecto: boolean;
  activa: boolean;
  creado_por: string | null;
  creado: string;
  actualizado: string;
  desde_pieza?: string;
}

export interface ListaPlantillas {
  plantillas: Plantilla[];
  variables: Record<VariablePlantilla, string>;
}

export interface VariablesPlantilla {
  variables: Record<VariablePlantilla, string>;
  variables_defecto: VariablePlantilla[];
  canales: string[];
  claves: string[];
  opciones: Record<string, string[]>; // formato, tipografia, peso, tamano, color, posicion, alineacion, logo, posicion_logo, encuadre
  acercamiento_max?: number; // (15/12)
}

export interface PlantillaNueva {
  nombre: string;
  descripcion?: string | null;
  proyecto_id?: string | null;
  canales?: string[];
  parametros: ParametrosPlantilla;
  variables?: VariablePlantilla[];
  por_defecto?: boolean;
}

export type PlantillaCambios = Partial<PlantillaNueva> & { activa?: boolean };

export interface ProyectoParaPlantilla {
  id: string;
  nombre: string;
  dueno: string;
  padre_id: string | null;
  emoji: string | null;
}
