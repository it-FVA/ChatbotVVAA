// (2/12, Franco) «Cómo responde el asistente»: el engranaje a la izquierda del cuadro abre el modal con las diez preferencias del chat,
// en cada opción se ve el valor predeterminado, las fuentes «a pedido» arrancan cerradas y el interruptor viejo «Solo Br. David»
// (localStorage) migra a la API una sola vez.
// (3/12, Franco) El modal no guarda en cada cambio: los controles tocan un borrador y «Guardar» hace un solo PUT con lo que difiere.
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../componentes/Toasts";
import { ProyectosProvider } from "../componentes/proyectos/ProyectosContexto";
import { instalarApi, type Manejador } from "../pruebas/apiSimulada";
import type { Preferencias } from "../apiChat";
import Chat from "./Chat";

// El mismo objeto en cada llamada: ProyectosProvider recarga cuando cambia `yo`, y uno nuevo por render lo haría recargar sin parar.
vi.mock("../App", () => {
  const yo = {
    usuario: "ana",
    origen: "prueba",
    idioma: "es",
    rol: { nombre: "editor", aprueba: false, publica: false, admin: false, etiqueta: "Editor" },
    nombre: "Ana",
    email: "ana@ejemplo.org",
    en_tabla: true,
    tiene_clave: true,
    debe_cambiar_clave: false,
    canales: [{ clave: "facebook", nombre: "Facebook", texto: "Facebook", detalle: "Posteo en Facebook", icono: "megafono", en_disenar: true, formato: "cuadrado", requiere_titulo: false, acepta_aprobacion: true }],
  };
  const sesion = { yo, cargando: false, setYo: () => {} };
  return { useSesion: () => sesion };
});

const DEFECTO: Preferencias = { solo_david: false, autores: [], citas: "textuales", idioma_citas: "original", canal_defecto: "", largo: "normal", fuentes: "siempre", pregunta_final: false, hashtags: "proponer", modo_campana: false };
const OPCIONES = {
  autores: [
    { nombre: "Francisco", fragmentos: 120 },
    { nombre: "Benedicto XVI", fragmentos: 45 },
    { nombre: "León XIV", etiqueta: "Papa León XIV", fragmentos: 12 },
  ],
  canales: ["facebook", "instagram"],
  idiomas_citas: ["original", "es", "en", "de"],
  largos: ["corto", "normal", "largo"],
  citas: ["textuales", "adaptadas"],
  fuentes: ["siempre", "a_pedido"],
  hashtags: ["proponer", "nunca"],
  explicaciones: { largo: "Cuánto se extiende cada respuesta (texto de la API)." },
};

const TARJETA = { tag: "Charla", titulo: "La gratitud", texto: "Agradecer cambia la mirada.", autor: "Br. David", fuente: "youtube", url: "https://youtu.be/x", doc: "x", inicio_ms: 1000, fin_ms: 9000, pagina: null, ir: "https://youtu.be/x?t=1", citada: true, traduccion: null, recortes: { horizontal: null, vertical: null } };

/** La API simulada: el PUT mezcla el parcial con lo guardado y devuelve lo mismo que el GET. */
function api(prefs: Partial<Preferencias> = {}, extra: Record<string, Manejador> = {}) {
  let actuales: Preferencias = { ...DEFECTO, ...prefs };
  return instalarApi({
    "GET /proyectos": { proyectos: [], ubicaciones: {} },
    "GET /conversaciones": [],
    "GET /chat/preferencias": () => ({ preferencias: actuales, opciones: OPCIONES }),
    "PUT /chat/preferencias": (cuerpo: unknown) => {
      actuales = { ...actuales, ...(cuerpo as Partial<Preferencias>) };
      return { preferencias: actuales, opciones: OPCIONES };
    },
    ...extra,
  });
}

function montar(ruta = "/chat") {
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <ToastProvider>
        <ProyectosProvider>
          <Routes>
            <Route path="/chat" element={<Chat />} />
            <Route path="/chat/:id" element={<Chat />} />
          </Routes>
        </ProyectosProvider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

const engranaje = () => screen.findByRole("button", { name: /Cómo responde el asistente/ });

beforeEach(() => {
  vi.stubGlobal("ResizeObserver", class { observe() {} unobserve() {} disconnect() {} });
  vi.stubGlobal("matchMedia", (q: string) => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {}, onchange: null, dispatchEvent: () => false }));
  localStorage.clear();
});

