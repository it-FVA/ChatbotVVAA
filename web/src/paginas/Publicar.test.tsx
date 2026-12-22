// El flujo de Diseñar con la API simulada: entrar desde el menú «Canales · Diseñar», completar el formulario, pasar al paso 2 y al 3
// y apretar «Ver simulado» (revisión 3/11, 5.3 punto 19).
import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Link, MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ToastProvider } from "../componentes/Toasts";
import { instalarApi } from "../pruebas/apiSimulada";
import type { CanalOpcion, OpcionesPublicar, RespuestaEnvio } from "../tiposPublicar";
import Publicar from "./Publicar";

const RECORTE = { id: "c1", titulo: "Un corte", estado: "listo", url: "https://v/c1.mp4", miniatura: null, formato: "vertical", inicio_ms: 0, fin_ms: 30000, propio: true, subido: false };

function canal(nombre: string, extra: Partial<CanalOpcion> = {}): CanalOpcion {
  return {
    nombre,
    texto_canal: nombre,
    detalle: `Posteo en ${nombre}`,
    modo_real: "simulado",
    modo: "simulado",
    texto: `${nombre}: está en simulado, no sale nada de verdad.`,
    a_aprobar: true,
    acepta_aprobacion: true,
    requiere_titulo: false,
    formato: "cuadrado",
    va_a_la_cola: true,
    configurado: true,
    aviso_sin_fecha: `Se arma como saldría en ${nombre}; no sale nada.`,
    aviso_con_fecha: `Se programa en ${nombre} para {cuando}; no sale nada.`,
    ...extra,
  };
}

const OPCIONES: OpcionesPublicar = {
  canales: { facebook: canal("Facebook"), instagram: canal("Instagram"), wordpress: canal("Blogpost", { requiere_titulo: true, formato: null }) },
  publica: false, // (5/11) nadie publica directo, tampoco el admin
  aprueba: true,
  rol: "admin",
  aprobadores: ["ana"],
  usuario: "ana",
  logos: ["Ninguno"],
  logos_url: {},
  posiciones_logo: ["Abajo a la derecha"],
  tipografias: ["Raleway"],
  tipografia_defecto: "Raleway",
  pesos: ["Normal"], colores: ["blanco", "azul Fundación", "negro"], color_defecto: "blanco", tamanos: ["automático", "chico", "mediano", "grande"], tamano_defecto: "automático",
  posiciones: ["Centro"],
  alineaciones: ["Centro"],
  formatos: { cuadrado: [1080, 1080], vertical: [1080, 1350], retrato: [1080, 1440], historia: [1080, 1920] },
  formato_por_canal: { facebook: "cuadrado", instagram: "cuadrado" },
  firma_defecto: "Vivir Agradecidos",
  zona: "America/Argentina/Buenos_Aires",
};

const FOTO = { id: 7, url: "https://w/amanecer.jpg", miniatura: "https://w/amanecer-m.jpg", titulo: "amanecer-sierras" };

const SIMULADO: RespuestaEnvio = { ok: true, modo: "simulado", simulado: true, encolada: false, imagen_url: null, avisos: [], aviso: "Así quedaría el posteo.", pieza: {}, texto_final: "Hoy agradezco el día.", formato: "cuadrado", video_url: null };

function montar(ruta: string) {
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <ToastProvider>
        <Publicar />
      </ToastProvider>
    </MemoryRouter>,
  );
}

// (5/11, Franco) paso 2 con dos caminos: se elige la tarjeta Foto, y de ahí una foto del banco
async function elegirFoto(u: ReturnType<typeof userEvent.setup>) {
  await u.click(await screen.findByRole("button", { name: /^Foto/ }));
  await u.click(await screen.findByRole("radio", { name: /amanecer-sierras/ }));
}

function pantalla(ruta: string) {
  const api = instalarApi({
    "GET /publicar/opciones": OPCIONES,
    "GET /banco": [FOTO],
    "GET /recortes": [RECORTE],
    "POST /publicar/enviar": SIMULADO,
  });
  montar(ruta);
  return api;
}

