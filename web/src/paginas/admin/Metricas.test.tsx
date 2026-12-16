// (8/11, Franco) Pantalla Métricas con la API simulada (contrato: web/maquetas/metricas-contrato.md).
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { instalarApi } from "../../pruebas/apiSimulada";

vi.mock("../../App", () => ({
  useSesion: () => ({ yo: { usuario: "ana", rol: { nombre: "admin", admin: true, aprueba: true, publica: true, etiqueta: "Administrador" } }, cargando: false, setYo: () => {} }),
}));

import Metricas from "./Metricas";
import PaginaGestion from "../gestion/PaginaGestion";
import RedirigeMetricas from "./RedirigeMetricas";

const ahora = new Date().toISOString();
const G0 = { publicada: 0, programada: 0, en_aprobacion: 0, borrador: 0, prueba: 0, no_salio: 0 };
const CAMPANAS = {
  periodo: { tipo: "dias", dias: 90, desde: "2026-08-10", hasta: null, texto: "últimos 90 días" },
  campanas: [
    {
      id: "c1", nombre: "Lo común nos convoca", emoji: "🤝", color: "#3a6b35", dueno: "pato", creado: ahora, piezas_total: 3,
      // (15/12, Beto) la campaña como objeto: objetivo, fechas y el agregado de sus piezas contra las sueltas
      objetivo: "Que la gente comparta lo que la une", inicio: "2026-11-01", fin: "2026-12-31",
      agregado: { piezas: 1, alcance: 120, guardados: 2, compartidos: 1, alcance_promedio: 120, tasa_cabecera: 2.5 },
      comparacion: { piezas: 2, alcance: 600, guardados: 2, compartidos: 2, alcance_promedio: 300, tasa_cabecera: 1 },
      por_canal: { instagram: { ...G0, publicada: 1, programada: 1, borrador: 1 } }, por_estado: { ...G0, publicada: 1, programada: 1, borrador: 1 }, primera: ahora, ultima: ahora,
      piezas: [
        { id: "p1", canal: "instagram", canal_texto: "Instagram", titulo: "Gratitud en casa", estado: "publicada", estado_grupo: "publicada", fecha: "2026-11-05T12:00:00+00:00", ver_url: "https://instagram.com/p/x", formato: "cuadrado", usuario: "pato", modo: "real", metricas: { alcance: 120, me_gusta: 14, tasa_cabecera: 2.5, fuente: "api", capturado: ahora } },
        { id: "p2", canal: "instagram", canal_texto: "Instagram", titulo: "Mañana sale", estado: "pendiente", estado_grupo: "programada", fecha: "2026-11-09T12:00:00+00:00", ver_url: null, formato: "historia", usuario: "pato", modo: "real", metricas: null },
        { id: "p3", canal: "instagram", canal_texto: "Instagram", titulo: "Idea a medias", estado: "borrador", estado_grupo: "borrador", fecha: "2026-11-04T12:00:00+00:00", ver_url: null, formato: null, usuario: "pato", modo: "real", metricas: null },
      ],
    },
    {
      id: "frase_del_dia", nombre: "Frase del día (automática)", emoji: "📅", color: null, dueno: null, creado: null, piezas_total: 1,
      por_canal: { instagram: { ...G0, publicada: 1 } }, por_estado: { ...G0, publicada: 1 }, primera: ahora, ultima: ahora,
      piezas: [{ id: "f1", canal: "instagram", canal_texto: "Instagram", titulo: "Frase de ayer", estado: "publicada", estado_grupo: "publicada", fecha: "2026-11-07T12:00:00+00:00", ver_url: null, formato: "historia", usuario: "frase_del_dia", modo: "real", metricas: null }],
    },
  ],
  sueltas: {
    id: "sueltas", nombre: "Sin campaña", emoji: null, color: null, dueno: null, creado: null, piezas_total: 1, por_canal: { facebook: { ...G0, publicada: 1 } }, por_estado: { ...G0, publicada: 1 }, primera: ahora, ultima: ahora,
    piezas: [{ id: "s1", canal: "facebook", canal_texto: "Facebook", titulo: "Una suelta", estado: "publicada", estado_grupo: "publicada", fecha: "2026-11-06T12:00:00+00:00", ver_url: null, formato: "cuadrado", usuario: "pato", modo: "real", metricas: null }],
  },
  totales: { piezas: 4, ...G0, publicada: 3, programada: 1, borrador: 1, prueba: 2, por_canal: { instagram: 3, facebook: 1 } },
};
const CANALES = {
  actualizado: ahora,
  canales: [
    { clave: "instagram", texto: "Instagram", icono: "instagram", modo: "real", configurado: true, api: "sin_permiso", nota_api: "Falta el permiso instagram_manage_insights", enlace: "https://business.facebook.com/latest/insights/overview", enlace_texto: "Ver en Meta Business Suite", ultima: null, manual: { datos: { alcance: 1500 }, periodo_desde: "2026-10-01", periodo_hasta: "2026-10-31", capturado: ahora, nota: "Del panel", por: "franco" } },
    { clave: "facebook", texto: "Facebook", icono: "facebook", modo: "real", configurado: true, api: "disponible", nota_api: null, enlace: null, enlace_texto: null, ultima: { datos: { alcance: 1200, seguidores: 3400 }, periodo_desde: "2026-10-10", periodo_hasta: "2026-11-08", capturado: ahora, fuente: "api" }, manual: null },
    { clave: "mail", texto: "Mail", icono: "sobre", modo: "real", configurado: true, api: "no_hay", nota_api: "Perfit: los reportes se ven en la plataforma", enlace: "https://app.myperfit.com/", enlace_texto: "Ver en Perfit", ultima: null, manual: null },
  ],
};
const RESUMEN = { ref: "c1", nombre: "Lo común nos convoca", texto: "Le fue **bien** en Instagram.", fuentes: ["Instagram (desde la plataforma, 8/11)"], falto: ["YouTube: sin datos"], comparado_con: "Polarizaciones", modelo: "gpt", capturado: ahora };

const PROYECTOS = {
  proyectos: [
    { id: "pr1", nombre: "Lo común nos convoca", emoji: "🤝", permiso: "dueño", dueno: "pato", padre_id: null, color: null, descripcion: null, creado: ahora, actualizado: ahora },
    { id: "pr2", nombre: "Solo para mirar", emoji: null, permiso: "ver", dueno: "otro", padre_id: null, color: null, descripcion: null, creado: ahora, actualizado: ahora },
  ],
  ubicaciones: {},
};
// (15/12, Beto) la tabla de piezas con atributos y tasa de cabecera
const PIEZAS = {
  periodo: { tipo: "dias", dias: 90, desde: "2026-08-10", hasta: null, texto: "últimos 90 días" },
  tasa_promedio: 1.8,
  piezas: [
    { id: "p1", titulo: "Gratitud en casa", canal: "instagram", canal_texto: "Instagram", fecha: "2026-11-05T12:00:00+00:00", ver_url: "https://instagram.com/p/x", tasa_cabecera: 2.5, visitas_sitio: 7,
      atributos: { plantilla: "sin plantilla", tipo: "posteo", formato: "cuadrado", fondo: "foto", autor: null, tema: null, largo: "más de 20", palabras: 23, hora: 9, campana: "Lo común nos convoca", campana_id: "c1", canal: "instagram" },
      metricas: { alcance: 120, guardados: 2, compartidos: 1, tasa_cabecera: 2.5, fuente: "api", capturado: ahora } },
    { id: "f1", titulo: "Frase de ayer", canal: "instagram", canal_texto: "Instagram", fecha: "2026-11-07T10:00:00+00:00", ver_url: null, tasa_cabecera: 1.1, visitas_sitio: null,
      atributos: { plantilla: "e2e0540d-2208", tipo: "historia", formato: "historia", fondo: "placa", autor: "León XIV", tema: "esperanza", largo: "hasta 10", palabras: 8, hora: 7, campana: "Frase del día (automática)", campana_id: "frase_del_dia", canal: "instagram" },
      metricas: { alcance: 900, guardados: 5, compartidos: 5, tasa_cabecera: 1.1, fuente: "api", capturado: ahora } },
    { id: "s1", titulo: "Una suelta", canal: "facebook", canal_texto: "Facebook", fecha: "2026-11-06T15:00:00+00:00", ver_url: null, tasa_cabecera: null, visitas_sitio: null,
      atributos: { plantilla: "sin plantilla", tipo: "carrusel", formato: "carrusel", fondo: "foto", autor: null, tema: null, largo: "11 a 20", palabras: 15, hora: 12, campana: null, campana_id: "sueltas", canal: "facebook" },
      metricas: null },
  ],
};
const APERTURA = { texto: "Esta semana se movió **Lo común**.", fuentes: ["Instagram (desde la plataforma, 8/11)"], falto: [], capturado: ahora, nuevo: true };

