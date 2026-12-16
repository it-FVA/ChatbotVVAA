// (16/12, Franco) La barra lateral con la app entera (App.tsx, API simulada): «Gestión» tiene Aprobación, Métricas y Plantillas al mismo
// nivel para quien supervisa (rol «aprobador»), los admins ven además Administración y un creador no ve el grupo. El rol «aprobador» se
// muestra como «supervisor». Y los links viejos (/aprobacion/metricas, /aprobacion/plantillas, /administracion/metricas) redirigen a las
// rutas nuevas conservando la consulta (el regreso de WordPress.com).
import { cleanup, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App";
import { instalarApi } from "../pruebas/apiSimulada";
import { ToastProvider } from "./Toasts";

const SUPERVISA = { nombre: "aprobador", crea: true, aprueba: true, admin: false, publica: false };
const ADMIN = { nombre: "admin", crea: true, aprueba: true, admin: true, publica: false };
const CREA = { nombre: "creador de contenido", crea: true, aprueba: false, admin: false, publica: false };

function abrir(rol: typeof SUPERVISA, ruta = "/cuenta") {
  instalarApi({
    "GET /yo": { usuario: "ana", origen: "prueba", idioma: "es", rol, nombre: "Ana", email: "ana@ejemplo.org", en_tabla: true, tiene_clave: true, debe_cambiar_clave: false, canales: [] },
    "GET /proyectos": { proyectos: [], ubicaciones: {} },
  });
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <ToastProvider>
        <App />
      </ToastProvider>
    </MemoryRouter>,
  );
}

const gestion = async () => {
  const nav = await screen.findByRole("navigation", { name: "Secciones" });
  return ["Aprobación", "Métricas", "Plantillas", "Administración"].filter((t) => within(nav).queryByRole("link", { name: t }));
};

beforeEach(() => {
  vi.stubGlobal("ResizeObserver", class { observe() {} unobserve() {} disconnect() {} });
  vi.stubGlobal("matchMedia", (q: string) => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {}, onchange: null, dispatchEvent: () => false }));
});

describe("Barra → Gestión", () => {
  it("quien supervisa ve tres entradas: Aprobación, Métricas y Plantillas (y su rol se lee «supervisor»)", async () => {
    abrir(SUPERVISA);
    expect(await gestion()).toEqual(["Aprobación", "Métricas", "Plantillas"]);
    expect(screen.getByText("Gestión")).toBeInTheDocument();
    expect(screen.getByText("supervisor")).toBeInTheDocument();
    expect(screen.queryByText("aprobador")).not.toBeInTheDocument();
  });

  it("un admin ve las tres más Administración", async () => {
    abrir(ADMIN);
    expect(await gestion()).toEqual(["Aprobación", "Métricas", "Plantillas", "Administración"]);
  });

  it("un creador no ve el grupo Gestión", async () => {
    abrir(CREA);
    expect(await gestion()).toEqual([]);
    expect(screen.queryByText("Gestión")).not.toBeInTheDocument();
  });

  it("/aprobacion/metricas y /administracion/metricas redirigen a /metricas conservando ?wordpress=…", async () => {
    for (const vieja of ["/aprobacion/metricas", "/administracion/metricas"]) {
      abrir(SUPERVISA, `${vieja}?wordpress=ok`);
      expect(await screen.findByRole("heading", { level: 1, name: "Métricas" })).toBeInTheDocument();
      expect(await screen.findByText("WordPress.com conectado: tocá Actualizar.")).toBeInTheDocument();
      expect(screen.getByRole("link", { name: "Métricas" })).toHaveClass("activo");
      cleanup();
    }
  });

  it("/aprobacion/plantillas redirige a /plantillas", async () => {
    abrir(SUPERVISA, "/aprobacion/plantillas");
    expect(await screen.findByRole("heading", { level: 1, name: "Plantillas" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Plantillas" })).toHaveClass("activo");
  });

  it("Aprobación ya no tiene las pestañas Métricas ni Plantillas", async () => {
    abrir(SUPERVISA, "/aprobacion");
    const menu = await screen.findByRole("navigation", { name: "Aprobación" });
    expect(within(menu).getAllByRole("link").map((l) => l.textContent?.trim())).toEqual(["Para aprobar", "Programadas", "Registro", "Papelera", "Clips"]);
  });
});
