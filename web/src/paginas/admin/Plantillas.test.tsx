// (14/12, weekly) Gestión → Plantillas con la API simulada: lista, crear (a mano y desde una pieza), por defecto y desactivar.
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../../componentes/Toasts";
import { instalarApi } from "../../pruebas/apiSimulada";

vi.mock("../../App", () => ({
  useSesion: () => ({ yo: { usuario: "ana", rol: { nombre: "admin", admin: true, aprueba: true, publica: true, etiqueta: "Administrador" } }, cargando: false, setYo: () => {} }),
}));

import Plantillas, { idDePieza } from "./Plantillas";

const PL = {
  id: "pl1", nombre: "Lo común nos convoca", descripcion: "Provisoria hasta el mockup de Julián", proyecto_id: "c1", proyecto_nombre: "Lo común nos convoca",
  canales: ["instagram", "facebook"], canales_texto: ["Instagram", "Facebook"],
  parametros: { formato: { instagram: "vertical", facebook: "cuadrado" }, tipografia: "Raleway (Fundación)", peso: "normal", tamano: "automático", color: "blanco", posicion: "centro", alineacion: "centro", logo: "Sin logo", posicion_logo: "abajo derecha", firma: "— Br. David", usar_compuesta: true, subtitulo: "" },
  variables: ["foto", "texto", "frase", "fecha", "canal"], por_defecto: false, activa: true, creado_por: "franco", creado: "2026-12-14T10:00:00+00:00", actualizado: "2026-12-14T10:00:00+00:00",
};
const VARIABLES = {
  variables: { foto: "La foto", texto: "El texto de la pieza", frase: "La frase sobre la foto", bajada: "La bajada", firma: "La firma", fecha: "Cuándo sale", canal: "El canal" },
  variables_defecto: ["foto", "texto", "frase", "fecha", "canal"], canales: ["instagram", "facebook"],
  claves: ["formato", "tipografia", "peso", "tamano", "color", "posicion", "alineacion", "logo", "posicion_logo", "firma", "usar_compuesta", "subtitulo"],
  opciones: { formato: ["cuadrado", "vertical", "retrato"], tipografia: ["Raleway (Fundación)", "Lora"], peso: ["normal", "fina", "negrita"], tamano: ["automático", "chico"], color: ["blanco", "negro"], posicion: ["centro", "arriba"], alineacion: ["centro", "izquierda"], logo: ["Sin logo", "Blanco"], posicion_logo: ["abajo derecha", "arriba derecha"] },
};

function pantalla(extra: Record<string, unknown> = {}) {
  const api = instalarApi({
    "GET /plantillas": { plantillas: [PL], variables: VARIABLES.variables },
    "GET /plantillas/variables": VARIABLES,
    "GET /plantillas/proyectos": { proyectos: [{ id: "c1", nombre: "Lo común nos convoca", dueno: "julian", padre_id: null, emoji: null }, { id: "c2", nombre: "Gratitud en Acción", dueno: "beto", padre_id: null, emoji: "🙏" }] },
    "PATCH /plantillas/pl1": (cuerpo: unknown) => ({ ...PL, ...(cuerpo as object) }),
    "POST /plantillas": (cuerpo: unknown) => ({ ...PL, id: "pl2", ...(cuerpo as object), proyecto_nombre: "Gratitud en Acción", canales_texto: ["Instagram", "Facebook"] }),
    "POST /plantillas/desde-pieza/abc-123": (cuerpo: unknown) => ({ ...PL, id: "pl3", ...(cuerpo as object), desde_pieza: "abc-123" }),
    ...extra,
  });
  render(
    <MemoryRouter initialEntries={["/aprobacion/plantillas"]}>
      <ToastProvider>
        <Plantillas />
      </ToastProvider>
    </MemoryRouter>,
  );
  return api;
}