function Lugar() {
  const l = useLocation();
  return <p>{l.pathname + l.search}</p>;
}

function abrir(extra: Record<string, unknown> = {}, ruta = "/metricas") {
  const api = instalarApi({ "GET /admin/metricas/campanas": CAMPANAS, "GET /admin/metricas/canales": CANALES, "GET /admin/metricas/resumen/c1": null, "GET /admin/metricas/asesor/apertura": APERTURA, "GET /admin/metricas/piezas": PIEZAS, "GET /proyectos": PROYECTOS, "GET /admin/resumen": { salud: { estado: "ok" }, costo: null, registro_desde: "" }, ...extra });
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <Routes>
        {/* (16/12, Franco) como en App.tsx: entrada propia de Gestión, con su cabecera */}
        <Route
          path="/metricas"
          element={
            <PaginaGestion titulo="Métricas" subtitulo="Cuánto salió, cuánto llegó cada canal y cómo le fue a cada campaña." ayuda="metricas">
              <Metricas />
            </PaginaGestion>
          }
        />
      </Routes>
    </MemoryRouter>,
  );
  return api;
}

describe("Métricas", () => {
  it("vive en Gestión: /metricas muestra la pantalla con su cabecera (entrada propia desde el 16/12)", async () => {
    abrir();
    expect(await screen.findByRole("article", { name: "Instagram" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Métricas" })).toBeInTheDocument();
  });

  it("/administracion/metricas y /aprobacion/metricas redirigen a /metricas conservando la consulta", async () => {
    for (const vieja of ["/administracion/metricas", "/aprobacion/metricas"]) {
      const { unmount } = render(
        <MemoryRouter initialEntries={[`${vieja}?wordpress=ok`]}>
          <Routes>
            <Route path={vieja} element={<RedirigeMetricas />} />
            <Route path="/metricas" element={<Lugar />} />
          </Routes>
        </MemoryRouter>,
      );
      expect(await screen.findByText("/metricas?wordpress=ok")).toBeInTheDocument();
      unmount();
    }
  });

  it("muestra canales y campañas; sin permiso dice «falta un permiso»", async () => {
    abrir();
    const ig = await screen.findByRole("article", { name: "Instagram" });
    expect(within(ig).getByText("falta un permiso")).toBeInTheDocument();
    expect(within(ig).getByText("Anotado a mano")).toBeInTheDocument();
    expect(within(ig).getByRole("link", { name: /Ver en Meta Business Suite/ })).toHaveAttribute("target", "_blank");
    const fb = screen.getByRole("article", { name: "Facebook" });
    expect(within(fb).getByText("conectado")).toBeInTheDocument();
    expect(within(fb).getByText("3.400")).toBeInTheDocument();
    expect(await screen.findByRole("region", { name: "Lo común nos convoca" })).toBeInTheDocument();
    expect(screen.getAllByText("Gratitud en casa").length).toBeGreaterThan(0);
    expect(screen.getByText(/alcance 120 · me gusta 14 · desde Instagram/)).toBeInTheDocument();
  });

  it("el asesor muestra la apertura al entrar y responde preguntas con el body esperado", async () => {
    const u = userEvent.setup();
    const api = abrir({ "POST /admin/metricas/asesor": { texto: "Conviene **Instagram**.", fuentes: ["Guía de canales"], falto: ["YouTube: sin datos"] } });
    expect(await screen.findByText("Lo común")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "¿Qué campaña rindió mejor?" })).toBeInTheDocument();
    await u.type(screen.getByLabelText("Tu pregunta"), "¿Qué canal conviene?{Enter}");
    expect(await screen.findByText("Instagram", { selector: "strong" })).toBeInTheDocument();
    expect(api.de("POST", "/admin/metricas/asesor")[0].cuerpo).toEqual({ mensajes: [{ rol: "usuario", texto: "¿Qué canal conviene?" }], dias: 90 });
    expect(screen.getByText("Guía de canales")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "¿Qué campaña rindió mejor?" })).not.toBeInTheDocument();
  });

  it("las preguntas sugeridas salen de la apertura cuando las trae (16/12)", async () => {
    abrir({ "GET /admin/metricas/asesor/apertura": { ...APERTURA, sugeridas: ["¿Cómo le fue a Lo común nos convoca?", "¿Las historias rinden más en Facebook o en Instagram?"] } });
    expect(await screen.findByText("Lo común")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "¿Las historias rinden más en Facebook o en Instagram?" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "¿Qué campaña rindió mejor?" })).not.toBeInTheDocument();
    expect(screen.getByText(/Lo escribe una IA a partir de los números/)).toBeInTheDocument();
  });

  it("anotar números manda PUT /admin/metricas/manual y recarga", async () => {
    const u = userEvent.setup();
    const api = abrir({ "PUT /admin/metricas/manual": { id: "m1" } });
    const mail = await screen.findByRole("article", { name: "Mail" });
    await u.click(within(mail).getByRole("button", { name: /Cargar números a mano/ }));
    await u.type(within(mail).getByLabelText("Enviados"), "300");
    await u.type(within(mail).getByLabelText("Aperturas"), "120");
    await u.type(within(mail).getByLabelText("Nota"), "Reporte de Perfit");
    await u.click(within(mail).getByRole("button", { name: "Guardar" }));
    await waitFor(() => expect(api.de("PUT", "/admin/metricas/manual")).toHaveLength(1));
    expect(api.de("PUT", "/admin/metricas/manual")[0].cuerpo).toEqual({ ambito: "canal", ref: "mail", canal: "mail", periodo_desde: null, periodo_hasta: null, datos: { enviados: 300, aperturas: 120 }, nota: "Reporte de Perfit" });
    await waitFor(() => expect(api.de("GET", "/admin/metricas/canales")).toHaveLength(2));
  });

  it("«¿Cómo le fue?» muestra el texto, las fuentes y lo que faltó", async () => {
    const u = userEvent.setup();
    const api = abrir({ "POST /admin/metricas/resumen": RESUMEN });
    await u.click((await screen.findAllByRole("button", { name: "¿Cómo le fue?" }))[0]);
    expect((await screen.findAllByText("bien")).length).toBeGreaterThan(0);
    expect(screen.getByText("¿Cómo le fue a Lo común nos convoca?")).toBeInTheDocument(); // también queda en la conversación del asesor
    expect(screen.getAllByText("De dónde salen los números").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Instagram (desde la plataforma, 8/11)").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Lo que faltó").length).toBeGreaterThan(0);
    expect(screen.getAllByText("YouTube: sin datos").length).toBeGreaterThan(0);
    expect(screen.getByText(/Polarizaciones/)).toBeInTheDocument();
    expect(api.de("POST", "/admin/metricas/resumen")[0].cuerpo).toEqual({ ref: "c1", dias: 90 });
    expect(screen.getByRole("button", { name: "Volver a resumir" })).toBeInTheDocument();
  });

  it("un resumen guardado aparece con su fecha y el botón dice «Volver a resumir»", async () => {
    abrir({ "GET /admin/metricas/resumen/c1": RESUMEN });
    expect(await screen.findByRole("button", { name: "Volver a resumir" })).toBeInTheDocument();
    expect(screen.getByText(/Resumido el/)).toBeInTheDocument();
  });

  it("actualizar muestra el resultado por canal", async () => {
    const u = userEvent.setup();
    abrir({ "POST /admin/metricas/actualizar": { capturado: ahora, instagram: { ok: true, piezas: 4, error: null }, facebook: { ok: false, piezas: 0, error: "Falta el permiso read_insights" }, youtube: { ok: false, piezas: 2, error: "Falta autorizar la lectura de estadísticas de YouTube (correr autorizar_youtube.py de nuevo)" }, sitio: { ok: false, piezas: 0, error: "Falta conectar con WordPress.com (un clic)" }, mail: { ok: true, piezas: 3, error: null } } });
    await u.click(await screen.findByRole("button", { name: /Actualizar desde las plataformas/ }));
    expect(await screen.findByText(/Instagram: 4 piezas leídas/)).toBeInTheDocument();
    expect(screen.getByText(/Facebook: falta un permiso en la conexión/)).toBeInTheDocument();
    expect(screen.getByText(/YouTube: falta un permiso en la conexión/)).toBeInTheDocument();
    expect(screen.getByText(/Mail: 3 piezas leídas/)).toBeInTheDocument();      // (8/11, Franco) Perfit
  });

  it("actualizar dice «cuenta leída» para Google Ads, que no tiene piezas", async () => {
    const u = userEvent.setup();
    const ok = { ok: true, piezas: 0, error: null };
    abrir({ "POST /admin/metricas/actualizar": { capturado: ahora, instagram: ok, facebook: ok, youtube: ok, sitio: ok, mail: ok, google_ads: ok } });
    await u.click(await screen.findByRole("button", { name: /Actualizar desde las plataformas/ }));
    expect(await screen.findByText(/Google Ads: cuenta leída/)).toBeInTheDocument();
  });
  it("las tarjetas de canal: el enlace es el chip, y cargar a mano explica para qué", async () => {
    abrir();
    const mail = await screen.findByRole("article", { name: "Mail" });
    expect(within(mail).getAllByRole("link", { name: /Ver en Perfit/ })).toHaveLength(2); // el chip de arriba y el botón de siempre
    expect(within(mail).queryByText("se mira en la plataforma")).not.toBeInTheDocument();
    expect(within(mail).getByText(/Para lo que la plataforma no nos deja leer solo: copiá acá lo que ves en sus estadísticas, con el período\./)).toBeInTheDocument();
    // (8/11, Franco) conectado: no se ofrece cargar a mano (la plataforma los lee sola)
    const fb = screen.getByRole("article", { name: "Facebook" });
    expect(within(fb).queryByText("¿Preferís cargarlos a mano?")).toBeNull();
    expect(within(fb).queryByRole("button", { name: /Cargar números a mano/ })).toBeNull();
  });

  it("los borradores van plegados aparte y los totales no los cuentan", async () => {
    abrir();
    expect(await screen.findByText("1 borrador")).toBeInTheDocument();
    expect(screen.getByText("Idea a medias")).toBeInTheDocument();
    expect(screen.getByText("Aparte: 2 en prueba, 1 borrador.")).toBeInTheDocument();
    expect(screen.getByText("Piezas hechas").closest(".metrica")).toHaveTextContent("4");
    const c1 = screen.getByRole("region", { name: "Lo común nos convoca" });
    expect(within(c1).queryByText("Borradores")).not.toBeInTheDocument(); // ni columna en la tabla
    expect(screen.getByRole("region", { name: "Frase del día (automática)" })).toBeInTheDocument();
  });

  it("«Mover a campaña» mueve una pieza suelta a un Proyecto y recarga las campañas", async () => {
    const u = userEvent.setup();
    const api = abrir({ "POST /proyectos/pr1/items": { ok: true, ya: false, item: {} } });
    const suelta = await screen.findByRole("region", { name: "Sin campaña" });
    await u.click(within(suelta).getByRole("button", { name: /Mover a campaña/ }));
    const sel = await within(suelta).findByLabelText("Campaña de destino");
    await waitFor(() => expect(within(sel).getByRole("option", { name: "🤝 Lo común nos convoca" })).toBeInTheDocument());
    expect(within(sel).queryByRole("option", { name: "Solo para mirar" })).not.toBeInTheDocument(); // solo las que se pueden editar
    await u.selectOptions(sel, "pr1");
    await u.click(within(suelta).getByRole("button", { name: "Mover" }));
    await waitFor(() => expect(api.de("POST", "/proyectos/pr1/items")).toHaveLength(1));
    expect(api.de("POST", "/proyectos/pr1/items")[0].cuerpo).toEqual({ tipo: "pieza", item_id: "s1", datos: null });
    await waitFor(() => expect(api.de("GET", "/admin/metricas/campanas")).toHaveLength(2));
  });

  it("«Nueva campaña…» crea el Proyecto y mueve la pieza de la Frase del día", async () => {
    const u = userEvent.setup();
    const api = abrir({ "POST /proyectos": { id: "pr9", nombre: "Noviembre" }, "POST /proyectos/pr9/items": { ok: true, ya: false, item: {} } });
    const frase = await screen.findByRole("region", { name: "Frase del día (automática)" });
    await u.click(within(frase).getByRole("button", { name: /Mover a campaña/ }));
    await u.selectOptions(await within(frase).findByLabelText("Campaña de destino"), "__nueva");
    await u.type(within(frase).getByLabelText("Nombre de la campaña nueva"), "Noviembre");
    await u.click(within(frase).getByRole("button", { name: "Mover" }));
    await waitFor(() => expect(api.de("POST", "/proyectos/pr9/items")).toHaveLength(1));
    expect((api.de("POST", "/proyectos")[0].cuerpo as { nombre: string }).nombre).toBe("Noviembre");
    expect(api.de("POST", "/proyectos/pr9/items")[0].cuerpo).toEqual({ tipo: "pieza", item_id: "f1", datos: null });
  });

  it("si no puede mover la pieza, muestra el motivo en castellano", async () => {
    const u = userEvent.setup();
    const api = abrir({ "POST /proyectos/pr1/items": new Response(JSON.stringify({ detail: "Este proyecto lo tenés solo para ver: no podés cambiarlo." }), { status: 403, headers: { "Content-Type": "application/json" } }) });
    const suelta = await screen.findByRole("region", { name: "Sin campaña" });
    await u.click(within(suelta).getByRole("button", { name: /Mover a campaña/ }));
    await u.selectOptions(await within(suelta).findByLabelText("Campaña de destino"), "pr1");
    await u.click(within(suelta).getByRole("button", { name: "Mover" }));
    expect(await within(suelta).findByText(/lo tenés solo para ver/)).toBeInTheDocument();
    expect(api.de("GET", "/admin/metricas/campanas")).toHaveLength(1); // no recargó
  });
});

