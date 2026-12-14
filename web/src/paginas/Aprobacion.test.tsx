// (15/12, documento de Beto) Aprobación con una pieza mandada a varias salidas de una vez: las salidas del mismo grupo van juntas, con las
// vistas previas en fila, y se aprueban o rechazan de una vez (POST /aprobacion/grupo/{grupo}/aprobar y /rechazar).
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../componentes/Toasts";
import { ProyectosProvider } from "../componentes/proyectos/ProyectosContexto";
import { instalarApi } from "../pruebas/apiSimulada";
import Aprobacion, { agruparPorGrupo, ParaAprobar } from "./Aprobacion";
import type { Publicacion } from "../tiposPublicar";

// la sesión es UN objeto estable: los efectos que dependen de `yo` (el conteo de pendientes, los proyectos) no se disparan en cada render
const SESION = {
  yo: {
    usuario: "ana", origen: "prueba", idioma: "es", rol: { nombre: "admin", aprueba: true, publica: true, admin: true, etiqueta: "Administrador" }, nombre: "Ana", email: "ana@ejemplo.org",
    en_tabla: true, tiene_clave: true, debe_cambiar_clave: false,
    canales: [
      { clave: "instagram", nombre: "Instagram", texto: "Instagram", detalle: "", icono: "imagen", en_disenar: true, formato: "vertical", requiere_titulo: false, acepta_aprobacion: true },
      { clave: "facebook", nombre: "Facebook", texto: "Facebook", detalle: "", icono: "megafono", en_disenar: true, formato: "cuadrado", requiere_titulo: false, acepta_aprobacion: true },
    ],
  },
  cargando: false,
  setYo: () => {},
};
vi.mock("../App", () => ({ useSesion: () => SESION }));

const hoy = "2026-12-15T12:00:00+00:00";
function pieza(id: string, extra: Partial<Publicacion>): Publicacion {
  return {
    id, creado: hoy, usuario: "lizzie", canal: "instagram", modo: "real", titulo: "Gratitud", texto: "Hoy agradezco el día", imagen_url: `https://wp/${id}.jpg`, estado: "a_aprobar",
    fecha_programada: "2026-12-20T09:30:00-03:00", resultado: null, estado_texto: "pendiente de aprobación", canal_texto: "Instagram", video_url: null, texto_imagen: "La gratitud", formato: "cuadrado",
    nota: null, propuesta_por: "lizzie", aprobada_por: null, aprobada_en: null, rechazada_por: null, rechazada_en: null, cancelada_por: null, plantilla: null, ver_url: null, link_editar: null,
    error_texto: null, eliminable: false, retomable: false, fecha_sugerida: "2026-12-20", hora_sugerida: "09:30", alt: "Frase de Br. David: “La gratitud”",
    ...extra,
  };
}
const GRUPO = [
  pieza("p1", { grupo: "g1", grupo_salida: "Instagram · Posteo", grupo_n: 1, grupo_total: 3 }),
  pieza("p2", { grupo: "g1", grupo_salida: "Instagram · Historia", grupo_n: 2, grupo_total: 3, formato: "historia" }),
  pieza("p3", { grupo: "g1", grupo_salida: "Facebook · Posteo", grupo_n: 3, grupo_total: 3, canal: "facebook", canal_texto: "Facebook" }),
];
const SUELTA = pieza("s1", { titulo: "Otra pieza suelta", canal: "facebook", canal_texto: "Facebook" });

function montar() {
  render(
    <MemoryRouter initialEntries={["/aprobacion"]}>
      <ToastProvider>
        <ProyectosProvider>
          <Routes>
            <Route path="/aprobacion" element={<Aprobacion />}>
              <Route index element={<ParaAprobar />} />
            </Route>
          </Routes>
        </ProyectosProvider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

describe("Aprobación · grupos de salidas", () => {
  it("agrupa por resultado.grupo y ordena por grupo_n; lo suelto queda solo", () => {
    const g = agruparPorGrupo([SUELTA, GRUPO[2], GRUPO[0], GRUPO[1]]);
    expect(g.map((x) => x.map((p) => p.id))).toEqual([["s1"], ["p1", "p2", "p3"]]);
  });

  it("muestra las tres salidas juntas, en fila, y las aprueba de una vez con una fecha", async () => {
    const u = userEvent.setup();
    const api = instalarApi({
      "GET /aprobacion/para-aprobar": { piezas: [...GRUPO, SUELTA], modos: { instagram: "real", facebook: "real" } },
      "GET /proyectos": { proyectos: [], ubicaciones: {} },
      "POST /aprobacion/grupo/g1/aprobar": { ok: true, estado: "pendiente", n: 3, mensaje: "Aprobadas las 3 salidas. Salen por la cola el 2026-12-21 08:00 (la cola corre cada 15 min)." },
    });
    montar();
    const tarjeta = await screen.findByRole("article", { name: "Una pieza en 3 salidas" });
    const fila = within(tarjeta).getByTestId("grupo-salidas");
    expect(within(fila).getAllByRole("figure")).toHaveLength(3);
    expect(within(fila).getByText("Instagram · Historia")).toBeInTheDocument();
    expect(within(tarjeta).getByText(/Texto alternativo: «Frase de Br. David/)).toBeInTheDocument();
    // la pieza suelta sigue con su tarjeta de siempre
    expect(screen.getByRole("button", { name: "Aprobar y programar" })).toBeInTheDocument();
    // una sola fecha para las tres
    const fecha = within(tarjeta).getByLabelText(/Salen el/);
    expect(fecha).toHaveValue("2026-12-20");
    await u.clear(fecha);
    await u.type(fecha, "2026-12-21");
    await u.clear(within(tarjeta).getByLabelText(/^a las$/));
    await u.type(within(tarjeta).getByLabelText(/^a las$/), "08:00");
    await u.click(within(tarjeta).getByRole("button", { name: /Aprobar las 3 y programar/ }));
    await waitFor(() => expect(api.de("POST", "/aprobacion/grupo/g1/aprobar")).toHaveLength(1));
    expect(api.de("POST", "/aprobacion/grupo/g1/aprobar")[0].cuerpo).toEqual({ fecha: "2026-12-21", hora: "08:00" });
    expect(await screen.findByText(/Aprobadas las 3 salidas/)).toBeInTheDocument();
  });

  it("rechaza las salidas del grupo con una sola nota", async () => {
    const u = userEvent.setup();
    const api = instalarApi({
      "GET /aprobacion/para-aprobar": { piezas: GRUPO, modos: { instagram: "real", facebook: "real" } },
      "GET /proyectos": { proyectos: [], ubicaciones: {} },
      "POST /aprobacion/grupo/g1/rechazar": { ok: true, estado: "rechazada", n: 3, mensaje: "Rechazadas las 3 salidas." },
    });
    montar();
    const tarjeta = await screen.findByRole("article", { name: "Una pieza en 3 salidas" });
    await u.type(within(tarjeta).getByLabelText(/Nota/), "otra foto");
    await u.click(within(tarjeta).getByRole("button", { name: /Rechazar las 3/ }));
    await waitFor(() => expect(api.de("POST", "/aprobacion/grupo/g1/rechazar")).toHaveLength(1));
    expect(api.de("POST", "/aprobacion/grupo/g1/rechazar")[0].cuerpo).toEqual({ nota: "otra foto" });
  });
});
