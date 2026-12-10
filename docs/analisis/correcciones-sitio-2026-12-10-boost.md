# Correcciones al sitio viviragradecidos.org: CSS crítico de Jetpack Boost, B2 «regenerar» (10/12/2026)

Origen: diagnóstico `cls-escritorio-2026-12-10.md` (arreglo B). Franco pidió probar primero B2 (regenerar). **Lo único que cambió en el sitio por esta parte fue el clic en «Regenerar» en Jetpack → Boost** (lo dio la sesión coordinadora desde el Chrome de Franco). Ningún módulo de Boost se apagó ni se prendió. B1 (apagar el módulo) **no se aplicó**: queda para decisión de Franco.

## 1. Estado antes

Ver `correcciones-sitio-2026-12-10-boost/estado-antes.md` (módulos, puntajes del panel, y las tres copias tal cual del CSS crítico).

## 2. Qué cambió al regenerar

Boost sigue sirviendo **tres** CSS críticos (portada, entradas, páginas). Copias nuevas en `correcciones-sitio-2026-12-10-boost/critical-css-despues*.css`.

| Tipo | Antes | Después | Qué cambió |
|---|---|---|---|
| Entradas (`/fidelidad/`, `/morir-para-ser-yo/`) | 27.814 car. · md5 484b171b… | 27.818 · c8479490… | Una sola declaración reordenada (`word-wrap` → `overflow-wrap`). Es el mismo CSS |
| Páginas (gratitud, biografía, La Pausa) | 61.656 · 46be77bc… | 61.660 · c4736558… | Lo mismo: una declaración reordenada. Es el mismo CSS |
| Portada | 33.305 · 21d09ded… | 43.968 · 125842ab… | +10 KB. Cambia el orden y se agregan reglas |

Conclusión sobre lo generado: regenerar **no cambió** el CSS de entradas ni de páginas (4 caracteres de diferencia por un reordenamiento). Solo cambió el de la portada. El panel lo llama «5 archivos» (así dijo antes y después).

Se vació la caché de Elementor (MCP) y la de borde de WordPress.com (purga por MCP, `blog_id` 235490878) antes de medir, y se confirmó con curl sin caché que el HTML ya traía el CSS nuevo.

## 3. Medición después (Chrome en frío, red 4 Mbps/60 ms, 5 corridas por URL)

Las fuentes ya estaban en `optional` (parte A). CLS por corrida:

| Página | 1366×768 | 1920×1080 |
|---|---|---|
| `/temas/gratitud/` | 0,242 · 0,556 · 0,223 · 0,223 · 0,223 | 0,002 · 0,615 · 0,622 · 0,768 · 0,622 |
| `/hno-david-steindl-rast/biografia/` | 0,072 · 0,231 · 0,210 · 0,191 · 0,210 | 0 · 0,271 · 0,271 · 0,271 · 0,271 |
| `/la-pausa-de-los-viernes/` | 1,0 · 1,018 · 1,0 · 1,0 · 1,0 | 0 · 1,355 · 1,348 · 1,348 · 1,355 |
| `/fidelidad/` | 0,019 · 0 · 0 · 0,019 · 0 | 0 · 0,002 · 0,002 · 0 · 0 |
| `/morir-para-ser-yo/` | 0,046 en las 5 | 0 · 0,025 · 0,025 · 0,025 · 0,025 |

Para comparar con lo medido antes de tocar nada (misma red): gratitud 1366 daba 0,22 a 0,61; biografía 1920 daba 0,27 (+0,109 de fuente) en 4 de 5 corridas; La Pausa 1920 daba 1,0 en 3 de 5; `/fidelidad/` daba 0,198 a 0,217 (lo arregló la parte A); `/morir-para-ser-yo/` 1366 daba 0,046.

Lectura:
- **B2 no corrige gratitud, biografía ni La Pausa.** Siguen con saltos de 0,2 a 1,35, igual que antes (no mejora, tampoco empeora).
- Lo que se ve en `/fidelidad/` (de 0,2 a casi 0) es de la parte A (fuentes), no de B2.
- La primera corrida de cada tanda a 1920 da 0 o casi 0 en todas las páginas. No lo investigué: puede ser que la primera carga del tanda pinte más tarde (el mismo efecto de carrera de la sección 6 del diagnóstico). Se cuentan igual las otras cuatro.
- Se midieron 5 URL. No se midieron las dos entradas extra que pedía la orden más allá de `/fidelidad/` y `/morir-para-ser-yo/`.

## 4. PageSpeed de la portada en móvil

**No se pudo medir.** La API pública de PageSpeed contestó 429 (cuota diaria sin clave agotada) tres veces. El panel de Boost marca móvil 66 (escritorio 93) antes de regenerar; ese número es el de base. Para comparar hace falta una clave de la API de PageSpeed o apretar «Ejecutar prueba de velocidad» en el panel de Boost después de cada cambio.

Referencia de laboratorio ya medida (sección 8 del diagnóstico): apagar el CSS crítico y dejar el CSS bloqueante lleva el primer pintado de unos 0,3-0,5 s a unos 1 s, en laboratorio. No se midió la puntuación de PageSpeed de la portada en móvil con eso.

## 5. Qué quedó aplicado al final

- Regeneración de Boost: aplicada (solo cambió el CSS de la portada).
- Módulo de CSS crítico: **sigue activo**. B1 sin aplicar.

## 6. Rollback

- **Volver al CSS crítico de antes:** no hay forma segura de pegar a mano un CSS crítico en Boost: Boost lo guarda en su propia opción/archivos y lo vuelve a servir desde ahí. La vía de vuelta es regenerar otra vez (da el mismo resultado que el actual para entradas y páginas, y el de la portada puede variar un poco). Las copias de `critical-css-antes*.css` sirven de referencia para comparar, y para el caso de que Boost los borre, como material para reconstruirlo (por ejemplo, un snippet con `<style>` en `wp_head`, con OK de Franco, **no probado**).
- La portada: el cambio de +10 KB solo afecta a la portada. Si se nota algo en la portada, regenerar de nuevo, o apagar el módulo (que también quita el CSS de las demás).

## 7. Decisión que queda

El módulo de CSS crítico es el que causa el salto en gratitud, biografía y La Pausa. B2 no lo corrige porque Boost genera el mismo CSS para todas las páginas (y las páginas de Elementor llevan estilos propios que quedan afuera). Queda **B1: apagar el módulo**. Con el CSS bloqueante y las fuentes en `optional`, el CLS dio 0 a 0,007 en 5 páginas y en las 86 entradas de la muestra, a cambio de un primer pintado más lento. Antes de dejarlo hay que medir la portada en móvil (hoy 66 en el panel; la regla de la orden era no dejarlo si cae por debajo de 70, y ya está por debajo). **No lo apagué.**