const SITIO = { clave: "sitio", texto: "Sitio web", icono: "casa", modo: "real", enlace: "https://wordpress.com/stats/day/viviragradecidos.org", enlace_texto: "Ver en WordPress.com", manual: null };
const conSitio = (c: Record<string, unknown>) => ({ "GET /admin/metricas/canales": { ...CANALES, canales: [...CANALES.canales, { ...SITIO, configurado: true, ultima: null, ...c }] } });

describe("Métricas · Sitio web (WordPress.com)", () => {
  it("falta conectar: botón «Conectar con WordPress.com» que navega a la API, sin Desconectar", async () => {
    abrir(conSitio({ api: "pendiente", nota_api: "Falta conectar con WordPress.com (un clic)", conectado: false, conectar_url: "/admin/metricas/wordpress/autorizar" }));
    const sitio = await screen.findByRole("article", { name: "Sitio web" });
    const boton = within(sitio).getByRole("link", { name: /Conectar con WordPress.com/ });
    expect(boton.getAttribute("href")).toMatch(/\/admin\/metricas\/wordpress\/autorizar$/);
    expect(within(sitio).getByText("Falta conectar con WordPress.com (un clic)")).toBeInTheDocument();
    expect(within(sitio).queryByRole("button", { name: "Desconectar" })).not.toBeInTheDocument();
  });

  it("conectado y leído: muestra los números y «Desconectar» pide confirmación y manda DELETE", async () => {
    const u = userEvent.setup();
    const confirmar = vi.spyOn(window, "confirm").mockReturnValue(true);
    const api = abrir({ ...conSitio({ api: "disponible", nota_api: "", conectado: true, conectar_url: "/admin/metricas/wordpress/autorizar", ultima: { datos: { visitas: 2400, visitantes: 900 }, periodo_desde: "2026-10-11", periodo_hasta: "2026-11-08", capturado: ahora, fuente: "api" } }), "DELETE /admin/metricas/wordpress": { ok: true } });
    const sitio = await screen.findByRole("article", { name: "Sitio web" });
    expect(within(sitio).getByText("conectado")).toBeInTheDocument();
    expect(within(sitio).getByText("2.400")).toBeInTheDocument();
    expect(within(sitio).queryByRole("link", { name: /Conectar con WordPress.com/ })).not.toBeInTheDocument();
    await u.click(within(sitio).getByRole("button", { name: "Desconectar" }));
    expect(confirmar).toHaveBeenCalled();
    await waitFor(() => expect(api.de("DELETE", "/admin/metricas/wordpress")).toHaveLength(1));
    expect(await screen.findByText("Sitio desconectado de WordPress.com.")).toBeInTheDocument();
    confirmar.mockRestore();
  });

  it("sin app registrada: solo el enlace a la plataforma, sin botón de conectar", async () => {
    abrir(conSitio({ api: "no_hay", nota_api: "WordPress.com pide autorizar una app propia para leer las estadísticas; por ahora, el enlace.", conectado: false, conectar_url: null }));
    const sitio = await screen.findByRole("article", { name: "Sitio web" });
    expect(within(sitio).queryByRole("link", { name: /Conectar con WordPress.com/ })).not.toBeInTheDocument();
    expect(within(sitio).getAllByRole("link", { name: /Ver en WordPress.com/ }).length).toBeGreaterThan(0);
  });

  it("al volver de WordPress.com avisa y limpia la dirección", async () => {
    abrir({}, "/metricas?wordpress=ok");
    expect(await screen.findByText("WordPress.com conectado: tocá Actualizar.")).toBeInTheDocument();
  });

  it("al volver con error muestra el motivo", async () => {
    abrir({}, "/metricas?wordpress=error&motivo=WordPress.com%20no%20dio%20el%20permiso.");
    expect(await screen.findByText("WordPress.com no dio el permiso.")).toBeInTheDocument();
  });
});

