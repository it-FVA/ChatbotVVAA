// (15/12, documento de Beto) La campaña como objeto en Proyectos: el panel de detalles de una carpeta deja escribir el objetivo y las fechas,
// y cada cambio va por PATCH /proyectos/{id}. Con la API simulada (pruebas/apiSimulada).
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../componentes/Toasts";
import { ProyectosProvider } from "../componentes/proyectos/ProyectosContexto";
import { instalarApi } from "../pruebas/apiSimulada";

vi.mock("../App", () => {
  const yo = { usuario: "ana", origen: "prueba", idioma: "es", rol: { nombre: "editor", aprueba: false, publica: false, admin: false, etiqueta: "Editor" }, nombre: "Ana", email: "ana@ejemplo.org", en_tabla: true, tiene_clave: true, debe_cambiar_clave: false, canales: [] };
  const sesion = { yo, cargando: false, setYo: () => {} };
  return { useSesion: () => sesion };
});

import Proyectos from "./Proyectos";

const ahora = "2026-12-15T10:00:00+00:00";
const CARPETA = { id: "pr1", nombre: "Gratitud en Acción", descripcion: null, dueno: "ana", padre_id: null, color: null, emoji: null, creado: ahora, actualizado: ahora, permiso: "dueño", objetivo: "Que cada pieza invite a hacer algo", inicio: "2027-01-05", fin: null };

function abrir(extra: Record<string, unknown> = {}) {
  let carpeta = { ...CARPETA };
  const api = instalarApi({
    "GET /proyectos": () => ({ proyectos: [carpeta], ubicaciones: {} }),
    "GET /proyectos/pr1": () => ({ proyecto: carpeta, permiso: "dueño", migas: [{ id: "pr1", nombre: carpeta.nombre }], subcarpetas: [], items: [], compartido_con: [] }),
    "PATCH /proyectos/pr1": (cuerpo: unknown) => {
      carpeta = { ...carpeta, ...(cuerpo as Record<string, unknown>) };
      return carpeta;
    },
    ...extra,
  });
  render(
    <ToastProvider>
      <ProyectosProvider>
        <MemoryRouter initialEntries={["/proyectos/pr1"]}>
          <Routes>
            <Route path="/proyectos/:id" element={<Proyectos />} />
          </Routes>
        </MemoryRouter>
      </ProyectosProvider>
    </ToastProvider>,
  );
  return api;
}

describe("Proyectos: la campaña como objeto", () => {
  it("el panel de detalles muestra el objetivo y las fechas de la carpeta y los guarda al salir del campo", async () => {
    const u = userEvent.setup();
    const api = abrir();
    // la carpeta se lee dos veces (la lista del contexto y el contenido): se espera a que las dos vuelvan antes de tocar nada
    await waitFor(() => expect(api.de("GET", "/proyectos")).toHaveLength(1));
    await waitFor(() => expect(api.de("GET", "/proyectos/pr1")).toHaveLength(1));
    const detalles = () => screen.getByRole("complementary", { name: "Detalles" });
    const objetivo = () => within(detalles()).getByLabelText("Objetivo de la campaña") as HTMLTextAreaElement;
    await waitFor(() => expect(objetivo().value).toBe("Que cada pieza invite a hacer algo"));
    expect((within(detalles()).getByLabelText("Inicio de la campaña") as HTMLInputElement).value).toBe("2027-01-05");
    expect((within(detalles()).getByLabelText("Fin de la campaña") as HTMLInputElement).value).toBe("");
    await new Promise((r) => setTimeout(r, 50));
    fireEvent.change(objetivo(), { target: { value: "Mover a la acción" } });
    await waitFor(() => expect(objetivo().value).toBe("Mover a la acción"));
    fireEvent.focusOut(objetivo());
    await waitFor(() => expect(api.de("PATCH", "/proyectos/pr1")).toHaveLength(1));
    expect(api.de("PATCH", "/proyectos/pr1")[0].cuerpo).toEqual({ objetivo: "Mover a la acción" });
    await waitFor(() => expect(objetivo().value).toBe("Mover a la acción")); // lo guardado vuelve de la API y se mantiene
    const fin = () => within(detalles()).getByLabelText("Fin de la campaña") as HTMLInputElement;
    fireEvent.change(fin(), { target: { value: "2027-01-31" } });
    await waitFor(() => expect(fin().value).toBe("2027-01-31"));
    fireEvent.focusOut(fin());
    await waitFor(() => expect(api.de("PATCH", "/proyectos/pr1")).toHaveLength(2));
    expect(api.de("PATCH", "/proyectos/pr1")[1].cuerpo).toEqual({ fin: "2027-01-31" });
    // sin cambios no manda nada
    await u.click(within(detalles()).getByLabelText("Inicio de la campaña"));
    await u.tab();
    expect(api.de("PATCH", "/proyectos/pr1")).toHaveLength(2);
  });

  it("con permiso de solo ver, el objetivo y las fechas se leen pero no se editan", async () => {
    const carpeta = { ...CARPETA, dueno: "otro", permiso: "ver", fin: "2027-01-31" };
    abrir({
      "GET /proyectos": { proyectos: [carpeta], ubicaciones: {} },
      "GET /proyectos/pr1": { proyecto: carpeta, permiso: "ver", migas: [{ id: "pr1", nombre: carpeta.nombre }], subcarpetas: [], items: [], compartido_con: [] },
    });
    const detalles = await screen.findByRole("complementary", { name: "Detalles" });
    expect(within(detalles).getByText("Que cada pieza invite a hacer algo")).toBeInTheDocument();
    expect(within(detalles).getByText("Campaña del 05/01/2027 al 31/01/2027")).toBeInTheDocument();
    expect(within(detalles).queryByLabelText("Objetivo de la campaña")).not.toBeInTheDocument();
  });
});
