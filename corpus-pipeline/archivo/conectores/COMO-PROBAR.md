# Cómo probar la publicación sin riesgo

*Para Julián y Franco. Escrito el 23/9/2026.*

La herramienta puede mandar piezas a dos canales: **WordPress** (entradas del sitio, que además salen por el newsletter) e **Instagram** (@vivir.agradecidos). Cada canal tiene un **switch** con el que se decide cuánto poder tiene la herramienta. El switch lo cambia Franco; vos siempre podés ver en qué modo está.

## Los modos

| Modo | Qué hace | Riesgo |
|---|---|---|
| **apagado** | Nada. El canal no está disponible. | Ninguno |
| **simulado** | Arma la pieza tal cual saldría, te la muestra, y la anota en un registro. **No manda nada.** | Ninguno |
| **borrador** *(solo WordPress)* | Crea la entrada en WordPress **como borrador**. No se publica, no sale por newsletter. La ves en Entradas → Borradores, la corregís si hace falta, y la publicás vos con el botón de WordPress. | Un borrador feo, que se borra |
| **real** | Publica. En WordPress: sale la entrada y el newsletter. En Instagram: **lo ven los seguidores** (Instagram no tiene borradores). | El de siempre al publicar |

**Cómo arranca (acordado el 23/9):** WordPress en **borrador**, Instagram en **simulado**.

La regla en el código: si el modo no dice exactamente `real`, la herramienta no puede publicar, pase lo que pase. Un valor mal escrito cuenta como `apagado`.

## Qué significa cada modo para vos

**WordPress en borrador** es el circuito de trabajo, no una prueba. Es el diseño que pidió Beto: la herramienta escribe, una persona aprueba. El botón "Publicar" de WordPress es la aprobación. Podés usarlo desde el primer día con la Frase del día: el borrador es exactamente lo que va a salir por el newsletter, así que lo que revisás es lo que se manda.

**Instagram en simulado** significa que la herramienta te deja el posteo listo (imagen + texto) pero lo subís vos desde el teléfono, como hasta ahora: bajás la imagen, copiás el texto. Cuando tres o cuatro piezas simuladas hayan salido bien y sin corregir, pasamos a `real`, y la primera publicación por API la hacés vos, con Franco al lado, con una pieza que igual iba a salir.

## Las imágenes

Instagram no acepta archivos: pide una dirección pública de la imagen y la baja desde ahí. Por eso toda imagen pasa primero por la **biblioteca de medios de WordPress** (la misma de siempre, Medios en el panel). La herramienta la sube ahí y usa esa dirección para los dos canales. Cada imagen queda guardada con título, fecha, para qué pieza se usó y con qué etiquetas: en unos meses eso es el banco de imágenes de la Fundación, y se armó solo.

Si ya tenés la imagen en el sitio, podés pegar su dirección directamente.

## Cómo se ve el resultado

- **Simulado:** la herramienta muestra la pieza armada y dice "Simulado: no se mandó nada".
- **Borrador:** muestra el link para abrir el borrador en WordPress.
- **Real:** muestra el link de la publicación.

Todo queda anotado en un registro (`conectores/registro_publicaciones.jsonl`): fecha, canal, modo, quién, qué se mandó. Si alguna vez hay una duda de qué pasó, está ahí.

## Si algo sale mal

- **Un borrador quedó mal:** se corrige o se borra desde WordPress, como cualquier borrador. No pasó nada.
- **Se publicó algo por error en WordPress (modo real):** pasarlo a borrador desde el panel lo saca del sitio. El newsletter, si salió, ya salió: por eso WordPress arranca en borrador.
- **Se publicó algo por error en Instagram (modo real):** borrarlo desde la app de Instagram. Los seguidores con notificaciones lo vieron: por eso Instagram arranca en simulado y pasa a real solo con el criterio de arriba.
- **La herramienta dice "Faltan las claves":** avisarle a Franco. No es algo tuyo.
- **Cualquier otra cosa rara:** el registro dice exactamente qué se intentó; mandale a Franco la última línea.

## Para Franco: dónde está el switch

Dos claves, con el mismo nombre en los dos lados:

- En la app: `.streamlit/secrets.toml` del repo ChatbotVVAA, sueltas arriba de `[usuarios]`, igual que los interruptores del buscador.
- En los scripts: `clave.env` de fva-transcripcion.

```
PUBLICAR_WORDPRESS = "borrador"     # apagado | simulado | borrador | real
PUBLICAR_INSTAGRAM = "simulado"     # apagado | simulado | real
```

Para probar desde la terminal sin la app: `python conectores/probar_publicar.py` (sin más, muestra los modos; con `--wordpress`, `--subir` o `--instagram` hace una cosa según el modo; en `real` pide confirmar con `SI`).

**Criterio para pasar Instagram a real:** 3 o 4 piezas simuladas publicadas a mano sin correcciones + la primera pieza real con Franco presente + el token de Meta vigente (vence cada 60 días; el actual, ~22/11/2026).