// ---------------- Métricas v3: datos (12/11, Franco) ----------------
const fila = (datos: Record<string, unknown>) => ({ datos, periodo_desde: "2026-10-15", periodo_hasta: "2026-11-12", capturado: ahora, fuente: "api" });
const canal = (clave: string, texto: string, extra: Record<string, unknown>) => ({ clave, texto, icono: clave, modo: "real", configurado: true, api: "disponible", nota_api: "", enlace: null, enlace_texto: null, manual: null, anterior: null, tasas: {}, ...extra });

describe("Métricas v3: tarjetas con números coherentes", () => {
  it("el mail sin campañas muestra la Frase del día y la lista, y avisa que las aperturas no las da Perfit", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("mail", "Mail (Newsletter y Frase del día)", { ultima: fila({ enviados: 0, aperturas: 0, clics: 0, enviados_frase: 18867, envios_frase: 8, lista_contactos: 2241 }), tasas: { aperturas_sobre_enviados: null, clics_sobre_enviados: null } })] } });
    const mail = await screen.findByRole("article", { name: /Mail/ });
    expect(within(mail).getByText("18.867")).toBeInTheDocument();
    expect(within(mail).getByText("Frase del día: envíos (días)")).toBeInTheDocument();
    expect(within(mail).getByText("Frase del día: correos en total")).toBeInTheDocument();
    expect(within(mail).getByText("2.241")).toBeInTheDocument();
    expect(within(mail).getByText("Lista: contactos")).toBeInTheDocument();
    expect(within(mail).getByText("Las aperturas de la Frase del día no las da Perfit por ahora; las campañas sí.")).toBeInTheDocument();
    expect(within(mail).queryByText(/aperturas =/)).toBeNull();               // sin enviados de campañas no hay tasa
    // los ceros de las campañas no tapan a la Frase del día: salen detrás
    const etiquetas = within(mail).getAllByText(/./, { selector: ".metrica-etiqueta" }).map((e) => e.textContent);
    expect(etiquetas.slice(0, 3)).toEqual(["Frase del día: envíos (días)", "Lista: contactos", "Frase del día: correos en total"]);   // (12/11) primero los envíos y la lista
  });

  it("el sitio muestra visitas y visitantes del período con las visitas por día", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("sitio", "Sitio web", { ultima: fila({ visitas: 12352, visitantes: 4100 }), tasas: { visitas_por_dia: 441.143 } })] } });
    const sitio = await screen.findByRole("article", { name: "Sitio web" });
    expect(within(sitio).getByText("12.352")).toBeInTheDocument();
    expect(within(sitio).getByText("4.100")).toBeInTheDocument();
    expect(within(sitio).getByText("441 visitas por día")).toBeInTheDocument();
  });

  it("YouTube muestra los minutos vistos y los suscriptores nuevos", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("youtube", "YouTube", { ultima: fila({ vistas: 3100, minutos_vistos: 9400, seguidores: 1200, seguidores_nuevos: 40, me_gusta: 210 }) })] } });
    const yt = await screen.findByRole("article", { name: "YouTube" });
    expect(within(yt).getByText("Minutos vistos")).toBeInTheDocument();
    expect(within(yt).getByText("9.400")).toBeInTheDocument();
    expect(within(yt).getByText("Suscriptores nuevos")).toBeInTheDocument();
    expect(within(yt).getByText("40")).toBeInTheDocument();
  });

  it("cada número lleva su variación contra el período anterior (flecha y color) y la tasa va en chico", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("instagram", "Instagram", {
      ultima: fila({ alcance: 3360, seguidores: 10100, vistas: 500 }),
      anterior: { datos: { alcance: 3000, seguidores: 9999, me_gusta: 4 }, periodo_desde: "2026-09-17", periodo_hasta: "2026-10-15", capturado: ahora },
      tasas: { alcance_sobre_seguidores: 0.333, interacciones_sobre_alcance: null } })] } });
    const ig = await screen.findByRole("article", { name: "Instagram" });
    expect(within(ig).getByText("Últimos 28 días (15/10 al 12/11) · vs. los 28 anteriores")).toBeInTheDocument();
    expect(within(ig).getByText("↑ +12 %")).toHaveClass("sube"); // alcance: porcentaje
    expect(within(ig).getByText("↑ +101")).toHaveClass("sube"); // seguidores: cantidad
    expect(within(ig).getByText("sin comparación todavía")).toHaveClass("sin"); // vistas no estaba en el anterior
    expect(within(ig).getByText("alcance = 33,3 % de los seguidores")).toBeInTheDocument();
  });

  it("baja en rojo, igual en gris", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("sitio", "Sitio web", {
      ultima: fila({ visitas: 800, visitantes: 400 }), anterior: { datos: { visitas: 1000, visitantes: 400 }, periodo_desde: "2026-09-17", periodo_hasta: "2026-10-15", capturado: ahora } })] } });
    const sitio = await screen.findByRole("article", { name: "Sitio web" });
    expect(within(sitio).getByText("↓ -20 %")).toHaveClass("baja");
    expect(within(sitio).getByText("= igual que antes")).toHaveClass("igual");
  });

  it("sin período anterior no hay línea de comparación", async () => {
    abrir();
    const fb = await screen.findByRole("article", { name: "Facebook" });
    expect(within(fb).queryByText(/vs\. los \d+ anteriores/)).toBeNull();
    expect(within(fb).getAllByText("sin comparación todavía").length).toBeGreaterThan(0);
  });
});

