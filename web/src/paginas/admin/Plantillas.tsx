// Gestión → Plantillas (14/12, weekly: plantillas de campaña). Una plantilla es el diseño base de una campaña: casi todos los valores de
// Diseñar quedan fijos (formato por canal, tipografía, peso, tamaño, color, posiciones, logo, firma) y la persona solo toca las variables
// (foto, texto, frase, bajada, firma, fecha, canal). Acá se listan, se crean (a mano o a partir de una pieza existente), se editan, se
// marca la plantilla por defecto de una campaña (Diseñar la propone sola) y se desactivan (no se borran: las piezas la siguen nombrando).
// Proceso acordado: Julián arma el mockup → Beto y Lizzie aprueban → se cargan acá los valores → «Aplicar plantilla» en cada pieza.
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ErrorApi } from "../../api";
import { apiPlantillas } from "../../apiPlantillas";
import { useSesion } from "../../App";
import { definirAyuda } from "../../ayuda/registro";
import { Hueso } from "../../componentes/Comunes";
import { Icono } from "../../componentes/Iconos";
import Modal from "../../componentes/Modal";
import { useToast } from "../../componentes/Toasts";
import type { ParametrosPlantilla, Plantilla, ProyectoParaPlantilla, VariablePlantilla, VariablesPlantilla } from "../../tiposPlantillas";

definirAyuda("plantillas", {
  titulo: "Plantillas",
  que: "El diseño base de cada campaña: fija casi todo y deja pocas variables. Diseñar las ofrece arriba de los controles.",
  pasos: [
    { id: "nueva", texto: "«Nueva plantilla»: a mano, o a partir de una pieza ya diseñada (pegá su id o su link)." },
    { id: "lista", texto: "Cada fila dice a qué campaña pertenece, en qué canales vale y qué puede tocar la persona. «Por defecto» hace que Diseñar la proponga sola en esa campaña." },
  ],
});

const ETIQUETA: Record<string, string> = {
  tipografia: "Tipografía",
  peso: "Peso",
  tamano: "Tamaño del título",
  color: "Color del texto",
  posicion: "Posición del texto",
  alineacion: "Alineación",
  logo: "Logo",
  posicion_logo: "Posición del logo",
  encuadre: "Encuadre de la foto", // (15/12, Beto)
};
const CLAVES_SELECT = ["tipografia", "peso", "tamano", "color", "posicion", "alineacion", "logo", "posicion_logo", "encuadre"] as const;

type Form = {
  nombre: string;
  descripcion: string;
  proyecto_id: string;
  canales: string[];
  variables: VariablePlantilla[];
  por_defecto: boolean;
  parametros: ParametrosPlantilla;
  desde_pieza: string; // id o link de una pieza: los parámetros salen de ella
};

function formDe(pl: Plantilla | null, v: VariablesPlantilla | null): Form {
  const op = v?.opciones ?? {};
  const primero = (k: string) => op[k]?.[0] ?? "";
  return {
    nombre: pl?.nombre ?? "",
    descripcion: pl?.descripcion ?? "",
    proyecto_id: pl?.proyecto_id ?? "",
    canales: pl?.canales ?? [...(v?.canales ?? ["instagram", "facebook"])],
    variables: pl?.variables ?? [...(v?.variables_defecto ?? [])],
    por_defecto: pl?.por_defecto ?? false,
    parametros: {
      formato: { instagram: "vertical", facebook: "cuadrado", ...(pl?.parametros.formato ?? {}) },
      tipografia: pl?.parametros.tipografia ?? primero("tipografia"),
      peso: pl?.parametros.peso ?? "normal",
      tamano: pl?.parametros.tamano ?? "automático",
      color: pl?.parametros.color ?? "blanco",
      posicion: pl?.parametros.posicion ?? "centro",
      alineacion: pl?.parametros.alineacion ?? "centro",
      logo: pl?.parametros.logo ?? "Sin logo",
      posicion_logo: pl?.parametros.posicion_logo ?? "abajo derecha",
      firma: pl?.parametros.firma ?? "— Br. David",
      usar_compuesta: pl?.parametros.usar_compuesta ?? true,
      subtitulo: pl?.parametros.subtitulo ?? "",
      encuadre: pl?.parametros.encuadre ?? "centro", // (15/12, Beto)
      acercamiento: pl?.parametros.acercamiento ?? 1,
      velo_auto: pl?.parametros.velo_auto ?? true,
    },
    desde_pieza: "",
  };
}