describe("Cómo responde el asistente (preferencias del chat)", () => {
  it("el engranaje abre el modal con las diez opciones y los valores que vinieron de la API", async () => {
    const llamadas = api({ largo: "largo", solo_david: true });
    montar();
    expect(screen.queryByRole("switch", { name: /Solo Br. David/ })).toBeNull(); // el interruptor viejo ya no está en la caja
    await waitFor(() => expect(llamadas.de("GET", "/chat/preferencias")).toHaveLength(1));
    await userEvent.click(await engranaje());

    const modal = screen.getByRole("dialog", { name: "Cómo responde el asistente" });
    expect(within(modal).getByText("Esto vale para todos tus chats. Los cambios se aplican al tocar Guardar.")).toBeInTheDocument();
    for (const nombre of ["Solo Br. David, sin los popes", "Qué popes entran", "Las citas", "Idioma de las citas", "Canal para las piezas", "Largo de las respuestas", "Las fuentes", "Pregunta al final", "Hashtags", "Modo campaña"]) {
      expect(within(modal).getByRole("heading", { level: 4, name: nombre })).toBeInTheDocument();
    }
    expect(within(modal).getByRole("switch", { name: "Solo Br. David, sin los popes" })).toHaveAttribute("aria-checked", "true");
    expect(within(modal).getByText("(predeterminado: no)")).toBeInTheDocument();
    expect(within(modal).getByRole("radio", { name: /^Largo$/ })).toBeChecked();
    expect(within(modal).getByText("Cuánto se extiende cada respuesta (texto de la API).")).toBeInTheDocument();
    // los popes con su cantidad de fragmentos, deshabilitados porque está «Solo Br. David»; con etiqueta si la API la manda
    expect(within(modal).getByRole("checkbox", { name: /Francisco · 120 fragmentos/ })).toBeDisabled();
    expect(within(modal).getByRole("checkbox", { name: /Papa León XIV · 12 fragmentos/ })).toBeInTheDocument();
    expect(within(modal).getByRole("checkbox", { name: /^Todos \(predeterminado\)/ })).toBeChecked();
    // el canal con su nombre bonito y «Que me pregunte» como predeterminado
    const canal = within(modal).getByRole("combobox", { name: "Canal para las piezas" });
    expect(within(canal).getByRole("option", { name: "Que me pregunte (predeterminado)" })).toBeInTheDocument();
    expect(within(canal).getByRole("option", { name: "Facebook" })).toBeInTheDocument();
    expect(within(within(modal).getByRole("combobox", { name: "Idioma de las citas" })).getByRole("option", { name: "Como está en el original (predeterminado)" })).toBeInTheDocument();
    // el pie: dos ajustes distintos, Guardar apagado porque no se tocó nada
    expect(within(modal).getByRole("status")).toHaveTextContent("2 ajustes distintos del predeterminado");
    expect(within(modal).getByRole("button", { name: "Guardar" })).toBeDisabled();
    // el engranaje avisa que hay dos ajustes distintos
    expect(await engranaje()).toHaveAccessibleName(/2 ajustes distintos del predeterminado/);
  });

  it("cambiar el largo no guarda nada hasta tocar Guardar; ahí va un solo PUT con el largo y el modal se cierra", async () => {
    const llamadas = api();
    montar();
    await userEvent.click(await engranaje());
    const modal = screen.getByRole("dialog");
    await userEvent.click(screen.getByRole("radio", { name: /^Corto$/ }));
    expect(screen.getByRole("radio", { name: /^Corto$/ })).toBeChecked();
    expect(within(modal).getByRole("status")).toHaveTextContent("Hay cambios sin guardar");
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(0);

    await userEvent.click(within(modal).getByRole("button", { name: "Guardar" }));
    await waitFor(() => expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1));
    expect(llamadas.de("PUT", "/chat/preferencias")[0].cuerpo).toEqual({ largo: "corto" });
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(await engranaje()).toHaveAccessibleName(/1 ajuste distinto del predeterminado/);
    // al reabrir, lo guardado es lo que se ve
    await userEvent.click(await engranaje());
    expect(screen.getByRole("radio", { name: /^Corto$/ })).toBeChecked();
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1);
  });

  it("dos cambios van juntos en un solo PUT", async () => {
    const llamadas = api();
    montar();
    await userEvent.click(await engranaje());
    await userEvent.click(screen.getByRole("radio", { name: /^Corto$/ }));
    await userEvent.click(screen.getByRole("switch", { name: "Pregunta al final" }));
    await userEvent.click(screen.getByRole("button", { name: "Guardar" }));
    await waitFor(() => expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1));
    expect(llamadas.de("PUT", "/chat/preferencias")[0].cuerpo).toEqual({ largo: "corto", pregunta_final: true });
  });

  it("Cancelar con cambios no hace PUT y el engranaje sigue sin contador", async () => {
    const llamadas = api();
    montar();
    await userEvent.click(await engranaje());
    await userEvent.click(screen.getByRole("radio", { name: /^Corto$/ }));
    await userEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(0);
    expect(await engranaje()).toHaveAccessibleName("Cómo responde el asistente");
    // al reabrir, el borrador descartado no quedó
    await userEvent.click(await engranaje());
    expect(screen.getByRole("radio", { name: "Normal (predeterminado)" })).toBeChecked();
  });

  it("si el PUT falla, avisa y el modal queda abierto con el borrador", async () => {
    const llamadas = api({}, { "PUT /chat/preferencias": () => { throw new Error("se cayó"); } });
    montar();
    await userEvent.click(await engranaje());
    await userEvent.click(screen.getByRole("radio", { name: /^Corto$/ }));
    await userEvent.click(screen.getByRole("button", { name: "Guardar" }));
    await waitFor(() => expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1));
    expect(await screen.findByText("No pude guardar los cambios.")).toBeInTheDocument();
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByRole("radio", { name: /^Corto$/ })).toBeChecked();
  });

  it("en cada opción se ve el predeterminado; la que se aparta se nota y su «volver al predeterminado» toca solo el borrador", async () => {
    const llamadas = api({ largo: "largo" });
    montar();
    await userEvent.click(await engranaje());
    const fila = screen.getByRole("region", { name: "Largo de las respuestas" });
    expect(fila).toHaveClass("distinta");
    expect(within(fila).getByRole("radio", { name: "Normal (predeterminado)" })).not.toBeChecked();
    // una fila que está en el predeterminado no se marca ni ofrece volver
    const citas = screen.getByRole("region", { name: "Las citas" });
    expect(citas).not.toHaveClass("distinta");
    expect(within(citas).queryByRole("button", { name: "volver al predeterminado" })).toBeNull();
    expect(within(citas).getByRole("radio", { name: "Textuales, tal como están (predeterminado)" })).toBeChecked();

    await userEvent.click(within(fila).getByRole("button", { name: "volver al predeterminado" }));
    expect(screen.getByRole("region", { name: "Largo de las respuestas" })).not.toHaveClass("distinta");
    expect(within(fila).getByRole("radio", { name: "Normal (predeterminado)" })).toBeChecked();
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(0);
    expect(screen.getByRole("status")).toHaveTextContent("Hay cambios sin guardar");
    // y si se vuelve a marcar lo guardado, ya no hay cambios
    await userEvent.click(within(fila).getByRole("radio", { name: /^Largo$/ }));
    expect(screen.getByRole("status")).toHaveTextContent("1 ajuste distinto del predeterminado");
    expect(screen.getByRole("button", { name: "Guardar" })).toBeDisabled();
  });

  it("«Volver a lo predeterminado» y Guardar mandan los predeterminados de lo que difería", async () => {
    const llamadas = api({ largo: "corto", hashtags: "nunca" });
    montar();
    await userEvent.click(await engranaje());
    await userEvent.click(screen.getByRole("button", { name: "Volver a lo predeterminado" }));
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(0);
    await userEvent.click(screen.getByRole("button", { name: "Guardar" }));
    await waitFor(() => expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1));
    expect(llamadas.de("PUT", "/chat/preferencias")[0].cuerpo).toEqual({ largo: "normal", hashtags: "proponer" });
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(await engranaje()).toHaveAccessibleName("Cómo responde el asistente");
  });

  it("con fuentes «a pedido» las fuentes de un mensaje arrancan cerradas con «Ver fuentes»", async () => {
    api(
      { fuentes: "a_pedido" },
      {
        "GET /conversaciones/c1": { id: "c1", titulo: "Gratitud", mensajes: [{ role: "user", content: "¿Qué dice?" }, { role: "assistant", content: "Dice mucho.", tarjetas: [TARJETA] }] },
        "GET /conversaciones/c1/recortes": [],
      },
    );
    montar("/chat/c1");
    await screen.findByText("Dice mucho.");
    const fuentes = await screen.findByText(/Ver fuentes/);
    await waitFor(() => expect(fuentes.closest("details")).not.toHaveAttribute("open"));
  });

  it("con fuentes «siempre» las fuentes de un mensaje sin pieza arrancan abiertas", async () => {
    api(
      {},
      {
        "GET /conversaciones/c1": { id: "c1", titulo: "Gratitud", mensajes: [{ role: "user", content: "¿Qué dice?" }, { role: "assistant", content: "Dice mucho.", tarjetas: [TARJETA] }] },
        "GET /conversaciones/c1/recortes": [],
      },
    );
    montar("/chat/c1");
    await screen.findByText("Dice mucho.");
    const fuentes = await screen.findByText(/^Fuentes/);
    expect(fuentes.closest("details")).toHaveAttribute("open");
  });

  it("el interruptor viejo de localStorage migra a la API con un solo PUT y se borra", async () => {
    localStorage.setItem("chat.soloDavid", "1");
    const llamadas = api();
    montar();
    await waitFor(() => expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1));
    expect(llamadas.de("PUT", "/chat/preferencias")[0].cuerpo).toEqual({ solo_david: true });
    await waitFor(() => expect(localStorage.getItem("chat.soloDavid")).toBeNull());
    expect(llamadas.de("GET", "/chat/preferencias")).toHaveLength(0); // el PUT ya devuelve todo: no hace falta leer
    await userEvent.click(await engranaje());
    expect(screen.getByRole("switch", { name: "Solo Br. David, sin los popes" })).toHaveAttribute("aria-checked", "true");
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(1);
  });

  it("el modal se cierra con Escape y con la X; con Escape los cambios se descartan sin preguntar", async () => {
    const llamadas = api();
    montar();
    await userEvent.click(await engranaje());
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("radio", { name: /^Corto$/ }));
    await userEvent.keyboard("{Escape}");
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(llamadas.de("PUT", "/chat/preferencias")).toHaveLength(0);
    await userEvent.click(await engranaje());
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Cerrar" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });
});
