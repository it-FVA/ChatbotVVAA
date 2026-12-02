# Marca — Vivir Agradecidos

Elementos de marca para usar de forma consistente en la app, los emails y todo deliverable.

## Colores

| Uso | Hex | Muestra |
|---|---|---|
| **Acento / marca** (logo, botones, links, destacados) | `#F39C12` | naranja/ámbar |
| **Texto principal** | `#000000` | negro |
| **Fondo** | `#FFFFFF` | blanco |
| **Texto sobre botón** | `#FBFBFB` | casi blanco |

> Nota: el verde (`#2E6B4F`) que usé en los PDF de avance **no es de marca** — fue un color de trabajo. Los deliverables oficiales deberían ir con el ámbar `#F39C12`.

## Tipografía

**Arial** (según la configuración de marca actual). Para la web/app conviene una equivalente segura: Arial / Helvetica / sans-serif.

## Logo

- **Símbolo:** flor/mandala en ámbar con nudo blanco entrelazado en el centro.
- **Wordmark:** "vivir" en ámbar + "agradecidos" en negro (Arial bold, minúscula).
- Archivos en `marca/logos/`.

## Variables CSS (para la app)

```css
:root {
  --marca-acento: #F39C12;
  --marca-acento-hover: #d98a0f;
  --marca-texto: #000000;
  --marca-texto-suave: #444444;
  --marca-fondo: #FFFFFF;
  --marca-boton-texto: #FBFBFB;
  --marca-font: Arial, Helvetica, sans-serif;
}
```
