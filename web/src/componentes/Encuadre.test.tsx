// (15/12, Beto) La grilla de nueve y la barra de acercamiento: elegir una celda avisa el encuadre; la barra avisa en vivo o al soltar.
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import Encuadre, { ENCUADRES } from "./Encuadre";

describe("Encuadre", () => {
  it("ofrece las nueve posiciones, marca la elegida y avisa al elegir otra", async () => {
    const u = userEvent.setup();
    const onEncuadre = vi.fn();
    render(<Encuadre valor="centro" acercamiento={1} onEncuadre={onEncuadre} onAcercamiento={() => {}} />);
    const celdas = screen.getAllByRole("radio");
    expect(celdas).toHaveLength(9);
    expect(celdas.map((c) => c.getAttribute("aria-label"))).toEqual([...ENCUADRES]);
    expect(screen.getByRole("radio", { name: "centro" })).toHaveAttribute("aria-checked", "true");
    await u.click(screen.getByRole("radio", { name: "abajo derecha" }));
    expect(onEncuadre).toHaveBeenCalledWith("abajo derecha");
  });

  it("la barra de acercamiento avisa en vivo, o solo al soltar con alSoltar", () => {
    const enVivo = vi.fn();
    const { unmount } = render(<Encuadre valor="centro" acercamiento={1} onEncuadre={() => {}} onAcercamiento={enVivo} />);
    fireEvent.change(screen.getByRole("slider", { name: "Acercamiento" }), { target: { value: "2" } });
    expect(enVivo).toHaveBeenCalledWith(2);
    expect(screen.getByText("2.0×")).toBeInTheDocument();
    unmount();
    const alSoltar = vi.fn();
    render(<Encuadre valor="centro" acercamiento={1} alSoltar onEncuadre={() => {}} onAcercamiento={alSoltar} />);
    const barra = screen.getByRole("slider", { name: "Acercamiento" });
    fireEvent.change(barra, { target: { value: "1.5" } });
    expect(alSoltar).not.toHaveBeenCalled();
    fireEvent.pointerUp(barra);
    expect(alSoltar).toHaveBeenCalledWith(1.5);
  });
});
