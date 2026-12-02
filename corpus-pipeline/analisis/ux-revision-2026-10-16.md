# Revisión de UX/UI del bot — 16/10/2026

Recorrí todas las pantallas en local con un usuario de prueba con rol de aprobador (capturas en `ux-2026-10-16/`).
Punto de partida acordado con Franco: **la funcionalidad está completa; lo que falta es ordenarla.** Esto no propone
funciones nuevas: propone que las que hay se encuentren solas.

## Resumen en una línea
Hoy todo funciona, pero **las cosas están donde las fuimos poniendo, no donde la persona las busca**: "Mis recortes" escondido
en un filtro, el recuadro de publicar debajo de seis tarjetas, un formulario de publicar de 15 campos de corrido, y un
newsletter que no entra en la pantalla.

## Pantalla por pantalla

### 1. Barra lateral (todas las pantallas) — `01-chat-vacio.jpg`
Qué hay: Mis publicaciones · Newsletter · Panel admin · Nueva conversación (naranja) · Tus conversaciones · Salir. En las
subpantallas aparece arriba "Volver al chat".
- **Cuatro botones del mismo peso que son cuatro cosas distintas** (una lista, un editor, un panel y una acción). No se ve
  dónde estoy: el único indicio es que aparece "Volver al chat".
- **"Mis recortes" no existe como botón** (está como filtro adentro de Mis publicaciones). Franco no lo encontró: es el síntoma
  más claro.
- "Nueva conversación" naranja es correcto (es la acción principal), pero queda cuarto, debajo de tres pantallas secundarias.

### 2. Chat — `02-chat-fuentes.jpg`, `03-chat-recuadro-publicar.jpg`
- Las **tarjetas de fuentes** ocupan 150 px cada una; con 6, la respuesta del bot y el recuadro de publicar quedan separados
  por una pantalla entera. Cuando el bot dice "Abajo tenés el recuadro", el recuadro está dos scrolls más abajo.
- Los botones de recorte ("Pedir el recorte" / "Pedir en vertical") están **debajo de cada tarjeta**, no de la respuesta: por
  eso Franco apretó el de otra tarjeta. Es correcto que estén por tarjeta, pero la tarjeta que el bot propuso no se distingue
  de las demás.
- El placeholder del input es largo ("Escribí acá… (ej: 'estoy pensando una campaña…')"); bien para la primera vez, ruido después.

### 3. Recuadro / formulario de publicar — `03`, `04-publicar-imagen-diseno.jpg`, `05-publicar-vista-previa-botones.jpg`
Es la pantalla con más carga: canal, aviso del newsletter, modo, título, texto sobre la imagen, texto, buscador del banco,
grilla de 6 fotos, radio de elección, "otra imagen", firma, formato, publicar así, logo, posición del logo, tipografía, peso,
posición, alineación, vista previa, programar, aviso del modo, texto del rol, tres botones. **Más de 20 controles de corrido.**
- Lo que decide la persona cada vez es poco: canal, texto, foto, fecha, enviar. El diseño (8 selectores) casi siempre queda
  en default.
- Los avisos (modo simulado, "sos creador de contenido…", "para el email usá Newsletter") se repiten en cada recuadro y
  compiten con los botones.
- Los tres botones del final tienen el mismo tamaño; "Enviar a aprobación" naranja está bien, pero "Enviar a Instagram
  (simulado)" a la izquierda confunde: parece la acción principal y no manda nada.

### 4. Newsletter — `06-newsletter.jpg`
- Editor + vista previa en dos columnas, pero la app está en `layout="centered"`: la **vista previa queda cortada** a la mitad
  (se ve "Gracias por ser parte de… Fundación Vivir Ag"). Es la pantalla que más necesita ancho.
- El texto de arriba todavía dice «🌐 WordPress»; ahora se llama Blogpost (corregido en esta revisión).
- Buena estructura por bloques; el botón "✨ Redactar" queda gris hasta que hay tema, correcto.

### 5. Panel admin — `07-panel-admin.jpg`, `08-panel-clips.jpg`
- Cinco solapas claras. Registro con tarjetas legibles.
- **Clips es una lista de texto** (estado · formato · título · quién · fecha · link) sin las acciones que ya existen en
  Mis recortes (ver el video, publicar, borrar). Un aprobador debería poder hacer ahí lo mismo que la persona en Mis recortes,
  sobre los recortes de todos.