describe("Métricas v3: estados y campañas", () => {
  const G = { ...G0, saliendo: 0, cancelada: 0 };
  const pieza = (id: string, estado: string, grupo: string, titulo: string) => ({ id, canal: "mail", canal_texto: "Mail", titulo, estado, estado_grupo: grupo, fecha: "2026-11-10T12:00:00+00:00", ver_url: null, formato: null, usuario: "frase_del_dia", modo: "real", metricas: null });
  const camp = (id: string, nombre: string, por: Record<string, number>, piezas: ReturnType<typeof pieza>[], extra: Record<string, unknown> = {}) => ({
    id, nombre, emoji: null, color: null, dueno: null, creado: null, descripcion: null, piezas_total: piezas.length, por_canal: { mail: { ...G, ...por } }, por_estado: { ...G, ...por }, primera: ahora, ultima: ahora, piezas, ...extra });

  it("saliendo y cancelada tienen su chip y su columna, con su texto", async () => {
    const f = camp("frase_del_dia", "Frase del día (automática)", { publicada: 3, saliendo: 1, cancelada: 5 },
      [pieza("a", "enviando", "saliendo", "Sale ahora"), pieza("b", "cancelada", "cancelada", "Cancelada por Franco"), pieza("c", "publicada", "publicada", "Ya salió")],
      { descripcion: "La plataforma la arma y la manda sola cada día: historia de Instagram y mail" });
    abrir({ "GET /admin/metricas/campanas": { ...CAMPANAS, campanas: [f], totales: { piezas: 4, ...G, publicada: 3, saliendo: 1, cancelada: 5, por_canal: { mail: 4 } } } });
    const r = await screen.findByRole("region", { name: "Frase del día (automática)" });
    expect(within(r).getByText("1 saliendo")).toBeInTheDocument();
    expect(within(r).getByText("5 canceladas")).toBeInTheDocument();
    expect(within(r).queryByText(/no salieron/)).toBeNull();                       // las canceladas no son «no salió»
    expect(within(r).getByRole("columnheader", { name: "Saliendo" })).toBeInTheDocument();
    expect(within(r).getByRole("columnheader", { name: "Canceladas" })).toBeInTheDocument();
    expect(within(r).getByText("La plataforma la arma y la manda sola cada día: historia de Instagram y mail")).toBeInTheDocument();
    expect(within(r).getByText("saliendo", { selector: ".estado" })).toBeInTheDocument();
  });

  it("una campaña sin nada hecho dice que todavía no salió nada y cuenta lo demás aparte", async () => {
    const v = camp("c9", "Recién empieza", { borrador: 2, cancelada: 1, no_salio: 3 },
      [pieza("d1", "borrador", "borrador", "Idea"), pieza("d2", "cancelada", "cancelada", "Se canceló"), pieza("d3", "error", "no_salio", "Falló")], { usuario: "pato" });
    abrir({ "GET /admin/metricas/campanas": { ...CAMPANAS, campanas: [v] } });
    const r = await screen.findByRole("region", { name: "Recién empieza" });
    expect(within(r).getByText("Todavía no salió nada de esta campaña")).toBeInTheDocument();
    expect(within(r).getByText("2 borradores · 1 cancelada · 3 no salieron")).toBeInTheDocument();
    expect(within(r).queryByRole("table")).toBeNull();
  });
});

// ---------------- Métricas v4: tarjetas que cuentan algo (12/11, Franco) ----------------
const dia = (n: number) => new Date(Date.UTC(2026, 10, 12 - n)).toISOString().slice(0, 10);
const serie = (canal: string, valores: number[], clave = "alcance") => ({ canal, dias: 28, puntos: valores.map((v, i) => ({ dia: dia(valores.length - 1 - i), datos: { [clave]: v } })) });
const piezaC = (id: string, titulo: string, extra: Record<string, unknown> = {}) => ({ id, titulo, formato: "cuadrado", fecha: "2026-11-10T12:00:00+00:00", campana: null, ver_url: null, metricas: null, ...extra });

