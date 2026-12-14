// (14/12) Los controles del encuadre del recorte vertical (EncuadreVertical; Encuadre.tsx es la grilla de nueve de las fotos).
import { render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import Encuadre, { mismoEncuadre, textoEncuadre } from "./EncuadreVertical";

describe("Encuadre del vertical", () => {
  it("cambia de cuadro entero a llenar la pantalla, con presets y deslizador", async () => {
    const onCambio = vi.fn();
    const { rerender } = render(<Encuadre valor={{ modo: "completo", x: 50 }} onCambio={onCambio} cuadro="https://wp/horizontal.jpg" />);
    expect(screen.getByLabelText(/Cuadro entero/)).toBeChecked();
    expect(screen.queryByRole("button", { name: "Izquierda" })).toBeNull();
    await userEvent.click(screen.getByLabelText(/Llenar la pantalla/));
    expect(onCambio).toHaveBeenLastCalledWith({ modo: "recorte", x: 50 });
    rerender(<Encuadre valor={{ modo: "recorte", x: 50 }} onCambio={onCambio} cuadro="https://wp/horizontal.jpg" />);
    expect(screen.getByRole("button", { name: "Centro" })).toHaveAttribute("aria-pressed", "true");
    await userEvent.click(screen.getByRole("button", { name: "Izquierda" }));
    expect(onCambio).toHaveBeenLastCalledWith({ modo: "recorte", x: 0 });
    fireEvent.change(screen.getByLabelText("Posición del encuadre"), { target: { value: "35" } });
    expect(onCambio).toHaveBeenLastCalledWith({ modo: "recorte", x: 35 });
    rerender(<Encuadre valor={{ modo: "recorte", x: 35 }} onCambio={onCambio} cuadro="https://wp/horizontal.jpg" />);
    expect(screen.getByText("35 %")).toBeInTheDocument();
    expect(screen.getByText(/Así sale, 9:16 \(al 35 %\)/)).toBeInTheDocument();
    expect(screen.getByAltText("Así sale el vertical")).toHaveStyle({ objectPosition: "35% 50%" });
  });

  it("sin cuadro de muestra lo dice y los controles siguen andando", async () => {
    const onCambio = vi.fn();
    render(<Encuadre valor={{ modo: "recorte", x: 100 }} onCambio={onCambio} cuadro={null} />);
    expect(screen.getByText(/Cuando el recorte se regenere/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Derecha" })).toHaveAttribute("aria-pressed", "true");
    await userEvent.click(screen.getByRole("button", { name: "Centro" }));
    expect(onCambio).toHaveBeenLastCalledWith({ modo: "recorte", x: 50 });
  });

  it("compara y nombra encuadres", () => {
    expect(mismoEncuadre(null, { modo: "completo", x: 10 })).toBe(true);
    expect(mismoEncuadre({ modo: "recorte", x: 50 }, { modo: "recorte", x: 50.4 })).toBe(true);
    expect(mismoEncuadre({ modo: "recorte", x: 50 }, { modo: "recorte", x: 60 })).toBe(false);
    expect(mismoEncuadre({ modo: "recorte", x: 50 }, null)).toBe(false);
    expect(textoEncuadre(null)).toBe("cuadro entero");
    expect(textoEncuadre({ modo: "recorte", x: 0 })).toBe("izquierda");
    expect(textoEncuadre({ modo: "recorte", x: 35 })).toBe("al 35 %");
  });
});
