// (14/12) La tira de cuadros y la portada del reel con la API simulada.
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { instalarApi } from "../pruebas/apiSimulada";
import Portada from "./Portada";

const TIRA = [1, 2, 3, 4, 5, 6, 7].map((i) => `https://wp/cuadro-${i}.jpg`);

describe("Portada del reel", () => {
  it("marca el cuadro del medio por defecto, elige uno con un clic y lo saca", async () => {
    const api = instalarApi({
      "POST /recortes/c1/portada": (cuerpo: unknown) => {
        const url = (cuerpo as { url: string | null }).url;
        return { ok: true, portada_url: url, portada_efectiva: url ?? TIRA[3] };
      },
    });
    const onCambio = vi.fn();
    render(<Portada id="c1" cuadros={{ tira: TIRA, horizontal: null }} portada={null} formato="vertical" editable onCambio={onCambio} />);
    const cuadros = screen.getAllByRole("radio");
    expect(cuadros).toHaveLength(7);
    expect(cuadros[3]).toHaveAttribute("aria-checked", "true"); // el del medio vale si no se eligió ninguno
    expect(cuadros[3]).toHaveTextContent("por defecto");
    await userEvent.click(cuadros[1]);
    await waitFor(() => expect(onCambio).toHaveBeenCalledWith(TIRA[1], TIRA[1]));
    expect(api.de("POST", "/recortes/c1/portada")[0].cuerpo).toEqual({ url: TIRA[1] });
    expect(screen.getAllByRole("radio")[1]).toHaveAttribute("aria-checked", "true");
    expect(screen.getAllByRole("radio")[1]).toHaveTextContent("portada");
    // volver al del medio
    await userEvent.click(screen.getByRole("button", { name: /Volver al cuadro del medio/ }));
    await waitFor(() => expect(onCambio).toHaveBeenLastCalledWith(null, TIRA[3]));
    expect(api.de("POST", "/recortes/c1/portada")[1].cuerpo).toEqual({ url: null });
  });

  it("sube una imagen propia y la muestra como portada", async () => {
    const api = instalarApi({ "POST /recortes/c1/portada/subir": { ok: true, portada_url: "https://wp/mia.jpg", portada_efectiva: "https://wp/mia.jpg" } });
    render(<Portada id="c1" cuadros={{ tira: TIRA, horizontal: null }} portada={null} formato="vertical" editable />);
    await userEvent.upload(screen.getByLabelText("Imagen de portada"), new File(["0123"], "mia.png", { type: "image/png" }));
    expect(await screen.findByAltText("Portada propia")).toHaveAttribute("src", "https://wp/mia.jpg");
    expect(api.de("POST", "/recortes/c1/portada/subir")).toHaveLength(1);
    // ningún cuadro de la tira queda marcado
    expect(screen.getAllByRole("radio").every((c) => c.getAttribute("aria-checked") === "false")).toBe(true);
  });

  it("sin tira avisa, y en solo lectura no hay botones", () => {
    instalarApi({});
    const { unmount } = render(<Portada id="c1" cuadros={null} portada={null} formato="vertical" editable />);
    expect(screen.getByText(/anterior a la tira de cuadros/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Subir una portada/ })).toBeInTheDocument();
    unmount();
    render(<Portada id="c2" cuadros={{ tira: TIRA, horizontal: null }} portada={TIRA[0]} formato="horizontal" editable={false} />);
    expect(screen.queryByRole("radio")).toBeNull();
    expect(screen.queryByRole("button", { name: /Subir una portada/ })).toBeNull();
    expect(screen.getByAltText(/Cuadro 1 de 7/)).toBeInTheDocument();
  });
});