describe("Métricas v4: la tarjeta cuenta algo", () => {
  it("tarjeta completa: período, variación, tendencia, lo último que salió y la mejor pieza", async () => {
    const mejor = piezaC("p1", "Gratitud en casa", { ver_url: "https://instagram.com/p/x", campana: "Lo común nos convoca", metricas: { alcance: 955, vistas: 1173, fuente: "api" } });
    const api = abrir({
      "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("instagram", "Instagram", {
        ultima: fila({ alcance: 3360, vistas: 17195, seguidores: 10100 }),
        anterior: { datos: { alcance: 3000, vistas: 17195, seguidores: 10000 }, periodo_desde: "2026-09-17", periodo_hasta: "2026-10-15", capturado: ahora },
        ultimas_piezas: [mejor, piezaC("p2", "Sin números aún"), piezaC("p3", "Otra", { formato: null, metricas: { alcance: 40, fuente: "api" } })], mejor_pieza: mejor })] },
      "GET /admin/metricas/serie": serie("instagram", [100, 120, 110, 150, 160, 155, 170, 180]),
    });
    const ig = await screen.findByRole("article", { name: "Instagram" });
    expect(within(ig).getByText("Últimos 28 días (15/10 al 12/11) · vs. los 28 anteriores")).toBeInTheDocument();
    expect(within(ig).getByText("17.195")).toBeInTheDocument();
    expect(within(ig).getByText("= igual que antes")).toBeInTheDocument();
    // la tendencia: 8 puntos (7 o más) → ya no dice «desde que empezamos a medir»
    await waitFor(() => expect(within(ig).getByRole("img", { name: /Tendencia: alcance/ })).toBeInTheDocument());
    expect(api.de("GET", "/admin/metricas/serie")[0].consulta.get("canal")).toBe("instagram");
    expect(within(ig).queryByText("tendencia desde que empezamos a medir")).toBeNull();
    expect(within(ig).getByText(/alcance: total de 28 días, medido cada día/)).toBeInTheDocument();
    // lo último y la mejor
    expect(within(ig).getByText("Lo último que salió")).toBeInTheDocument();
    expect(within(ig).getAllByRole("link", { name: "Gratitud en casa" })).toHaveLength(2); // en «lo último» y en «la mejor»
    expect(within(ig).getAllByText("alcance 955 · vistas 1.173")).toHaveLength(2);
    expect(within(ig).getByText("sin números todavía")).toBeInTheDocument();
    expect(within(ig).getByText("La que mejor anduvo")).toBeInTheDocument();
    expect(within(ig).getAllByText(/Lo común nos convoca/).length).toBeGreaterThan(0);
  });

  it("sin anterior: «sin comparación todavía» y el subtítulo no habla de comparar", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("facebook", "Facebook", { ultima: fila({ alcance: 1200, seguidores: 3400 }) })] } });
    const fb = await screen.findByRole("article", { name: "Facebook" });
    expect(within(fb).getByText("Últimos 28 días (15/10 al 12/11)")).toBeInTheDocument();
    expect(within(fb).getAllByText("sin comparación todavía")).toHaveLength(2);
    expect(within(fb).queryByText("Lo último que salió")).toBeNull();
    expect(within(fb).queryByText("La que mejor anduvo")).toBeNull();
  });

  it("con menos de 7 puntos la tendencia dice «desde que empezamos a medir»", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("youtube", "YouTube", { ultima: fila({ vistas: 3100 }) })] }, "GET /admin/metricas/serie": serie("youtube", [100, 150, 140], "vistas") });
    const yt = await screen.findByRole("article", { name: "YouTube" });
    expect(await within(yt).findByText("tendencia desde que empezamos a medir")).toBeInTheDocument();
    const linea = within(yt).getByRole("img", { name: /Tendencia: vistas/ });
    expect(linea.querySelectorAll("title")).toHaveLength(3); // un <title> por punto
    expect(linea.querySelector("title")?.textContent).toMatch(/^10\/11: 100 vistas/);
  });

  it("un solo punto no es una tendencia", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("youtube", "YouTube", { ultima: fila({ vistas: 3100 }) })] }, "GET /admin/metricas/serie": serie("youtube", [100], "vistas") });
    const yt = await screen.findByRole("article", { name: "YouTube" });
    expect(await within(yt).findByText(/Un solo día medido por ahora/)).toBeInTheDocument();
    expect(within(yt).queryByRole("img")).toBeNull();
  });

  it("si la serie falla, la tarjeta sale igual", async () => {
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("youtube", "YouTube", { ultima: fila({ vistas: 3100 }) })] } }); // la serie no está simulada: 404
    const yt = await screen.findByRole("article", { name: "YouTube" });
    expect(within(yt).getByText("3.100")).toBeInTheDocument();
    expect(within(yt).queryByText(/tendencia/)).toBeNull();
  });

  it("mail: la Frase del día lleva la tendencia de los mails enviados y sus piezas muestran los enviados", async () => {
    const f = piezaC("f1", "Frase de hoy", { formato: null, campana: "Frase del día (automática)", metricas: { enviados: 2100, fuente: "api" } });
    const n = piezaC("n1", "Newsletter de noviembre", { formato: "newsletter" });
    const api = abrir({
      "GET /admin/metricas/canales": { actualizado: ahora, canales: [canal("mail", "Mail (Newsletter y Frase del día)", { ultima: fila({ enviados: 0, enviados_frase: 18867, lista_contactos: 2241 }), ultimas_piezas: [f, n] })] },
      "GET /admin/metricas/serie": serie("mail", [17000, 18000, 18867], "enviados_frase"),
    });
    const mail = await screen.findByRole("article", { name: /Mail/ });
    expect(await within(mail).findByRole("img", { name: /Tendencia: Frase del día: correos en total/ })).toBeInTheDocument();
    expect(api.de("GET", "/admin/metricas/serie")[0].consulta.get("canal")).toBe("mail");
    expect(within(mail).getByText("enviados 2.100")).toBeInTheDocument();
    expect(within(mail).getByText("sin números todavía")).toBeInTheDocument();
    expect(within(mail).getByText(/Frase del día \(automática\)/)).toBeInTheDocument();
    expect(within(mail).queryByText("La que mejor anduvo")).toBeNull();
  });
});

// (14/12, weekly: Beto) la tablita de piezas por tipo en cada tarjeta, con el período del selector
describe("Métricas: piezas por tipo en cada canal", () => {
  const tipos = (xs: [string, string, number][]) => xs.map(([tipo, texto, cantidad]) => ({ tipo, texto, cantidad }));
  it("muestra cuántas salieron por tipo con los ceros, y el período que se eligió abajo", async () => {
    const u = userEvent.setup();
    const api = abrir({
      "GET /admin/metricas/canales": (_c: unknown, url: URL) => ({
        actualizado: ahora,
        periodo: { tipo: "dias", dias: Number(url.searchParams.get("dias") ?? 28), desde: "2026-11-16T00:00:00Z", hasta: null, texto: `últimos ${url.searchParams.get("dias") ?? 28} días` },
        canales: [
          canal("instagram", "Instagram", { ultima: fila({ alcance: 3360, vistas: 17195 }), piezas_por_tipo: tipos([["historia", "historias", 43], ["posteo", "posteos", 2], ["carrusel", "carruseles", 6], ["reel", "reels", 0]]) }),
          canal("mail", "Mail (Newsletter y Frase del día)", { piezas_por_tipo: tipos([["frase", "mails de la Frase del día", 42], ["newsletter", "newsletters", 0]]) }),
          canal("youtube", "YouTube", { piezas_por_tipo: tipos([["video", "videos", 0]]) }),
        ],
      }),
    });
    // (16/12, Franco) una sola tabla «Qué salió» para todos los canales, en vez de una tablita adentro de cada tarjeta
    const salio = await screen.findByRole("region", { name: "Qué salió" });
    expect(within(salio).getByRole("heading", { name: /Qué salió · últimos 90 días · 93 piezas/ })).toBeInTheDocument(); // el período de la pantalla arranca en 90 días
    const tabla = within(salio).getByRole("table", { name: "Qué salió por canal y tipo" });
    const filas = within(tabla).getAllByRole("row").map((r) => r.textContent);
    expect(filas).toEqual(["Instagram5143 historias2 posteos6 carruseles0 reels", "Mail (Newsletter y Frase del día)4242 mails de la Frase del día0 newsletters", "YouTube0nada en este período"]);
    expect(within(screen.getByRole("article", { name: "Instagram" })).queryByText(/Qué salió/)).toBeNull();
    // la primera lectura va con dias=90; al tocar «7 días» se vuelven a pedir las tarjetas con dias=7 y el título lo dice
    expect(api.de("GET", "/admin/metricas/canales")[0].consulta.get("dias")).toBe("90");
    await u.click(screen.getByRole("button", { name: "7 días" }));
    await waitFor(() => expect(within(screen.getByRole("region", { name: "Qué salió" })).getByRole("heading", { name: /Qué salió · últimos 7 días/ })).toBeInTheDocument());
    const llamadas = api.de("GET", "/admin/metricas/canales");
    expect(llamadas[llamadas.length - 1].consulta.get("dias")).toBe("7");
  });

  it("sin la tablita (API vieja) la pantalla sale igual, sin «Qué salió»", async () => {
    abrir();
    await screen.findByRole("article", { name: "Facebook" });
    expect(screen.queryByRole("region", { name: "Qué salió" })).toBeNull();
  });
});