### 6. Mis publicaciones — `09-mis-publicaciones.jpg`
- Ocho filtros en un radio horizontal que **se parte en dos líneas**; "mis recortes" cae solo en la segunda línea y no es un
  estado como los otros siete, es otra cosa.
- "Todavía no mandaste ninguna pieza" aparece aunque haya recortes.

### 7. Transversales
- **Recargar la página o entrar por link (`?vista=…`) pide login de nuevo.** Es un límite de Streamlit (la sesión vive en la
  pestaña), pero en la práctica significa que no se puede mandar un link a una pantalla. La interfaz nueva fuera de Streamlit lo
  resuelve; mientras tanto, no prometer links.
- Nombres: "Mis publicaciones" guarda piezas de todos los estados (incluidos borradores y pruebas); "publicación" sugiere algo
  ya publicado.
- Encabezado (logo + "Búsqueda y armado fundados…") repetido en todas las pantallas; en las subpantallas ocupa un cuarto del alto
  sin aportar.

## Propuesta, en orden de valor por hora de trabajo

### Ahora (hecho en esta revisión, 16/10)
1. **Botón "🎬 Mis recortes" en la barra lateral**, abre directo la lista. Deja de ser un filtro escondido.
2. Newsletter: «WordPress» → «Blogpost» en el texto de arriba.

### Esta semana, sin cambiar de tecnología (Streamlit)
3. **Recuadro de publicar inmediatamente debajo de la respuesta del bot**, y las fuentes después, plegadas en un expander
   "📚 Fuentes (6)" que se abre con un clic. Cuando el bot propone una pieza, lo importante es el recuadro.
4. **Formulario de publicar en tres pasos** (expanders): "1 · Qué" (canal, título, texto) abierto; "2 · Foto y diseño" plegado,
   con los 8 selectores de diseño adentro y la vista previa; "3 · Cuándo y enviar" con fecha y los botones. Los avisos de modo y
   rol pasan a una sola línea arriba de los botones.
5. **Botones del final con jerarquía**: uno naranja ("Enviar a aprobación" para creadores / "Publicar" para aprobadores), los otros
   dos grises y más chicos; "simulado" como etiqueta, no como botón principal.
6. **Ancho**: `layout="wide"` con el chat limitado por CSS a ~900 px. Newsletter y Panel admin usan todo el ancho.
7. **Barra lateral agrupada**: arriba "➕ Nueva conversación" (naranja) y la lista de conversaciones; abajo un bloque
   "Mi trabajo" (📋 Mis piezas · 🎬 Mis recortes · ✉️ Newsletter) y, para aprobadores, "🛠 Panel admin · n". "Salir" al pie.
   Marcar la pantalla activa (botón primario o texto en negrita).
8. **Mis publicaciones → "Mis piezas"**, con solapas (como el panel) en vez de un radio de 8: Todas · Pendientes · Aprobadas ·
   Publicadas · Borradores · Rechazadas; "pruebas" dentro de Borradores. Los recortes salen de acá (tienen su pantalla).
9. **Panel admin → solapa Clips con tarjetas**, iguales a Mis recortes (video, abrir, publicar, borrar, reintentar), sobre los
   recortes de todos.
10. **Tarjetas de fuentes más compactas**: título + autor + tag en una línea, cita en dos, botones en una fila; y la tarjeta que
    el bot citó en su respuesta, resaltada.
11. Encabezado solo en el chat; en las subpantallas, solo el título de la pantalla.

### Después (con la interfaz nueva fuera de Streamlit, card "Salir de Streamlit")
- Sesión persistente (cookie): recargar no pide login; links a pantallas.
- Actualización en vivo de los recortes (hoy la tarjeta se refresca al mandar un mensaje).
- Vista previa del newsletter y del posteo con el ancho real de cada canal.

## Lo que NO cambiaría
- El circuito chat → recuadro → aprobación: es el corazón y funciona.
- Los nombres de los botones de recorte y de Publicar: ya los conoce el equipo (update log del 16/10).
- La vista previa de la imagen compuesta dentro del recuadro.
