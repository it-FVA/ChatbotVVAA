// Lo que devuelve la API (api/main.py y api/recortes.py).

export interface Rol {
  nombre: string;
  crea: boolean;
  aprueba: boolean;
  admin: boolean; // configuración (estilo por defecto del equipo, etc.); un admin también aprueba
  publica: boolean;
}

export interface Yo {
  usuario: string;
  origen: string;
  idioma: string;
  rol: Rol;
  // (22/10) de la tabla `usuarios`; si la persona sigue solo en secrets, en_tabla = false y nombre/email = null
  nombre: string | null;
  email: string | null;
  en_tabla: boolean;
  tiene_clave: boolean;
  debe_cambiar_clave: boolean; // clave temporal puesta por un admin: hay que cambiarla antes de seguir
  /** (3/11) El registro de canales de la API (canales.py): la web no tiene listas propias. */
  canales: CanalInfo[];
}

/** Un canal del registro único (canales.py → GET /yo, GET /publicaciones/modos `todos`). */
export interface CanalInfo {
  clave: string; // wordpress | instagram | facebook | youtube | mail | home | whatsapp | newsletter
  nombre: string; // como lo nombra la API («WordPress»)
  texto: string; // nombre visible («Blogpost»)
  detalle: string; // la línea de la tarjeta de Diseñar
  icono: string; // nombre de icono (componentes/Iconos.tsx)
  en_disenar: boolean; // aparece en Diseñar y en el menú
  formato: string | null; // formato de foto sugerido
  requiere_titulo: boolean;
  acepta_aprobacion: boolean;
  frase: string | null; // nombre en la Frase del día (null = la frase no sale por acá)
}

// (22/10) Administración → Usuarios (api/cuentas.py; nunca viene el hash)
export interface Usuario {
  id: string;
  usuario: string;
  email: string | null;
  nombre: string | null;
  rol: "creador" | "aprobador" | "admin" | string;
  tiene_clave: boolean;
  clave_temporal: boolean;
  activo: boolean;
  creado: string;
  actualizado: string | null;
  ultimo_login: string | null;
  creado_por: string | null;
}

export interface Autorizado {
  email: string;
  rol: string;
  nota: string | null;
  agregado_por: string | null;
  creado: string | null;
}

export interface Cambio {
  id: number;
  cuando: string;
  quien: string;
  accion: string;
  usuario: string | null;
  detalle: Record<string, unknown> | null;
}

export interface Estilo {
  tipografia: string;
  tamano: string;
  color: string;
  fondo: string;
  negrita: boolean;
  posicion: string;
}

/** (14/12, documento de Beto) Qué parte del cuadro horizontal conserva el vertical: el cuadro entero sobre fondo desenfocado
 *  («completo», lo de siempre) o una ventana 9:16 de toda la altura («recorte»), con x de 0 (izquierda) a 100 (derecha). */
export interface Encuadre {
  modo: "completo" | "recorte";
  x: number;
}

/** (14/12) Lo que deja la cola al terminar: la tira de cuadros del video (para elegir la portada) y, en vertical, un cuadro del
 *  tramo tal como está en el original (para la vista previa del encuadre). */
export interface Cuadros {
  tira: string[];
  horizontal: string | null;
}

export interface RespuestaPortada {
  ok: boolean;
  portada_url: string | null;
  portada_efectiva: string | null;
}

export interface Opciones {
  tipografias: string[];
  tamanos: Record<string, number>;
  colores: Record<string, string>;
  fondos: Record<string, { tipo: string; color: string | null; alpha: string }>;
  posiciones: string[];
  estilo_defecto: Estilo;
  estilo_equipo: Estilo | null;
  limites: { min_ms: number; max_ms: number; min_pedazo_ms?: number; portada_mb?: number };
  encuadres?: Record<string, number | null>; // (14/12) nombre → x (null = cuadro entero)
  encuadre_defecto?: Encuadre;
  cuadros_tira?: number;
}

export interface SinPausas {
  antes: number;
  despues: number;
  pausas: number;
}

export interface Edicion {
  inicio_ms?: number;
  fin_ms?: number;
  srt?: string;
  estilo?: Estilo;
  quitar_pausas?: boolean;
  sin_pausas?: SinPausas;
  segmentos?: number[][]; // [[a_ms, b_ms], …] absolutos del original, EN ORDEN DE SALIDA (22/10: se pueden reordenar)
  segmentos_hechos?: number[][];
  timeline?: number[][]; // lo que queda del tramo plano en el video actual, en el orden en que sale
  encuadre?: Encuadre; // (14/12) solo vertical
}

export interface Recorte {
  id: string;
  creado: string;
  video_id: string;
  inicio_ms: number;
  fin_ms: number;
  formato: "horizontal" | "vertical";
  titulo: string | null;
  pedido_por: string | null;
  estado: "pedido" | "listo" | "error";
  url: string | null;
  error: string | null;
  procesado_en: string | null;
  srt: string | null;
  edicion: Edicion | null;
  nota: string | null;
  estilo: Estilo | null;
  // derivados (api/recortes._decorar)
  propio: boolean;
  puede_editar: boolean;
  permiso?: "dueño" | "editar" | "ver"; // (4/11) solo en GET /recortes/{id}: «editar» también por una carpeta compartida
  puede_borrar: boolean;
  compartido: boolean; // (2/11) lo compartió su dueño con el equipo
  puede_compartir: boolean;
  regenerando: boolean;
  estado_texto: string;
  miniatura: string | null;
  subido?: boolean; // (5/11) video propio subido a mano: sin video de YouTube detrás
  duracion_ms: number;
  sin_pausas: SinPausas | null;
  segmentos_hechos: number[][] | null;
  timeline: number[][] | null;
  // (14/12) portada del reel y encuadre del vertical
  portada_url: string | null; // la elegida (un cuadro de la tira o una imagen propia); null = vale el del medio
  portada_efectiva: string | null; // la que va al publicar: la elegida o el cuadro del medio de la tira
  cuadros: Cuadros | null;
  encuadre: Encuadre | null; // null en horizontal y en videos subidos
}

export interface Linea {
  n?: string;
  inicio: string; // 'HH:MM:SS,mmm' en la timeline del video actual
  fin: string;
  texto: string;
}

export interface Detalle extends Recorte {
  srt_actual: string;
  lineas: Linea[];
  srt_corregido: boolean;
  estilo_actual: Estilo;
  estilo_propio: boolean;
  version?: string | null; // (5/11) edicion.guardado_en: se manda al guardar para avisar si otra persona guardó antes
}

export interface Uso {
  id: number;
  usuario?: string;
  canal: string;
  estado: string;
  titulo?: string;
}

export interface RespuestaEdicion {
  ok: boolean;
  edicion: Edicion;
  partes: string[];
  avisos: string[];
  mensaje: string;
  version?: string | null;
}