describe("Diseñar", () => {
  it("desde el menú entra con el canal elegido y fijo", async () => {
    pantalla("/publicar?canal=facebook");
    // mientras carga hay un título «Diseñar» sin canal: se espera al que ya trae el canal elegido
    expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Facebook" })).toBeInTheDocument();
    // el canal ya está elegido: no se ofrece la lista de canales para cambiarlo
    expect(screen.queryByRole("group", { name: "Canal" })).not.toBeInTheDocument();
    expect(screen.getByText("Posteo en Facebook")).toBeInTheDocument();
  });

  it("sin canal en el menú ofrece los canales y no deja seguir hasta elegir uno", async () => {
    const u = userEvent.setup();
    pantalla("/publicar");
    const siguiente = await screen.findByRole("button", { name: /Siguiente: qué va en la pieza/ });
    expect(screen.getByRole("group", { name: "Canal" })).toBeInTheDocument();
    expect(siguiente).toBeDisabled();
    await u.click(screen.getByRole("radio", { name: /Instagram/ }));
    expect(siguiente).toBeEnabled();
  });

  it("completa el formulario, pasa al paso 2 y al 3 y muestra el simulado", async () => {
    const u = userEvent.setup();
    const api = pantalla("/publicar?canal=facebook");

    // paso 1: título y texto
    await u.type(await screen.findByLabelText(/^Título/), "Gratitud de noviembre");
    await u.type(screen.getByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    expect(screen.getByText(/21 caracteres/)).toBeInTheDocument();
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));

    // paso 2: primero se elige Foto; Facebook es una red: se ofrece el texto sobre la imagen y el banco buscó fotos solo
    await u.click(await screen.findByRole("button", { name: /^Foto/ }));
    expect(await screen.findByLabelText(/Texto sobre la imagen/)).toBeInTheDocument();
    await u.click(await screen.findByRole("radio", { name: /amanecer-sierras/ }));
    expect(api.de("GET", "/banco")).toHaveLength(1);
    expect(api.de("GET", "/banco")[0].consulta.get("n")).toBeNull(); // una foto sola: los 6 de siempre
    await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));

    // paso 3: «Ver simulado» manda la pieza tal cual con modo simulado
    await u.click(await screen.findByRole("button", { name: /Ver cómo quedaría/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/enviar")).toHaveLength(1));
    expect(api.de("POST", "/publicar/enviar")[0].cuerpo).toMatchObject({ canal: "facebook", titulo: "Gratitud de noviembre", texto: "Hoy agradezco el día.", modo: "simulado" });
    // el panel de resultado trae el título y el aviso de la API (la vista previa repite el título: por eso «todos»)
    expect((await screen.findAllByRole("heading", { name: "Así quedaría en Facebook" })).length).toBeGreaterThan(0);
    expect(screen.getByText("Así quedaría el posteo.")).toBeInTheDocument();
  });

  // (5/11, Franco) nadie publica directo: un aprobador (o admin) ve «Enviar a aprobación» y nunca «Publicar en <canal>»
  it("un aprobador no ve «Publicar en»: manda a aprobación como todos", async () => {
    const u = userEvent.setup();
    const api = pantalla("/publicar?canal=facebook");
    await u.type(await screen.findByLabelText(/^Título/), "Gratitud de noviembre");
    await u.type(screen.getByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await elegirFoto(u);
    await u.click(await screen.findByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    expect(await screen.findByRole("button", { name: /Enviar a aprobación/ })).toBeEnabled();
    expect(screen.queryByRole("button", { name: /Publicar en/ })).toBeNull();
    expect(screen.getByText(/Vos también lo aprobás desde Aprobación/)).toBeInTheDocument();
    expect(api.de("POST", "/publicar/enviar")).toHaveLength(0);
  });

  // (10/12, Julián) después de mandar a aprobación, «Nueva pieza» desde la misma dirección no hacía nada: el panel quedaba clavado
  // hasta salir a otra pantalla. Ahora vuelve al formulario vacío sin moverse de /publicar.
  it("después de enviar, «Nueva pieza» vuelve al formulario vacío aunque ya se esté en /publicar", async () => {
    const u = userEvent.setup();
    instalarApi({
      "GET /publicar/opciones": OPCIONES,
      "GET /banco": [FOTO],
      "GET /recortes": [RECORTE],
      "POST /publicar/a-aprobar": { ok: true, id: "p1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente de aprobación (ana)." },
    });
    montar("/publicar");
    await u.click(await screen.findByRole("radio", { name: /Facebook/ }));
    await u.type(await screen.findByLabelText(/^Título/), "Primer carrusel");
    await u.type(screen.getByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await elegirFoto(u);
    await u.click(await screen.findByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
    expect(await screen.findByText(/Quedó pendiente de aprobación/)).toBeInTheDocument();
    await u.click(screen.getByRole("button", { name: /Nueva pieza/ }));
    const titulo = await screen.findByLabelText(/^Título/);
    expect(titulo).toHaveValue("");
    expect(screen.queryByText(/Quedó pendiente de aprobación/)).not.toBeInTheDocument();
  });

  // (4/11, Franco) una rechazada vuelve al circuito: se corrige en el mismo lugar, con la nota del rechazo a la vista
  const RECHAZADA = {
    id: "r1", usuario: "patricio", canal: "facebook", estado: "rechazada", titulo: "Al mismo nivel", texto: "Texto de Patricio",
    rechazada_por: "julian", rechazada_en: "2026-11-04T20:00:00+00:00", nota: "se retorna para colaborar",
    propia: false, retomable: true, corregible: true,
    pieza: { canal: "facebook", titulo: "Al mismo nivel", texto: "Texto de Patricio", imagen_url: "https://w/foto.jpg", borrador_id: "r1" },
  };

  it("una rechazada ajena con permiso editar se corrige en el mismo lugar y se reenvía con el mismo id", async () => {
    const u = userEvent.setup();
    const api = instalarApi({
      "GET /publicar/opciones": { ...OPCIONES, publica: false, aprueba: false, rol: "creador" },   // quien no publica directo manda a aprobación
      "GET /banco": [],
      "GET /publicaciones/r1": { ...RECHAZADA, permiso: "editar" },
      "POST /publicar/a-aprobar": { ok: true, id: "r1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente de aprobación (ana)." },
    });
    montar("/publicar?borrador=r1");
    expect(await screen.findByRole("note")).toHaveTextContent("La rechazó julian");
    expect(screen.getByRole("note")).toHaveTextContent("«se retorna para colaborar»");
    expect(screen.getByText(/Corrigiendo una pieza rechazada de patricio/)).toBeInTheDocument();
    // al retomar, el formulario arranca con el paso 1 hecho
    await u.click(await screen.findByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    // (4/11) sobre algo que ya existe, el botón de guardar dice «Guardar cambios»
    expect(screen.getByRole("button", { name: /Guardar cambios/ })).toBeInTheDocument();
    await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
    expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({ borrador_id: "r1", canal: "facebook", texto: "Texto de Patricio" });
  });

  // (18/11, Franco) una cancelada (aprobada y bajada de la cola) se retoma en el mismo lugar: vuelve a borrador y se reenvía
  it("una cancelada propia se retoma con el mismo id y avisa quién la canceló", async () => {
    const api = instalarApi({
      "GET /publicar/opciones": OPCIONES,
      "GET /banco": [],
      "GET /publicaciones/c1": {
        id: "c1", usuario: "ana", canal: "facebook", estado: "cancelada", titulo: "", texto: "Texto cancelado", propia: true, retomable: true, corregible: true,
        cancelada_por: "franco", rechazada_por: null, nota: null,
        pieza: { canal: "facebook", texto: "Texto cancelado", imagen_url: FOTO.url, borrador_id: "c1" },
      },
      "POST /publicar/borrador": { ok: true, id: "c1", estado: "borrador", mensaje: "Guardado.", version: "v2" },
    });
    montar("/publicar?borrador=c1");
    expect(await screen.findByText(/Retomando una pieza cancelada \(la canceló franco\)/)).toBeInTheDocument();
    expect(screen.queryByText(/Esa pieza ya no es un borrador/)).not.toBeInTheDocument();
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(screen.getByRole("button", { name: /Guardar cambios/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/borrador")).toHaveLength(1));
    expect(api.de("POST", "/publicar/borrador")[0].cuerpo).toMatchObject({ borrador_id: "c1", texto: "Texto cancelado" });
  });

  it("una rechazada ajena con permiso ver se abre como copia, sin la nota ni el id", async () => {
    instalarApi({ "GET /publicar/opciones": OPCIONES, "GET /banco": [], "GET /publicaciones/r1": { ...RECHAZADA, permiso: "ver", retomable: false } });
    montar("/publicar?borrador=r1");
    expect(await screen.findByText(/Una copia de una pieza de/)).toBeInTheDocument();
    expect(screen.queryByRole("note")).not.toBeInTheDocument();
  });

  // (5/11, Franco) Instagram son tres entradas del menú: Posteo, Reel e Historia, cada una con su formulario acotado
  describe("Instagram por tipo", () => {
    function pantallaIG(ruta: string) {
      const api = instalarApi({
        "GET /publicar/opciones": OPCIONES,
        "GET /banco": [FOTO],
        "GET /recortes": [RECORTE],
        "POST /publicar/a-aprobar": { ok: true, id: "p1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente de aprobación (ana)." },
      });
      montar(ruta);
      return api;
    }

    it("posteo: foto con la frase y caption, sin video", async () => {
      const u = userEvent.setup();
      pantallaIG("/publicar?canal=instagram&tipo=posteo");
      expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Instagram · Posteo" })).toBeInTheDocument();
      expect(screen.getByLabelText(/Texto de la pieza/)).toBeInTheDocument();
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await u.click(await screen.findByRole("button", { name: /^Foto/ }));
      expect(await screen.findByLabelText(/Texto sobre la imagen/)).toBeInTheDocument();
      expect(screen.queryByText(/O usá un video vertical/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Usar este/)).not.toBeInTheDocument();
    });

    // (2/12, Julián) placas tipo carátula: título con tamaño fijo y un texto aparte debajo; viajan a la vista previa y a la pieza
    it("carátula: el texto debajo del título y el tamaño van a la vista previa y a la pieza", async () => {
      const u = userEvent.setup();
      const compuestas: Record<string, unknown>[] = [];
      const api = instalarApi({
        "GET /publicar/opciones": OPCIONES,
        "GET /banco": [FOTO],
        "GET /recortes": [RECORTE],
        "POST /publicar/componer": (c: unknown) => (compuestas.push(c as Record<string, unknown>), new Blob(["jpg"], { type: "image/jpeg" })),
        "POST /publicar/a-aprobar": { ok: true, id: "p1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente." },
      });
      montar("/publicar?canal=instagram&tipo=posteo");
      await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await elegirFoto(u);
      expect(screen.queryByLabelText(/Texto debajo del título/)).not.toBeInTheDocument(); // sin título no hay texto debajo
      await u.type(screen.getByLabelText(/Texto sobre la imagen/), "Pará · Mirá · Respondé");
      await u.type(screen.getByLabelText(/Texto debajo del título/), "Tres pasos para empezar el día");
      await u.selectOptions(screen.getByLabelText(/Tamaño del título/), "grande");
      await waitFor(() => expect(compuestas[compuestas.length - 1]).toMatchObject({ texto_imagen: "Pará · Mirá · Respondé", subtitulo: "Tres pasos para empezar el día", tamano: "grande" }), { timeout: 3000 });
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
      await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
      expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({ texto_imagen: "Pará · Mirá · Respondé", subtitulo: "Tres pasos para empezar el día", tamano: "grande" });
    });

    it("reel: sin video no deja enviar; con un recorte, sí, y manda formato vertical", async () => {
      const u = userEvent.setup();
      const api = pantallaIG("/publicar?canal=instagram&tipo=reel");
      expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Instagram · Reel" })).toBeInTheDocument();
      await u.type(screen.getByLabelText(/Texto de la pieza/), "Un caption");
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      // el reel solo lleva video: sin elección, directo a los recortes, sin foto ni frase
      expect(screen.queryByRole("button", { name: /^Foto/ })).not.toBeInTheDocument();
      expect(screen.queryByLabelText(/Texto sobre la imagen/)).not.toBeInTheDocument();
      expect(screen.queryByRole("radiogroup", { name: "Elegí una foto" })).not.toBeInTheDocument();
      // sin video se puede seguir (para guardar borrador), pero enviar avisa que falta
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(await screen.findByText(/falta el video/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /Enviar a aprobación/ })).toBeDisabled();
      await u.click(screen.getByRole("button", { name: /Qué va en la pieza/ }));
      // se elige un recorte
      await u.click(await screen.findByRole("button", { name: "Usar este" }));
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      const enviar = await screen.findByRole("button", { name: /Enviar a aprobación/ });
      expect(enviar).toBeEnabled();
      await u.click(enviar);
      await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
      expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({ canal: "instagram", texto: "Un caption", video_url: "https://v/c1.mp4", formato: "vertical", vfmt: "reel" });
    });

    it("historia: sin caption, con el aviso de 24 horas; manda formato historia", async () => {
      const u = userEvent.setup();
      const api = pantallaIG("/publicar?canal=instagram&tipo=historia");
      expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Instagram · Historia" })).toBeInTheDocument();
      expect(screen.queryByLabelText(/Texto de la pieza/)).not.toBeInTheDocument();
      expect(screen.getByText(/dura 24 horas y no lleva caption/)).toBeInTheDocument();
      // sin foto ni video todavía no se puede enviar
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      // la historia tiene la misma elección que los demás canales, sin carrusel
      expect(screen.getByRole("button", { name: /^Video/ })).toBeInTheDocument();
      expect(screen.queryByRole("button", { name: /Varias fotos/ })).not.toBeInTheDocument();
      await u.click(screen.getByRole("button", { name: /^Foto/ }));
      expect(screen.queryByLabelText(/^Formato/)).not.toBeInTheDocument();
      // sin foto ni video se puede seguir, pero no enviar
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(await screen.findByText(/falta la foto/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /Enviar a aprobación/ })).toBeDisabled();
      expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(0);
    });

    it("al cambiar de tipo desde el menú se conserva el texto escrito", async () => {
      const u = userEvent.setup();
      instalarApi({ "GET /publicar/opciones": OPCIONES, "GET /banco": [], "GET /recortes": [RECORTE] });
      render(
        <MemoryRouter initialEntries={["/publicar?canal=instagram&tipo=posteo"]}>
          <ToastProvider>
            <Link to="/publicar?canal=instagram&tipo=reel">ir al reel</Link>
            <Link to="/publicar?canal=instagram&tipo=historia">ir a la historia</Link>
            <Publicar />
          </ToastProvider>
        </MemoryRouter>,
      );
      await u.type(await screen.findByLabelText(/Texto de la pieza/), "Mi caption");
      await u.click(screen.getByText("ir al reel"));
      expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Instagram · Reel" })).toBeInTheDocument();
      expect(screen.getByLabelText(/Texto de la pieza/)).toHaveValue("Mi caption");
      // la historia no lleva caption: el campo se oculta, pero el texto no se pierde al volver
      await u.click(screen.getByText("ir a la historia"));
      expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Instagram · Historia" })).toBeInTheDocument();
      expect(screen.queryByLabelText(/Texto de la pieza/)).not.toBeInTheDocument();
      await u.click(screen.getByText("ir al reel"));
      expect(await screen.findByLabelText(/Texto de la pieza/)).toHaveValue("Mi caption");
    });
  });

  // (5/11, Franco) paso 2 nuevo, «Qué va en la pieza»: primero se elige Foto o Video
  describe("Paso 2: Foto o Video", () => {
    async function aPaso2(u: ReturnType<typeof userEvent.setup>, ruta: string) {
      const api = pantalla(ruta);
      const siguiente = await screen.findByRole("button", { name: /Siguiente: qué va en la pieza/ });
      const texto = screen.queryByLabelText(/Texto de la pieza/); // la historia no lleva caption
      if (texto) await u.type(texto, "Hoy agradezco el día.");
      await u.click(siguiente);
      return api;
    }

    it("al abrir el paso sin nada elegido se ven las tarjetas Foto y Video; se puede seguir, pero enviar avisa que falta", async () => {
      const u = userEvent.setup();
      await aPaso2(u, "/publicar?canal=facebook");
      expect(screen.getByText("Qué va en la pieza")).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /^Foto/ })).toBeEnabled();
      expect(screen.getByRole("button", { name: /^Video/ })).toBeEnabled();
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(await screen.findByText(/falta la foto o el video/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /Enviar a aprobación/ })).toBeDisabled();
      expect(screen.getByRole("button", { name: /Guardar borrador/ })).toBeEnabled();
    });

    it("elegir Foto muestra las tres solapas", async () => {
      const u = userEvent.setup();
      await aPaso2(u, "/publicar?canal=facebook");
      await u.click(screen.getByRole("button", { name: /^Foto/ }));
      expect(screen.getByRole("tab", { name: "Banco de la Fundación" })).toHaveAttribute("aria-selected", "true");
      expect(screen.getByRole("tab", { name: "Subir de mi compu" })).toBeInTheDocument();
      await u.click(screen.getByRole("tab", { name: "Pegar un link" }));
      expect(screen.getByLabelText(/Link de una imagen/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Cambiar a video" })).toBeInTheDocument();
    });

    it("elegir Video muestra los recortes listos y subir un video, también en Blogpost", async () => {
      const u = userEvent.setup();
      await aPaso2(u, "/publicar?canal=wordpress");
      await u.click(screen.getByRole("button", { name: /^Video/ }));
      expect(screen.getByRole("tab", { name: "Recortes listos" })).toHaveAttribute("aria-selected", "true");
      expect(screen.getByRole("tab", { name: "Subir un video mío" })).toBeInTheDocument();
      await u.click(await screen.findByRole("button", { name: "Usar este" }));
      expect(screen.getByText(/El video va al principio de la entrada/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ })).toBeEnabled();
      await u.click(screen.getByRole("tab", { name: "Subir un video mío" }));
      expect(screen.getByText("Arrastrá un video o elegilo")).toBeInTheDocument();
    });

    it("«Varias fotos» aparece solo en Instagram posteo y Facebook, y está habilitada", async () => {
      const u = userEvent.setup();
      for (const [ruta, aparece] of [["/publicar?canal=facebook", true], ["/publicar?canal=instagram&tipo=posteo", true], ["/publicar?canal=wordpress", false], ["/publicar?canal=instagram&tipo=historia", false]] as const) {
        await aPaso2(u, ruta);
        const varias = screen.queryByRole("button", { name: /Varias fotos/ });
        if (aparece) {
          expect(varias).toBeEnabled();
          expect(varias).not.toHaveTextContent("pronto");
          expect(varias).toHaveTextContent("Carrusel: de 2 a 10 fotos, en el orden que elijas.");
        } else expect(varias).not.toBeInTheDocument();
        cleanup();
      }
    });

    it("cambiar de camino limpia lo elegido pero conserva el texto y la fecha", async () => {
      const u = userEvent.setup();
      await aPaso2(u, "/publicar?canal=facebook");
      await elegirFoto(u);
      // la fecha del paso 3
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      await u.click(await screen.findByLabelText(/Programar para una fecha/));
      await u.click(screen.getByRole("button", { name: /Qué va en la pieza/ }));
      await u.click(screen.getByRole("button", { name: "Cambiar a video" }));
      // lo elegido de la foto se limpió
      await u.click(screen.getByRole("button", { name: "Cambiar a foto" }));
      expect(await screen.findByRole("radio", { name: /amanecer-sierras/ })).toHaveAttribute("aria-checked", "false");
      // el texto del paso 1 sigue
      await u.click(screen.getByRole("button", { name: /Volver/ }));
      expect(screen.getByLabelText(/Texto de la pieza/)).toHaveValue("Hoy agradezco el día.");
      // y la fecha también
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await u.click(await screen.findByRole("radio", { name: /amanecer-sierras/ }));
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(await screen.findByLabelText(/Programar para una fecha/)).toBeChecked();
    });

    it("una pieza que llega con un recorte abre el paso 2 directo en Video", async () => {
      const u = userEvent.setup();
      instalarApi({ "GET /publicar/opciones": OPCIONES, "GET /banco": [FOTO], "GET /recortes": [RECORTE], "GET /recortes/c1": RECORTE });
      montar("/publicar?recorte=c1");
      await u.click(await screen.findByRole("button", { name: /Qué va en la pieza/ }));
      expect(screen.getByRole("tab", { name: "Recortes listos" })).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Cambiar a foto" })).toBeInTheDocument();
      expect(screen.queryByRole("button", { name: /^Foto/ })).not.toBeInTheDocument();
    });
  });

  // (5/11, Franco) camino «Varias fotos» (carrusel): se suman fotos a una lista, se ordenan y viajan en `imagenes`
  describe("Varias fotos (carrusel)", () => {
    const F1 = { id: 1, url: "https://w/uno.jpg", miniatura: "https://w/uno-m.jpg", titulo: "uno" };
    const F2 = { id: 2, url: "https://w/dos.jpg", miniatura: "https://w/dos-m.jpg", titulo: "dos" };
    const F3 = { id: 3, url: "https://w/tres.jpg", miniatura: "https://w/tres-m.jpg", titulo: "tres" };

    async function aVarias(u: ReturnType<typeof userEvent.setup>, ruta = "/publicar?canal=facebook") {
      const api = instalarApi({
        "GET /publicar/opciones": OPCIONES,
        "GET /banco": [F1, F2, F3],
        "GET /recortes": [RECORTE],
        "POST /publicar/a-aprobar": { ok: true, id: "n1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente." },
      });
      montar(ruta);
      await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await u.click(await screen.findByRole("button", { name: /Varias fotos/ }));
      return api;
    }
    const sumar = (u: ReturnType<typeof userEvent.setup>, nombre: string) => u.click(screen.getByRole("button", { name: `Sumar ${nombre}` }));
    const orden = () => screen.getAllByRole("listitem").map((li) => li.querySelector("img")?.getAttribute("src"));

    it("sumar fotos del banco las agrega a la lista; la primera es la portada; con menos de 2 avisa", async () => {
      const u = userEvent.setup();
      const api = await aVarias(u);
      expect(screen.getByText("Fotos del carrusel (0 de 10)")).toBeInTheDocument();
      // (22/12, Franco) armando un carrusel el banco trae 12 fotos, no 6
      await screen.findByRole("button", { name: "Sumar uno" });
      expect(api.de("GET", "/banco").slice(-1)[0].consulta.get("n")).toBe("12");
      expect(screen.getByRole("tab", { name: "Banco de la Fundación" })).toBeInTheDocument();
      expect(screen.getByRole("tab", { name: "Subir de mi compu" })).toBeInTheDocument();
      expect(screen.getByRole("tab", { name: "Pegar un link" })).toBeInTheDocument();
      await u.click(await screen.findByRole("button", { name: "Sumar uno" }));
      expect(screen.getByText("Fotos del carrusel (1 de 10)")).toBeInTheDocument();
      expect(screen.getByText("Portada")).toBeInTheDocument();
      expect(screen.getByText(/Faltan fotos: un carrusel lleva al menos 2\./)).toBeInTheDocument();
      await sumar(u, "dos");
      expect(screen.getByText("Fotos del carrusel (2 de 10)")).toBeInTheDocument();
      expect(screen.queryByText(/Faltan fotos/)).not.toBeInTheDocument();
      expect(orden()).toEqual([F1.url, F2.url]);
      // el resumen del paso cerrado
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(screen.getByRole("button", { name: /Qué va en la pieza/ })).toHaveTextContent("Carrusel de 2 fotos");
    });

    it("se pueden mover y quitar", async () => {
      const u = userEvent.setup();
      await aVarias(u);
      await u.click(await screen.findByRole("button", { name: "Sumar uno" }));
      await sumar(u, "dos");
      await sumar(u, "tres");
      await u.click(screen.getByRole("button", { name: "Mover la foto 3 a la izquierda" }));
      expect(orden()).toEqual([F1.url, F3.url, F2.url]);
      await u.click(screen.getByRole("button", { name: "Mover la foto 1 a la derecha" }));
      expect(orden()).toEqual([F3.url, F1.url, F2.url]);
      await u.click(screen.getByRole("button", { name: "Quitar la foto 1" }));
      expect(orden()).toEqual([F1.url, F2.url]);
      expect(screen.getByText("Fotos del carrusel (2 de 10)")).toBeInTheDocument();
    });

    it("con 1 foto el paso 3 avisa y no deja enviar; con 2 manda imagenes en orden, portada y el diseño por foto", async () => {
      const u = userEvent.setup();
      const api = await aVarias(u);
      await u.click(await screen.findByRole("button", { name: "Sumar uno" }));
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(await screen.findByText(/faltan fotos para el carrusel/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /Enviar a aprobación/ })).toBeDisabled();
      expect(screen.getByRole("button", { name: /Ver cómo quedaría/ })).toBeDisabled();
      await u.click(screen.getByRole("button", { name: /Qué va en la pieza/ }));
      await sumar(u, "tres");
      await u.click(screen.getByRole("button", { name: "Mover la foto 2 a la izquierda" }));
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
      await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
      expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({
        canal: "facebook", imagenes: [F3.url, F1.url], imagen_url: F3.url, video_url: null, texto_imagen: null, usar_compuesta: true,
        imagenes_diseno: [{ url: F3.url, texto: null, compuesta: true, firma: null, logo: null }, { url: F1.url, texto: null, compuesta: true, firma: null, logo: null }],
      });
    });

    // (18/11, Franco) el carrusel se compone como la foto única: la misma frase y logo para todas, y por foto se cambia o se apaga
    it("con frase, cada foto se compone en la API, en orden, y por foto se elige otra frase, sin frase o tal cual", async () => {
      const u = userEvent.setup();
      const compuestas: unknown[] = [];
      const api = instalarApi({
        "GET /publicar/opciones": OPCIONES,
        "GET /banco": [F1, F2, F3],
        "GET /recortes": [RECORTE],
        "POST /publicar/componer": (c: unknown) => (compuestas.push(c), new Blob([`jpg-${compuestas.length}`], { type: "image/jpeg" })),
        "POST /publicar/a-aprobar": { ok: true, id: "n1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente." },
      });
      montar("/publicar?canal=instagram");
      await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await u.click(await screen.findByRole("button", { name: /Varias fotos/ }));
      // sin fotos no hay bloque de diseño; con una, aparece (la misma frase, formato y logo para todas)
      expect(screen.queryByLabelText(/Texto sobre la imagen/)).not.toBeInTheDocument();
      await u.click(await screen.findByRole("button", { name: "Sumar uno" }));
      await sumar(u, "dos");
      await sumar(u, "tres");
      expect(screen.getByText("Frase, formato y logo de las fotos")).toBeInTheDocument();
      expect(screen.queryByLabelText("Qué lleva la foto 1")).not.toBeInTheDocument();
      await u.type(screen.getByLabelText(/Texto sobre la imagen/), "La gratitud");
      // las tres fotos se piden a la API en orden, con la frase común, y la tira y la vista previa muestran las compuestas
      await waitFor(() => expect(compuestas).toHaveLength(3), { timeout: 3000 });
      expect(compuestas.map((c) => (c as { imagen_url: string; texto_imagen: string }).imagen_url)).toEqual([F1.url, F2.url, F3.url]);
      expect(compuestas.every((c) => (c as { texto_imagen: string }).texto_imagen === "La gratitud")).toBe(true);
      await waitFor(() => expect(orden().every((src) => src?.startsWith("blob:"))).toBe(true));
      // foto 2: sin frase (no hay logo, así que «Sin frase»); foto 3: tal cual. Solo la foto 2 se vuelve a componer… no: sin frase ni logo no se compone
      await u.selectOptions(screen.getByLabelText("Qué lleva la foto 2"), "sin");
      await u.selectOptions(screen.getByLabelText("Qué lleva la foto 3"), "tal-cual");
      await waitFor(() => expect(orden()[1]).toBe(F2.url));
      expect(orden()[2]).toBe(F3.url);
      expect(orden()[0]?.startsWith("blob:")).toBe(true);
      // foto 1: otra frase propia
      await u.selectOptions(screen.getByLabelText("Qué lleva la foto 1"), "otra");
      const propia = screen.getByLabelText("Frase de la foto 1");
      await u.clear(propia);
      await u.type(propia, "Gracias");
      await waitFor(() => expect((compuestas[compuestas.length - 1] as { texto_imagen: string }).texto_imagen).toBe("Gracias"), { timeout: 3000 });
      // (26/11, Julián) y su propia firma: la composición de esa foto la usa en vez de la de la pieza
      await u.type(screen.getByLabelText("Firma de la foto 1"), "— León XIV");
      await waitFor(() => expect((compuestas[compuestas.length - 1] as { firma: string }).firma).toBe("— León XIV"), { timeout: 3000 });
      // (2/12, Julián) y un texto debajo del título, solo en esta placa (carátula)
      await u.type(screen.getByLabelText("Texto debajo (foto 1)"), "Tres pasos");
      await waitFor(() => expect((compuestas[compuestas.length - 1] as { subtitulo: string }).subtitulo).toBe("Tres pasos"), { timeout: 3000 });
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(screen.getByRole("button", { name: /Qué va en la pieza/ })).toHaveTextContent("Carrusel de 3 fotos, con la frase");
      await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
      await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
      expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({
        canal: "instagram", imagenes: [F1.url, F2.url, F3.url], texto_imagen: "La gratitud", usar_compuesta: true, formato: "cuadrado",
        imagenes_diseno: [{ url: F1.url, texto: "Gracias", compuesta: true, firma: "— León XIV", logo: null, subtitulo: "Tres pasos" }, { url: F2.url, texto: "", compuesta: true, firma: null, logo: null }, { url: F3.url, texto: null, compuesta: false, firma: null, logo: null }],
      });
    }, 10000); // (2/12) con la firma y el texto debajo por foto, el test tarda más que los 5 s por defecto

    it("cambiar a Foto conserva la portada y vacía la lista; cambiar a Video vacía todo", async () => {
      const u = userEvent.setup();
      await aVarias(u);
      await u.click(await screen.findByRole("button", { name: "Sumar uno" }));
      await sumar(u, "dos");
      await u.click(screen.getByRole("button", { name: "Cambiar a foto" }));
      expect(screen.getByRole("button", { name: "Cambiar a varias fotos" })).toBeInTheDocument();
      expect(screen.queryByText(/Fotos del carrusel/)).not.toBeInTheDocument();
      expect(screen.getByRole("radio", { name: /uno/ })).toHaveAttribute("aria-checked", "true");
      expect(screen.getByLabelText(/Texto sobre la imagen/)).toBeInTheDocument();
      // de Foto a Varias fotos la foto sigue como primera
      await u.click(screen.getByRole("button", { name: "Cambiar a varias fotos" }));
      expect(screen.getByText("Fotos del carrusel (1 de 10)")).toBeInTheDocument();
      await u.click(screen.getByRole("button", { name: "Cambiar a video" }));
      await u.click(screen.getByRole("button", { name: "Cambiar a foto" }));
      expect(screen.getByRole("radio", { name: /uno/ })).toHaveAttribute("aria-checked", "false");
      // el texto del paso 1 sigue
      await u.click(screen.getByRole("button", { name: /Volver/ }));
      expect(screen.getByLabelText(/Texto de la pieza/)).toHaveValue("Hoy agradezco el día.");
    });

    it("con 10 fotos las fuentes avisan que ya está completo", async () => {
      const u = userEvent.setup();
      const fotos = Array.from({ length: 11 }, (_, i) => ({ id: i + 1, url: `https://w/f${i + 1}.jpg`, miniatura: `https://w/m${i + 1}.jpg`, titulo: `foto${i + 1}` }));
      instalarApi({ "GET /publicar/opciones": OPCIONES, "GET /banco": fotos, "GET /recortes": [RECORTE] });
      montar("/publicar?canal=facebook");
      await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hola");
      await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
      await u.click(await screen.findByRole("button", { name: /Varias fotos/ }));
      for (let i = 1; i <= 10; i++) await u.click(await screen.findByRole("button", { name: `Sumar foto${i}` }));
      expect(screen.getByText("Fotos del carrusel (10 de 10)")).toBeInTheDocument();
      expect(screen.getByText(/El carrusel ya está completo/)).toBeInTheDocument();
      expect(screen.queryByRole("button", { name: "Sumar foto11" })).not.toBeInTheDocument();
    });

    it("un borrador con imagenes abre directo en Varias fotos con la lista cargada", async () => {
      const u = userEvent.setup();
      instalarApi({
        "GET /publicar/opciones": OPCIONES,
        "GET /banco": [],
        "GET /publicaciones/b1": {
          id: "b1", creado: "2026-11-05T10:00:00+00:00", canal: "instagram", estado: "borrador", propia: true, retomable: true,
          pieza: { canal: "instagram", texto: "Mi carrusel", imagen_url: F2.url, imagenes: [F2.url, F1.url, F3.url], formato: "cuadrado", borrador_id: "b1" },
        },
      });
      montar("/publicar?borrador=b1");
      // texto y canal ya están: el paso 2 abre solo, directo en Varias fotos
      expect(await screen.findByText("Fotos del carrusel (3 de 10)")).toBeInTheDocument();
      expect(orden()).toEqual([F2.url, F1.url, F3.url]);
      expect(screen.getByRole("button", { name: "Cambiar a foto" })).toBeInTheDocument();
      // la vista previa es un carrusel
      expect(screen.getByText("1/3")).toBeInTheDocument();
      await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
      expect(screen.getByRole("button", { name: /Qué va en la pieza/ })).toHaveTextContent("Carrusel de 3 fotos");
    });
  });

  it("si la API falla al abrir muestra el error y deja reintentar", async () => {
    instalarApi({});
    montar("/publicar?canal=facebook");
    expect(await screen.findByRole("alert")).toHaveTextContent("La prueba no simuló GET /publicar/opciones");
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeInTheDocument();
  });
});

// (14/12, weekly) Plantillas de campaña en Diseñar: el selector arriba de los controles, los once controles plegados detrás de «Avanzado»
// con una plantilla elegida, y la plantilla sugerida por la campaña de la pieza.
const PLANTILLA = {
  id: "pl1", nombre: "Lo común nos convoca", descripcion: "Provisoria hasta el mockup", proyecto_id: "c1", proyecto_nombre: "Lo común nos convoca",
  canales: ["instagram", "facebook"], canales_texto: ["Instagram", "Facebook"],
  parametros: { formato: { instagram: "vertical", facebook: "cuadrado" }, tipografia: "Lora", peso: "Normal", tamano: "automático", color: "blanco", posicion: "Centro", alineacion: "Centro", logo: "Ninguno", posicion_logo: "Abajo a la derecha", firma: "— Br. David", usar_compuesta: true, subtitulo: "" },
  variables: ["foto", "texto", "frase", "fecha", "canal"], por_defecto: true, activa: true, creado_por: "ana", creado: "2026-12-14T10:00:00+00:00", actualizado: "2026-12-14T10:00:00+00:00",
};
const OPCIONES_PL: OpcionesPublicar = { ...OPCIONES, tipografias: ["Raleway", "Lora"] };

describe("Diseñar con plantillas de campaña", () => {
  function pantallaConPlantillas(ruta: string, extra: Record<string, unknown> = {}) {
    const api = instalarApi({
      "GET /publicar/opciones": OPCIONES_PL,
      "GET /banco": [FOTO],
      "GET /recortes": [RECORTE],
      "GET /plantillas": { plantillas: [PLANTILLA], variables: { foto: "La foto", texto: "El texto", frase: "La frase", bajada: "La bajada", firma: "La firma", fecha: "Cuándo sale", canal: "El canal" } },
      "POST /publicar/enviar": SIMULADO,
      ...extra,
    });
    montar(ruta);
    return api;
  }

  it("con una plantilla elegida los controles se pliegan detrás de «Avanzado» y tocar uno saca la plantilla", async () => {
    const u = userEvent.setup();
    const api = pantallaConPlantillas("/publicar?canal=facebook");
    await u.type(await screen.findByLabelText(/^Título/), "Una mesa, muchas manos");
    await u.type(screen.getByLabelText(/Texto de la pieza/), "Lo que nos une no es una idea.");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await elegirFoto(u);
    await u.type(await screen.findByLabelText(/Texto sobre la imagen/), "Lo que nos une");
    // sin plantilla: el selector está arriba y los controles a la vista
    const selector = await screen.findByLabelText(/^Plantilla/);
    expect(selector).toHaveValue("");
    expect(screen.getByLabelText(/^Tipografía/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Avanzado/ })).not.toBeInTheDocument();
    // con la plantilla: quedan la frase (variable) y el botón Avanzado; la tipografía se plegó
    await u.selectOptions(selector, "pl1");
    expect(screen.getByLabelText(/Texto sobre la imagen/)).toBeInTheDocument();
    expect(screen.queryByLabelText(/^Tipografía/)).not.toBeInTheDocument();
    expect(screen.getByText(/Lo demás lo fija la plantilla: cuadrado, Lora/)).toBeInTheDocument();
    const avanzado = screen.getByRole("button", { name: /Avanzado/ });
    expect(avanzado).toHaveAttribute("aria-expanded", "false");
    await u.click(avanzado);
    const tipografia = await screen.findByLabelText(/^Tipografía/);
    expect(tipografia).toHaveValue("Lora");
    expect(screen.getByText(/deja de usar la plantilla «Lo común nos convoca»/)).toBeInTheDocument();
    // mandar con plantilla: viaja plantilla_id y los valores fijos
    await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(await screen.findByRole("button", { name: /Ver cómo quedaría/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/enviar")).toHaveLength(1));
    expect(api.de("POST", "/publicar/enviar")[0].cuerpo).toMatchObject({ plantilla_id: "pl1", tipografia: "Lora", formato: "cuadrado", firma: "— Br. David" });
    await u.click(screen.getByRole("button", { name: /Volver al formulario/ }));
    // tocar un control fijo: la pieza deja de usar la plantilla y el selector vuelve a «Sin plantilla»
    await u.click(await screen.findByRole("button", { name: /Qué va en la pieza/ }));
    await u.selectOptions(await screen.findByLabelText(/^Tipografía/), "Raleway");
    expect(screen.getByLabelText(/^Plantilla/)).toHaveValue("");
    expect(screen.queryByRole("button", { name: /Avanzado/ })).not.toBeInTheDocument();
  });

  it("la plantilla por defecto de la campaña se propone sola al retomar una pieza de esa carpeta", async () => {
    const u = userEvent.setup();
    pantallaConPlantillas("/publicar?borrador=b1", {
      "GET /publicaciones/b1": {
        id: "b1", usuario: "ana", canal: "instagram", estado: "borrador", titulo: "Al mismo nivel", texto: "Texto", propia: true, retomable: true, plantilla_id: null,
        plantilla_sugerida: { id: "pl1", nombre: "Lo común nos convoca" },
        pieza: { canal: "instagram", titulo: "Al mismo nivel", texto: "Texto", imagen_url: "https://w/foto.jpg", texto_imagen: "Mirar", tipografia: "Raleway", borrador_id: "b1" },
      },
    });
    const nota = await screen.findByRole("note");
    expect(nota).toHaveTextContent("Esta pieza está en la campaña de la plantilla «Lo común nos convoca»");
    await u.click(within(nota).getByRole("button", { name: "Aplicar plantilla" }));
    expect(screen.getByLabelText(/^Plantilla/)).toHaveValue("pl1");
    expect(screen.queryByRole("note")).not.toBeInTheDocument();
    expect(screen.getByLabelText(/Texto sobre la imagen/)).toHaveValue("Mirar"); // la frase es variable: queda
  });

  // (14/12) Facebook también tiene historias: la entrada «Facebook · Historia» del menú
  it("Facebook · Historia: sin caption y formato historia", async () => {
    pantallaConPlantillas("/publicar?canal=facebook&tipo=historia");
    expect(await screen.findByRole("heading", { level: 1, name: "Diseñar · Facebook · Historia" })).toBeInTheDocument();
    expect(screen.queryByLabelText(/Texto de la pieza/)).not.toBeInTheDocument();
    expect(screen.getByRole("note")).toHaveTextContent("La historia dura 24 horas y no lleva texto");
  });
});

// (15/12, Beto) encuadre y velo automático viajan en la pieza; el aviso de la API (cabecera X-Aviso) se ve bajo la vista previa;
// «¿Se lee en la grilla?» muestra la pieza a 128 px y «Ver la pieza sola» la abre sin marco
describe("Diseñar · encuadre, velo y vista previa", () => {
  it("manda encuadre, acercamiento y velo_auto, muestra el aviso del velo y la solapa de la grilla", async () => {
    const u = userEvent.setup();
    const api = instalarApi({
      "GET /publicar/opciones": { ...OPCIONES, encuadres: ["centro", "arriba izquierda", "arriba centro", "arriba derecha", "centro izquierda", "centro derecha", "abajo izquierda", "abajo centro", "abajo derecha"], acercamiento_max: 3 },
      "GET /banco": [FOTO],
      "GET /recortes": [RECORTE],
      "POST /publicar/componer": () => new Response(new Blob([new Uint8Array([255, 216, 255, 217])], { type: "image/jpeg" }), { status: 200, headers: { "X-Aviso": encodeURIComponent("Esta foto es clara: le puse más velo para que la frase se lea (velo 55 %).") } }),
      "POST /publicar/enviar": SIMULADO,
    });
    montar("/publicar?canal=instagram");
    await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await elegirFoto(u);
    await u.type(await screen.findByLabelText(/Texto sobre la imagen/), "La gratitud");
    // el encuadre: grilla de nueve con «centro» marcado; se elige otra celda y se acerca
    await u.click(screen.getByRole("radio", { name: "abajo derecha" }));
    expect(screen.getByRole("radio", { name: "abajo derecha" })).toHaveAttribute("aria-checked", "true");
    expect(screen.getByRole("checkbox", { name: /Velo automático/ })).toBeChecked();
    // la compuesta se pidió con esos valores y la API contestó con el aviso del velo
    await waitFor(() => expect(api.de("POST", "/publicar/componer").length).toBeGreaterThan(0));
    const pedidos = api.de("POST", "/publicar/componer");
    const ultimo = pedidos[pedidos.length - 1].cuerpo as Record<string, unknown>;
    expect(ultimo).toMatchObject({ encuadre: "abajo derecha", acercamiento: 1, velo_auto: true });
    expect(await screen.findByText(/le puse más velo/)).toBeInTheDocument();
    // la solapa «¿Se lee en la grilla?» muestra la pieza a 128 px; «Ver la pieza sola» abre el modal
    await u.click(screen.getByRole("tab", { name: /Se lee en la grilla/ }));
    expect(screen.getByTestId("previa-grilla")).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /La pieza a 128 px/ })).toHaveAttribute("width", "128");
    await u.click(screen.getByRole("button", { name: /Ver la pieza sola/ }));
    expect(screen.getByRole("dialog", { name: "La pieza sola" })).toBeInTheDocument();
    await u.keyboard("{Escape}");
    // los dos botones de descarga están, y la pieza viaja con el encuadre al enviar
    expect(screen.getByRole("button", { name: /JPG 1080/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /JPG 2160/ })).toBeInTheDocument();
    await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(await screen.findByRole("button", { name: /Ver cómo quedaría/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/enviar")).toHaveLength(1));
    expect(api.de("POST", "/publicar/enviar")[0].cuerpo).toMatchObject({ encuadre: "abajo derecha", acercamiento: 1, velo_auto: true });
  });
});

// (15/12, documento de Beto) «Una pieza, todos los formatos de una vez» y el texto alternativo.
describe("Diseñar · varias salidas de una vez y texto alternativo", () => {
  const OPC = { ...OPCIONES, encuadres: ["centro", "arriba centro", "abajo centro"], acercamiento_max: 3, formato_por_canal: { facebook: "cuadrado", instagram: "cuadrado" } };

  it("marca Instagram historia y Facebook posteo, ve las tres versiones en fila y manda `salidas` con el encuadre propio de la historia", async () => {
    const u = userEvent.setup();
    const compuestas: Record<string, unknown>[] = [];
    const api = instalarApi({
      "GET /publicar/opciones": OPC,
      "GET /banco": [FOTO],
      "GET /recortes": [RECORTE],
      "POST /publicar/componer": (c: unknown) => (compuestas.push(c as Record<string, unknown>), new Blob(["jpg"], { type: "image/jpeg" })),
      "POST /publicar/a-aprobar": {
        ok: true, id: "p1", estado: "a_aprobar", modo: "aprobacion", imagen_url: "https://wp/c1.jpg", avisos: [], ids: ["p1", "p2", "p3"], grupo: "g1",
        piezas: [{ id: "p1", canal: "instagram", formato: "cuadrado", etiqueta: "Instagram · Posteo", imagen_url: "https://wp/c1.jpg" }, { id: "p2", canal: "instagram", formato: "historia", etiqueta: "Instagram · Historia", imagen_url: "https://wp/c2.jpg" }, { id: "p3", canal: "facebook", formato: "cuadrado", etiqueta: "Facebook · Posteo", imagen_url: "https://wp/c3.jpg" }],
        mensaje: "Quedaron pendientes de aprobación las 3 salidas (Instagram · Posteo, Instagram · Historia, Facebook · Posteo), juntas.",
      },
    });
    montar("/publicar?canal=instagram&tipo=posteo");
    await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    // las casillas: la principal fija, las otras tres salidas de foto a elegir
    const grupo = screen.getByRole("group", { name: /Más salidas de esta misma pieza/ });
    expect(within(grupo).getByRole("checkbox", { name: /Instagram · Posteo/ })).toBeDisabled();
    await u.click(within(grupo).getByRole("checkbox", { name: /Instagram · Historia/ }));
    await u.click(within(grupo).getByRole("checkbox", { name: /Facebook · Posteo/ }));
    expect(within(grupo).getByRole("checkbox", { name: /Facebook · Historia/ })).not.toBeChecked();
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    // el resumen del paso 1 cuenta las salidas
    expect(screen.getByText(/3 salidas/)).toBeInTheDocument();
    await elegirFoto(u);
    await u.type(await screen.findByLabelText(/Texto sobre la imagen/), "La gratitud");
    // la vista previa muestra las tres versiones en fila, cada una con su etiqueta, y compone la historia en 1080×1920
    const fila = await screen.findByTestId("previas-salidas");
    expect(within(fila).getAllByRole("figure")).toHaveLength(3);
    expect(within(fila).getByText("Instagram · Historia")).toBeInTheDocument();
    expect(within(fila).getByText("Facebook · Posteo")).toBeInTheDocument();
    await waitFor(() => expect(compuestas.some((c) => c.formato === "historia")).toBe(true), { timeout: 3000 });
    // el encuadre por salida: la historia con más aire arriba
    await u.selectOptions(screen.getByLabelText("Encuadre de Instagram · Historia"), "arriba centro");
    await waitFor(() => expect(compuestas.some((c) => c.formato === "historia" && c.encuadre === "arriba centro")).toBe(true), { timeout: 3000 });
    // al enviar viajan las salidas extra (la principal es la pieza misma) y el alt propuesto
    await u.click(screen.getByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
    const cuerpo = api.de("POST", "/publicar/a-aprobar")[0].cuerpo as Record<string, unknown>;
    expect(cuerpo).toMatchObject({ canal: "instagram", formato: "cuadrado", alt: "Frase de Vivir Agradecidos: “La gratitud”" });
    expect(cuerpo.salidas).toEqual([
      { canal: "instagram", formato: "historia", encuadre: "arriba centro", acercamiento: null },
      { canal: "facebook", formato: null, encuadre: null, acercamiento: null },
    ]);
    // el panel de resultado muestra las tres salidas en fila
    expect(await screen.findByText(/Quedaron pendientes de aprobación las 3 salidas/)).toBeInTheDocument();
    expect(within(screen.getByTestId("resultado-salidas")).getAllByRole("figure")).toHaveLength(3);
  });

  it("el texto alternativo se propone solo desde la frase y la firma, se puede escribir a mano y volver a proponer", async () => {
    const u = userEvent.setup();
    const api = instalarApi({
      "GET /publicar/opciones": OPC,
      "GET /banco": [{ ...FOTO, titulo: "un amanecer en las sierras" }],
      "GET /recortes": [RECORTE],
      "POST /publicar/componer": () => new Blob(["jpg"], { type: "image/jpeg" }),
      "POST /publicar/a-aprobar": { ok: true, id: "p1", estado: "a_aprobar", modo: "aprobacion", imagen_url: null, avisos: [], mensaje: "Quedó pendiente." },
    });
    montar("/publicar?canal=facebook");
    await u.type(await screen.findByLabelText(/Texto de la pieza/), "Hoy agradezco el día.");
    const alt = screen.getByLabelText(/Texto alternativo de la foto/);
    expect(alt).toHaveValue("");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await u.click(await screen.findByRole("button", { name: /^Foto/ }));
    await u.click(await screen.findByRole("radio", { name: /amanecer en las sierras/ }));
    await u.type(await screen.findByLabelText(/Texto sobre la imagen/), "Gracias");
    // vuelve al paso 1: el alt ya está propuesto con la frase, la firma y la descripción de la foto del banco
    await u.click(screen.getByRole("button", { name: /Qué se publica/ }));
    expect(await screen.findByLabelText(/Texto alternativo de la foto/)).toHaveValue("Frase de Vivir Agradecidos: “Gracias” sobre un amanecer en las sierras");
    // lo escribe a mano: queda lo escrito aunque cambie la frase; «Proponer de nuevo» vuelve al automático
    await u.clear(screen.getByLabelText(/Texto alternativo de la foto/));
    await u.type(screen.getByLabelText(/Texto alternativo de la foto/), "Una foto mía");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await u.type(await screen.findByLabelText(/Texto sobre la imagen/), " y paz");
    await u.click(screen.getByRole("button", { name: /Qué se publica/ }));
    expect(await screen.findByLabelText(/Texto alternativo de la foto/)).toHaveValue("Una foto mía");
    await u.click(screen.getByRole("button", { name: /Siguiente: qué va en la pieza/ }));
    await u.click(await screen.findByRole("button", { name: /Siguiente: cuándo y enviar/ }));
    await u.click(await screen.findByRole("button", { name: /Enviar a aprobación/ }));
    await waitFor(() => expect(api.de("POST", "/publicar/a-aprobar")).toHaveLength(1));
    expect(api.de("POST", "/publicar/a-aprobar")[0].cuerpo).toMatchObject({ alt: "Una foto mía", salidas: null });
    await u.click(screen.getByRole("button", { name: /Volver al formulario/ }));
    await u.click(await screen.findByRole("button", { name: /Qué se publica/ }));
    await u.click(await screen.findByRole("button", { name: /Proponer de nuevo/ }));
    expect(screen.getByLabelText(/Texto alternativo de la foto/)).toHaveValue("Frase de Vivir Agradecidos: “Gracias y paz” sobre un amanecer en las sierras");
  });

  it("un reel no ofrece más salidas ni texto alternativo, y un borrador con salidas las retoma", async () => {
    instalarApi({ "GET /publicar/opciones": OPC, "GET /banco": [FOTO], "GET /recortes": [RECORTE] });
    montar("/publicar?canal=instagram&tipo=reel");
    expect(await screen.findByLabelText(/Texto de la pieza/)).toBeInTheDocument();
    expect(screen.queryByRole("group", { name: /Más salidas/ })).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Texto alternativo/)).not.toBeInTheDocument();
    cleanup();
    instalarApi({
      "GET /publicar/opciones": OPC,
      "GET /banco": [FOTO],
      "GET /publicaciones/b1": {
        id: "b1", usuario: "ana", canal: "facebook", estado: "borrador", titulo: "", texto: "Texto", propia: true, retomable: true,
        pieza: { canal: "facebook", texto: "Texto", imagen_url: FOTO.url, formato: "cuadrado", alt: "Alt guardado", borrador_id: "b1", salidas: [{ canal: "instagram", formato: "historia", encuadre: null, acercamiento: 1.5 }, { canal: "facebook", formato: null }] },
      },
    });
    montar("/publicar?borrador=b1");
    // un borrador abre en el paso 2: se vuelve al 1 para ver las casillas y el alt
    const u = userEvent.setup();
    await u.click(await screen.findByRole("button", { name: /Qué se publica/ }));
    const grupo = await screen.findByRole("group", { name: /Más salidas de esta misma pieza/ });
    expect(within(grupo).getByRole("checkbox", { name: /Instagram · Historia/ })).toBeChecked();
    expect(within(grupo).getByRole("checkbox", { name: /Instagram · Posteo/ })).not.toBeChecked();
    expect(within(grupo).getByRole("checkbox", { name: /Facebook · Posteo/ })).toBeDisabled(); // la principal
    expect(screen.getByLabelText(/Texto alternativo de la foto/)).toHaveValue("Alt guardado");
  });
});