/** El id de una pieza a partir de lo que pegó la persona: un id suelto o un link /publicaciones/<id>. */
export function idDePieza(texto: string): string {
  const t = texto.trim();
  const m = t.match(/publicaciones\/([^/?#]+)/);
  return (m ? m[1] : t).trim();
}

export default function Plantillas() {
  const { yo } = useSesion();
  const { avisar } = useToast();
  const [lista, setLista] = useState<Plantilla[] | null>(null);
  const [variables, setVariables] = useState<VariablesPlantilla | null>(null);
  const [proyectos, setProyectos] = useState<ProyectoParaPlantilla[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [editando, setEditando] = useState<Plantilla | "nueva" | null>(null);
  const [ocupado, setOcupado] = useState<string | null>(null);

  const cargar = useCallback(async () => {
    try {
      const [l, v, p] = await Promise.all([apiPlantillas.listar(true), apiPlantillas.variables(), apiPlantillas.proyectos().catch(() => ({ proyectos: [] }))]);
      setLista(l.plantillas);
      setVariables(v);
      setProyectos(p.proyectos);
      setError(null);
    } catch (e) {
      setError(e instanceof ErrorApi ? e.message : "No pude leer las plantillas.");
      setLista([]);
    }
  }, []);
  useEffect(() => {
    cargar();
  }, [cargar]);

  async function cambiar(pl: Plantilla, cambios: Parameters<typeof apiPlantillas.editar>[1], mensaje: string) {
    setOcupado(pl.id);
    try {
      const nueva = await apiPlantillas.editar(pl.id, cambios);
      setLista((l) => (l || []).map((x) => (x.id === nueva.id ? nueva : cambios.por_defecto && x.proyecto_id === nueva.proyecto_id ? { ...x, por_defecto: false } : x)));
      avisar(mensaje);
    } catch (e) {
      avisar(e instanceof ErrorApi ? e.message : "No pude guardar.", "error");
    } finally {
      setOcupado(null);
    }
  }

  const nombreProyecto = (id: string | null) => (id ? proyectos.find((p) => p.id === id)?.nombre ?? null : null);
  const puede = !!(yo?.rol.aprueba || yo?.rol.admin);

  return (
    <section>
      <div className="seccion-cabecera">
        <div>
          <h2>Plantillas de campaña</h2>
          <p className="suave">El diseño base de cada campaña: fija casi todo y deja pocas variables. Diseñar las ofrece arriba de los controles; en una pieza, «Aplicar plantilla».</p>
        </div>
        {puede && (
          <button type="button" className="boton primario" data-ayuda="plantillas.nueva" onClick={() => setEditando("nueva")}>
            <Icono nombre="mas" /> Nueva plantilla
          </button>
        )}
      </div>
      {error && <div className="aviso error">{error}</div>}
      {lista === null ? (
        <div>
          <Hueso ancho="100%" alto={48} radio={10} />
          <Hueso ancho="100%" alto={48} radio={10} style={{ marginTop: 8 }} />
        </div>
      ) : lista.length === 0 ? (
        <p className="suave">Todavía no hay plantillas. Creá la primera a mano o desde una pieza ya diseñada (en la pieza, «Guardar como plantilla»).</p>
      ) : (
        <div className="tarjeta tabla-caja" data-ayuda="plantillas.lista">
          <table className="tabla ancha">
            <thead>
              <tr>
                <th>Plantilla</th>
                <th>Campaña</th>
                <th>Canales</th>
                <th>Fijo</th>
                <th>Variables</th>
                <th>Por defecto</th>
                <th>
                  <span className="visualmente-oculto">Acciones</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {lista.map((pl) => (
                <tr key={pl.id} className={!pl.activa ? "inactivo" : ""}>
                  <td data-col="Plantilla">
                    <strong>{pl.nombre}</strong>
                    {!pl.activa && <span className="chip chico suave">desactivada</span>}
                    {pl.descripcion && <div className="suave chico">{pl.descripcion}</div>}
                  </td>
                  <td data-col="Campaña">{pl.proyecto_nombre || nombreProyecto(pl.proyecto_id) || <span className="suave">general</span>}</td>
                  <td data-col="Canales">{pl.canales_texto.join(", ")}</td>
                  <td data-col="Fijo" className="chico">
                    {[
                      pl.parametros.formato && Object.entries(pl.parametros.formato).map(([c, f]) => `${c === "instagram" ? "IG" : "FB"} ${f}`).join(" · "),
                      pl.parametros.tipografia,
                      pl.parametros.peso,
                      pl.parametros.logo && pl.parametros.logo !== "Sin logo" ? `logo ${pl.parametros.logo}` : "sin logo",
                      pl.parametros.firma ? `firma ${pl.parametros.firma}` : null,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </td>
                  <td data-col="Variables" className="chico">{pl.variables.join(", ")}</td>
                  <td data-col="Por defecto">
                    {pl.proyecto_id ? (
                      <label className="interruptor">
                        <input type="checkbox" checked={pl.por_defecto} disabled={!puede || !pl.activa || ocupado === pl.id} aria-label={`${pl.nombre} por defecto en su campaña`} onChange={(e) => cambiar(pl, { por_defecto: e.target.checked }, e.target.checked ? "Ahora Diseñar la propone sola en esa campaña." : "Ya no es la plantilla por defecto.")} />
                        <span>{pl.por_defecto ? "sí" : "no"}</span>
                      </label>
                    ) : (
                      <span className="suave chico">sin campaña</span>
                    )}
                  </td>
                  <td data-col="" className="celda-acciones">
                    {puede && (
                      <>
                        <button type="button" className="boton sutil chico" onClick={() => setEditando(pl)} aria-label={`Editar ${pl.nombre}`} disabled={ocupado === pl.id}>
                          <Icono nombre="lapiz" tam={15} /> <span className="etiqueta">Editar</span>
                        </button>
                        {pl.activa ? (
                          <button type="button" className="boton peligro sutil chico" onClick={() => cambiar(pl, { activa: false }, "Plantilla desactivada: ya no se ofrece en Diseñar.")} aria-label={`Desactivar ${pl.nombre}`} disabled={ocupado === pl.id}>
                            <Icono nombre="tacho" tam={15} /> <span className="etiqueta">Desactivar</span>
                          </button>
                        ) : (
                          <button type="button" className="boton sutil chico" onClick={() => cambiar(pl, { activa: true }, "Plantilla activada.")} aria-label={`Activar ${pl.nombre}`} disabled={ocupado === pl.id}>
                            <Icono nombre="deshacer" tam={15} /> <span className="etiqueta">Activar</span>
                          </button>
                        )}
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="suave chico">
        Para aplicar una plantilla a una pieza ya cargada: abrila desde <Link to="/publicaciones">Mis publicaciones</Link> o su carpeta y apretá «Aplicar plantilla». Las piezas que ya salieron no se tocan.
      </p>
      {editando && variables && (
        <ModalPlantilla
          inicial={editando === "nueva" ? null : editando}
          variables={variables}
          proyectos={proyectos}
          onCerrar={() => setEditando(null)}
          onGuardada={(pl, nueva) => {
            setLista((l) => (nueva ? [...(l || []), pl] : (l || []).map((x) => (x.id === pl.id ? pl : pl.por_defecto && x.proyecto_id === pl.proyecto_id && x.id !== pl.id ? { ...x, por_defecto: false } : x))));
            setEditando(null);
            avisar(nueva ? `Plantilla «${pl.nombre}» creada.` : "Plantilla guardada.");
          }}
        />
      )}
    </section>
  );
}

// ---------------------------------------------------------------------------------------------------------------------
function ModalPlantilla({ inicial, variables, proyectos, onCerrar, onGuardada }: { inicial: Plantilla | null; variables: VariablesPlantilla; proyectos: ProyectoParaPlantilla[]; onCerrar: () => void; onGuardada: (pl: Plantilla, nueva: boolean) => void }) {
  const [f, setF] = useState<Form>(() => formDe(inicial, variables));
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const set = <K extends keyof Form>(k: K, v: Form[K]) => setF((x) => ({ ...x, [k]: v }));
  const setPar = <K extends keyof ParametrosPlantilla>(k: K, v: ParametrosPlantilla[K]) => setF((x) => ({ ...x, parametros: { ...x.parametros, [k]: v } }));
  const alternar = <T extends string>(lista: T[], v: T) => (lista.includes(v) ? lista.filter((x) => x !== v) : [...lista, v]);
  const desdePieza = !inicial && !!f.desde_pieza.trim();

  async function guardar() {
    setOcupado(true);
    setError(null);
    try {
      const comun = { nombre: f.nombre, descripcion: f.descripcion || null, proyecto_id: f.proyecto_id || null, canales: f.canales, variables: f.variables, por_defecto: f.por_defecto && !!f.proyecto_id };
      if (inicial) onGuardada(await apiPlantillas.editar(inicial.id, { ...comun, parametros: f.parametros }), false);
      else if (desdePieza) onGuardada(await apiPlantillas.desdePieza(idDePieza(f.desde_pieza), comun), true);
      else onGuardada(await apiPlantillas.crear({ ...comun, parametros: f.parametros }), true);
    } catch (e) {
      setError(e instanceof ErrorApi ? e.message : "No pude guardar la plantilla.");
    } finally {
      setOcupado(false);
    }
  }

  return (
    <Modal titulo={inicial ? `Editar «${inicial.nombre}»` : "Nueva plantilla"} onCerrar={onCerrar} ancho={720}>
      <div className="formulario">
        <label>
          Nombre
          <input value={f.nombre} onChange={(e) => set("nombre", e.target.value)} maxLength={80} aria-label="Nombre" />
        </label>
        <label>
          Descripción <span className="suave chico">(opcional; «provisoria hasta el mockup», por ejemplo)</span>
          <input value={f.descripcion} onChange={(e) => set("descripcion", e.target.value)} maxLength={300} aria-label="Descripción" />
        </label>
        <label>
          Campaña
          <select value={f.proyecto_id} onChange={(e) => set("proyecto_id", e.target.value)} aria-label="Campaña">
            <option value="">General (sin campaña)</option>
            {proyectos.map((p) => (
              <option key={p.id} value={p.id}>
                {p.emoji ? `${p.emoji} ` : ""}
                {p.nombre} · {p.dueno}
              </option>
            ))}
          </select>
        </label>
        {f.proyecto_id && (
          <label className="casilla">
            <input type="checkbox" checked={f.por_defecto} onChange={(e) => set("por_defecto", e.target.checked)} /> Plantilla por defecto de la campaña (Diseñar la propone sola en las piezas de esa carpeta)
          </label>
        )}
        <fieldset className="opciones">
          <legend>Canales</legend>
          {variables.canales.map((c) => (
            <label key={c} className="casilla">
              <input type="checkbox" checked={f.canales.includes(c)} onChange={() => set("canales", alternar(f.canales, c))} /> {c === "instagram" ? "Instagram" : "Facebook"}
            </label>
          ))}
        </fieldset>
        <fieldset className="opciones">
          <legend>Lo que la persona puede tocar (variables)</legend>
          {(Object.entries(variables.variables) as [VariablePlantilla, string][]).map(([v, texto]) => (
            <label key={v} className="casilla">
              <input type="checkbox" checked={f.variables.includes(v)} onChange={() => set("variables", alternar(f.variables, v))} /> {texto}
            </label>
          ))}
        </fieldset>
        {!inicial && (
          <label>
            A partir de una pieza <span className="suave chico">(opcional: pegá el id o el link de una pieza ya diseñada y el diseño fijo sale de ella)</span>
            <input value={f.desde_pieza} onChange={(e) => set("desde_pieza", e.target.value)} placeholder="https://…/publicaciones/<id> o el id" aria-label="A partir de una pieza" />
          </label>
        )}
        {!desdePieza && (
          <fieldset className="opciones">
            <legend>Lo fijo (el diseño de la campaña)</legend>
            <div className="pub-fila">
              {variables.canales.map((c) => (
                <label key={c}>
                  Formato en {c === "instagram" ? "Instagram" : "Facebook"}
                  <select value={f.parametros.formato?.[c] ?? ""} onChange={(e) => setPar("formato", { ...(f.parametros.formato ?? {}), [c]: e.target.value })} aria-label={`Formato en ${c}`}>
                    {variables.opciones.formato.map((o) => (
                      <option key={o}>{o}</option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
            <div className="pub-fila">
              {CLAVES_SELECT.map((k) => (
                <label key={k}>
                  {ETIQUETA[k]}
                  <select value={f.parametros[k] ?? ""} onChange={(e) => setPar(k, e.target.value)} aria-label={ETIQUETA[k]}>
                    {(variables.opciones[k] ?? []).map((o) => (
                      <option key={o}>{o}</option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
            <div className="pub-fila">
              <label>
                Firma {f.variables.includes("firma") && <span className="suave chico">(es variable: esta es la inicial)</span>}
                <input value={f.parametros.firma ?? ""} onChange={(e) => setPar("firma", e.target.value)} maxLength={60} aria-label="Firma" />
              </label>
              <label>
                Bajada fija {f.variables.includes("bajada") && <span className="suave chico">(es variable: no se usa)</span>}
                <input value={f.parametros.subtitulo ?? ""} onChange={(e) => setPar("subtitulo", e.target.value)} maxLength={200} aria-label="Bajada fija" />
              </label>
            </div>
            {/* (15/12, Beto) acercamiento de la foto y velo automático, fijos por plantilla como los demás */}
            <div className="pub-fila">
              <label>
                Acercamiento de la foto <span className="suave chico">(1 = entera, hasta {variables.acercamiento_max ?? 3})</span>
                <input type="number" min={1} max={variables.acercamiento_max ?? 3} step={0.1} value={f.parametros.acercamiento ?? 1} onChange={(e) => setPar("acercamiento", Math.min(Math.max(Number(e.target.value) || 1, 1), variables.acercamiento_max ?? 3))} aria-label="Acercamiento de la foto" />
              </label>
              <label className="casilla">
                <input type="checkbox" checked={f.parametros.velo_auto ?? true} onChange={(e) => setPar("velo_auto", e.target.checked)} /> Velo automático (si la foto es clara, sube el velo hasta que la frase se lea)
              </label>
            </div>
            <label className="casilla">
              <input type="checkbox" checked={f.parametros.usar_compuesta ?? true} onChange={(e) => setPar("usar_compuesta", e.target.checked)} /> Publicar la foto con la frase y el logo encima (destildado: la foto sola)
            </label>
          </fieldset>
        )}
        {error && <div className="aviso error chico">{error}</div>}
        <div className="acciones" style={{ justifyContent: "flex-end" }}>
          <button type="button" className="boton" onClick={onCerrar} disabled={ocupado}>
            Cancelar
          </button>
          <button type="button" className="boton primario" onClick={guardar} disabled={ocupado || !f.nombre.trim() || f.canales.length === 0}>
            <Icono nombre="check" /> {ocupado ? "Guardando…" : inicial ? "Guardar" : "Crear"}
          </button>
        </div>
      </div>
    </Modal>
  );
}