describe("Métricas v4: números en las piezas de las campañas", () => {
  const pz = (i: number, extra: Record<string, unknown> = {}) => ({ id: `q${i}`, canal: "instagram", canal_texto: "Instagram", titulo: `Pieza número ${i}`, estado: "publicada", estado_grupo: "publicada", fecha: "2026-11-10T12:00:00+00:00", ver_url: null, formato: null, usuario: "pato", modo: "real", metricas: null, ...extra });

  it("las primeras 5 se ven sin abrir nada con sus números; el resto va plegado", async () => {
    const piezas = [pz(1, { metricas: { alcance: 955, vistas: 1173, me_gusta: 3, fuente: "api", capturado: ahora } }), pz(2, { canal: "mail", canal_texto: "Mail", metricas: { enviados: 2100, fuente: "api", capturado: ahora } }), pz(3), pz(4), pz(5), pz(6), pz(7)];
    const G = { ...G0, saliendo: 0, cancelada: 0 };
    const camp = { id: "c7", nombre: "Muchas piezas", emoji: null, color: null, dueno: null, creado: null, descripcion: null, piezas_total: 7, por_canal: { instagram: { ...G, publicada: 7 } }, por_estado: { ...G, publicada: 7 }, primera: ahora, ultima: ahora, piezas };
    abrir({ "GET /admin/metricas/campanas": { ...CAMPANAS, campanas: [camp] } });
    const r = await screen.findByRole("region", { name: "Muchas piezas" });
    // (16/12, Franco) la campaña arranca plegada: se abre con «Ver piezas»
    expect(within(r).getByText("Pieza número 1")).not.toBeVisible();
    await userEvent.setup().click(within(r).getByText("Ver piezas (7)"));
    expect(within(r).getByText("Pieza número 1")).toBeVisible();
    expect(within(r).getByText("alcance 955 · vistas 1.173")).toBeInTheDocument(); // al lado del título
    expect(within(r).getByText("enviados 2.100")).toBeInTheDocument();
    expect(within(r).getByText("Pieza número 5")).toBeVisible();
    const resto = within(r).getByText("Ver las 2 restantes");
    expect(resto.closest("details")).not.toHaveAttribute("open");
    await userEvent.setup().click(resto);
    expect(within(r).getByText("Pieza número 7")).toBeVisible();
  });

  // ---------------- (15/12, documento de Beto) tasa de cabecera, tabla de piezas y la campaña como objeto ----------------
  it("la tasa de cabecera va antes que el alcance en cada pieza y en la tarjeta del canal", async () => {
    const canales = { ...CANALES, canales: CANALES.canales.map((c) => (c.clave === "facebook" ? { ...c, tasas: { alcance_sobre_seguidores: 0.35, interacciones_sobre_alcance: 0.1, cabecera_por_100_alcance: 1.8 } } : c)) };
    abrir({ "GET /admin/metricas/canales": canales });
    const fb = await screen.findByRole("article", { name: "Facebook" });
    expect(within(fb).getByText("1,8")).toBeInTheDocument();
    expect(within(fb).getByText("guardan o comparten por cada 100 que la ven")).toBeInTheDocument();
    expect(await screen.findByText(/2,5 por 100 guardan o comparten · alcance 120 · me gusta 14 · desde Instagram/)).toBeInTheDocument();
  });

  // ---------------- (16/12, Franco) Google Ads: la cuenta de Ad Grants como un canal más ----------------
  it("Google Ads muestra el CTR como cabecera, impresiones y clics, y avisa si no llega al 5 % de Ad Grants", async () => {
    const ads = canal("google_ads", "Google Ads", {
      icono: "megafono", modo: "lectura",
      ultima: fila({ impresiones: 12000, clics: 384, conversiones: 5, costo_usd: 0, ad_grants: { ctr_7d: 0.041, ctr_28d: 0.032, cumple_5: false },
        // (16/12, Franco) el crédito mensual de Ad Grants, con los números reales del 16/12
        credito_mes: { usado_usd: 2174, tope_usd: 10000, clics: 5100, dia: 16, dias_mes: 31, proyeccion_usd: 4212 },
        meses: [{ mes: "2026-06", costo_usd: 8071 }, { mes: "2026-07", costo_usd: 8100 }, { mes: "2026-08", costo_usd: 6130 }, { mes: "2026-09", costo_usd: 7211 },
          { mes: "2026-10", costo_usd: 5848 }, { mes: "2026-11", costo_usd: 4843 }, { mes: "2026-12", costo_usd: 2174 }] }),
      tasas: { ctr: 0.032, ctr_7d: 0.041, conversiones_sobre_clics: 0.013, credito_usado: 0.2174 },
    });
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [ads] } });
    const g = await screen.findByRole("article", { name: "Google Ads" });
    expect(within(g).getByText("3,2 %")).toBeInTheDocument();
    expect(within(g).getByText("de CTR: clics por cada 100 impresiones")).toBeInTheDocument();
    expect(within(g).getByText("12.000")).toBeInTheDocument();
    expect(within(g).getByText("impresiones")).toBeInTheDocument();
    expect(within(g).getByText("384")).toBeInTheDocument();
    // (16/12, Franco) la advertencia se explica sola: el número, lo que pide Google, qué pasa y qué lo mueve
    expect(within(g).getByText("CTR de 3,2 % en 28 días. Google Ad Grants pide 5 % por mes.")).toBeInTheDocument();
    expect(within(g).getByText(/dos meses seguidos por debajo de 5 % y la cuenta se desactiva/)).toBeInTheDocument();
    // el riesgo se ve: el CTR de 7 días con flecha y si mejora o empeora contra los 28 días, y la barra hasta el 5 %
    expect(within(g).getByText(/últimos 7 días: 4,1 %, mejorando/)).toBeInTheDocument();
    expect(within(g).getByRole("img", { name: "CTR 3,2 % sobre un mínimo de 5 %" })).toBeInTheDocument();
    expect(within(g).getByText("conversiones = 1,3 % de los clics")).toBeInTheDocument();
    // (16/12, Franco) el crédito de Ad Grants: usado contra el tope, la proyección a fin de mes y los meses anteriores sin el actual
    expect(within(g).getByText("Crédito de Google Ad Grants este mes")).toBeInTheDocument();
    expect(within(g).getByText("2.174 de 10.000 USD")).toBeInTheDocument();
    expect(within(g).getByText(/22 %/)).toBeInTheDocument();
    expect(within(g).getByText(/termina en 4.212 USD/)).toBeInTheDocument();
    expect(within(g).getByText(/nov 4.843/)).toBeInTheDocument();
    expect(within(g).getByText(/jun 8.071/)).toBeInTheDocument();
    expect(within(g).queryByText(/dic 2.174/)).toBeNull();
    // «Qué salió» no lo lista: no publica piezas
    expect(screen.queryByRole("table", { name: "Qué salió por canal y tipo" })).toBeNull();
  });

  it("Google Ads con el CTR arriba del 5 % no muestra el aviso; sin credenciales dice que se mira en la plataforma", async () => {
    const bien = canal("google_ads", "Google Ads", { ultima: fila({ impresiones: 9000, clics: 540, ad_grants: { ctr_7d: 0.06, ctr_28d: 0.06, cumple_5: true } }), tasas: { ctr: 0.06, ctr_7d: 0.06, conversiones_sobre_clics: null } });
    const sin = { ...canal("google_ads", "Google Ads", { ultima: null, api: "no_hay", nota_api: "No hay conexión con Google Ads configurada en el servidor; los números se ven en Google Ads.", enlace: "https://ads.google.com/aw/overview", enlace_texto: "Ver en Google Ads" }), clave: "google_ads" };
    abrir({ "GET /admin/metricas/canales": { actualizado: ahora, canales: [bien, { ...sin, texto: "Google Ads (sin conectar)" }] } });
    const g = await screen.findByRole("article", { name: "Google Ads" });
    expect(within(g).getByText("6,0 %")).toBeInTheDocument();
    expect(within(g).queryByText(/Google Ad Grants pide 5 % por mes\./)).toBeNull();
    expect(within(g).getByText(/Cumple el 5 % de CTR por mes que pide Google Ad Grants/)).toBeInTheDocument();
    const s = screen.getByRole("article", { name: "Google Ads (sin conectar)" });
    expect(within(s).getAllByRole("link", { name: /Ver en Google Ads/ }).length).toBeGreaterThan(0);
    expect(within(s).getByText(/No hay conexión con Google Ads configurada/)).toBeInTheDocument();
  });

  it("la campaña muestra el objetivo arriba, sus fechas y el agregado comparado con las piezas sin campaña", async () => {
    abrir();
    const c = await screen.findByRole("region", { name: "Lo común nos convoca" });
    const objetivo = within(c).getByText("Que la gente comparta lo que la une");
    expect(objetivo).toBeInTheDocument();
    expect(within(c).getByText("Objetivo")).toBeInTheDocument();
    expect(within(c).getByText(/Del 01\/11 al 31\/12/)).toBeInTheDocument();
    expect(within(c).getByText(/2,5 por 100 · alcance promedio 120/)).toBeInTheDocument();
    expect(within(c).getByText(/publicadas sin campaña en el mismo período: 1,0 por 100 · alcance promedio 300 \(2 con números\)/)).toBeInTheDocument();
    // el objetivo aparece antes que los chips de estado
    const chips = within(c).getByText(/1 publicadas/);
    expect(objetivo.compareDocumentPosition(chips) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // la Frase del día automática no tiene objetivo
    const f = screen.getByRole("region", { name: "Frase del día (automática)" });
    expect(within(f).queryByText("Objetivo")).not.toBeInTheDocument();
  });

  it("la tabla de piezas trae la tasa y los atributos como columnas y se ordena al tocar el encabezado", async () => {
    const u = userEvent.setup();
    const api = abrir();
    // (16/12, Franco) la tabla va plegada al final y sin la Frase del día automática hasta que se pide
    const seccion = await screen.findByRole("region", { name: "Piezas una por una" });
    expect(within(seccion).getByText("Piezas una por una (3)").closest("details")).not.toHaveAttribute("open");
    await u.click(within(seccion).getByText("Piezas una por una (3)"));
    let tabla = within(seccion).getByRole("table", { name: "Piezas publicadas con su tasa y sus atributos" });
    expect(api.de("GET", "/admin/metricas/piezas")[0].consulta.get("dias")).toBe("90");
    const filas = () => within(tabla).getAllByRole("row").slice(1).map((r) => within(r).getAllByRole("cell")[1].textContent);
    expect(filas()).toEqual(["Una suelta", "Gratitud en casa"]); // sin la Frase del día
    expect(within(seccion).getByText(/2 piezas de 3/)).toBeInTheDocument();
    await u.click(within(seccion).getByLabelText("Mostrar la Frase del día automática (1)"));
    tabla = within(seccion).getByRole("table", { name: "Piezas publicadas con su tasa y sus atributos" });
    expect(filas()).toEqual(["Frase de ayer", "Una suelta", "Gratitud en casa"]); // por fecha, la más nueva primero
    const fila = within(tabla).getAllByRole("row")[3];
    const celdas = within(fila).getAllByRole("cell").map((c) => c.textContent);
    expect(celdas).toEqual(["05/11", "Gratitud en casa", "Instagram", "2,5", "120", "2", "1", "7", "posteo", "cuadrado", "foto", "sin plantilla", "Lo común nos convoca", "", "", "más de 20", "09 h"]);
    expect(within(fila).getByRole("link", { name: "Gratitud en casa" })).toHaveAttribute("href", "https://instagram.com/p/x");
    expect(within(within(tabla).getAllByRole("row")[1]).getAllByRole("cell").map((c) => c.textContent)).toContain("placa");
    expect(within(within(tabla).getAllByRole("row")[2]).getAllByRole("cell").map((c) => c.textContent)).toContain("sin campaña");
    await u.click(within(tabla).getByRole("button", { name: "Tasa por 100" }));
    expect(filas()).toEqual(["Gratitud en casa", "Frase de ayer", "Una suelta"]); // mayor tasa primero; sin tasa al final
    await u.click(within(tabla).getByRole("button", { name: /Tasa por 100/ }));
    expect(filas()).toEqual(["Frase de ayer", "Gratitud en casa", "Una suelta"]); // invertido; lo vacío sigue al final
    await u.click(within(tabla).getByRole("button", { name: "Campaña" }));
    expect(filas()[0]).toBe("Frase de ayer");
    expect(screen.getByText(/3 piezas · tasa promedio 1,8 por 100/)).toBeInTheDocument();
    // el período de la tabla sigue al selector
    await u.click(screen.getByRole("button", { name: "28 días" }));
    await waitFor(() => {
      const pedidos = api.de("GET", "/admin/metricas/piezas");
      expect(pedidos[pedidos.length - 1].consulta.get("dias")).toBe("28");
    });
  });

  it("sin piezas publicadas la tabla lo dice", async () => {
    abrir({ "GET /admin/metricas/piezas": { ...PIEZAS, piezas: [], tasa_promedio: null } });
    expect(await screen.findByText("No hay piezas publicadas en este período.")).toBeInTheDocument();
  });

  it("los filtros de canal y formato acotan la tabla (16/12)", async () => {
    const u = userEvent.setup();
    abrir();
    const seccion = await screen.findByRole("region", { name: "Piezas una por una" });
    await u.click(within(seccion).getByText("Piezas una por una (3)"));
    await u.selectOptions(within(seccion).getByLabelText("Canal"), "facebook");
    const filas = () => within(within(seccion).getByRole("table", { name: "Piezas publicadas con su tasa y sus atributos" })).getAllByRole("row").slice(1).map((r) => within(r).getAllByRole("cell")[1].textContent);
    expect(filas()).toEqual(["Una suelta"]);
    await u.selectOptions(within(seccion).getByLabelText("Formato"), "cuadrado");
    expect(within(seccion).getByText(/Ninguna pieza con esos filtros/)).toBeInTheDocument();
  });

  it("la barra de arriba tiene el período, las anclas y la última lectura (16/12)", async () => {
    abrir();
    const barra = await screen.findByRole("group", { name: "Período" });
    expect(within(barra).getByRole("button", { name: "90 días" })).toHaveAttribute("aria-pressed", "true");
    const anclas = screen.getByRole("navigation", { name: "Partes de la pantalla" });
    expect(within(anclas).getAllByRole("link").map((a) => a.getAttribute("href"))).toEqual(["#resumen", "#que-salio", "#como-llego", "#campanas", "#piezas"]);
    expect(screen.getByText(/Última lectura/)).toBeInTheDocument();
  });
});