describe("Gestión → Plantillas", () => {
  it("lista las plantillas con su campaña, canales, lo fijo y las variables", async () => {
    pantalla();
    const fila = (await screen.findByText("Lo común nos convoca", { selector: "strong" })).closest("tr")!;
    expect(fila).toHaveTextContent("Instagram, Facebook");
    expect(fila).toHaveTextContent("IG vertical · FB cuadrado · Raleway (Fundación) · normal · sin logo · firma — Br. David");
    expect(fila).toHaveTextContent("foto, texto, frase, fecha, canal");
    expect(within(fila).getByRole("checkbox", { name: /por defecto/ })).not.toBeChecked();
  });

  it("marca la plantilla por defecto de la campaña y la desactiva", async () => {
    const u = userEvent.setup();
    const api = pantalla();
    const fila = (await screen.findByText("Lo común nos convoca", { selector: "strong" })).closest("tr")!;
    await u.click(within(fila).getByRole("checkbox", { name: /por defecto/ }));
    await waitFor(() => expect(api.de("PATCH", "/plantillas/pl1")).toHaveLength(1));
    expect(api.de("PATCH", "/plantillas/pl1")[0].cuerpo).toEqual({ por_defecto: true });
    await u.click(within(fila).getByRole("button", { name: /Desactivar/ }));
    await waitFor(() => expect(api.de("PATCH", "/plantillas/pl1")).toHaveLength(2));
    expect(api.de("PATCH", "/plantillas/pl1")[1].cuerpo).toEqual({ activa: false });
    expect(await screen.findByText("desactivada")).toBeInTheDocument();
  });

  it("crea una plantilla a mano con sus valores fijos", async () => {
    const u = userEvent.setup();
    const api = pantalla();
    await u.click(await screen.findByRole("button", { name: /Nueva plantilla/ }));
    const modal = await screen.findByRole("dialog");
    await u.type(within(modal).getByLabelText("Nombre"), "Gratitud en Acción");
    await u.selectOptions(within(modal).getByLabelText("Campaña"), "c2");
    await u.click(within(modal).getByLabelText(/Plantilla por defecto de la campaña/));
    await u.selectOptions(within(modal).getByLabelText("Tipografía"), "Lora");
    await u.selectOptions(within(modal).getByLabelText("Formato en instagram"), "retrato");
    await u.click(within(modal).getByLabelText(/La bajada/));
    await u.click(within(modal).getByRole("button", { name: "Crear" }));
    await waitFor(() => expect(api.de("POST", "/plantillas")).toHaveLength(1));
    expect(api.de("POST", "/plantillas")[0].cuerpo).toMatchObject({
      nombre: "Gratitud en Acción", proyecto_id: "c2", por_defecto: true, canales: ["instagram", "facebook"], variables: ["foto", "texto", "frase", "fecha", "canal", "bajada"],
      parametros: { formato: { instagram: "retrato", facebook: "cuadrado" }, tipografia: "Lora", peso: "normal", logo: "Sin logo", firma: "— Br. David", usar_compuesta: true },
    });
    expect(await screen.findByText("Gratitud en Acción", { selector: "strong" })).toBeInTheDocument();
  });

  it("crea una plantilla a partir de una pieza (id o link) sin pedir los valores", async () => {
    const u = userEvent.setup();
    const api = pantalla();
    await u.click(await screen.findByRole("button", { name: /Nueva plantilla/ }));
    const modal = await screen.findByRole("dialog");
    await u.type(within(modal).getByLabelText("Nombre"), "De la pieza de Pato");
    await u.type(within(modal).getByLabelText("A partir de una pieza"), "https://app/publicaciones/abc-123");
    expect(within(modal).queryByLabelText("Tipografía")).not.toBeInTheDocument(); // lo fijo sale de la pieza
    await u.click(within(modal).getByRole("button", { name: "Crear" }));
    await waitFor(() => expect(api.de("POST", "/plantillas/desde-pieza/abc-123")).toHaveLength(1));
    expect(api.de("POST", "/plantillas/desde-pieza/abc-123")[0].cuerpo).toMatchObject({ nombre: "De la pieza de Pato", proyecto_id: null });
  });

  it("idDePieza acepta un id suelto o un link a la pieza", () => {
    expect(idDePieza(" abc-123 ")).toBe("abc-123");
    expect(idDePieza("https://app/publicaciones/abc-123?x=1")).toBe("abc-123");
    expect(idDePieza("/publicaciones/abc-123")).toBe("abc-123");
  });
});
