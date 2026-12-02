# Newsletter de la Fundación: formato real y cómo generarlo desde el bot

**De dónde sale (15/10):** Julián reenvió a Franco dos newsletters reales enviados por Perfit desde
info@viviragradecidos.org. Leídos en Gmail. Dos tipos distintos.

## Tipo 1 · Newsletter mensual ("Octubre: Una invitación a celebrar lo que es", 2/10/2026)

Columna de 600 px, fondo blanco, tipografía del cuerpo Arial/Lato, títulos en verde oscuro y
botones amarillos redondeados (los colores de la marca). Secuencia, de arriba abajo:

1. **Cabecera** (imagen 600×160): el mes en grande ("OCTUBRE") sobre foto de naturaleza + logo.
2. **Saludo** "Hola {Nombre}" (campo de Perfit) y **reflexión del mes**: 2 párrafos; el segundo
   arranca con "Brother David nos enseña que…" (síntesis, no cita textual).
3. **Preguntas para la reflexión personal**: 3 preguntas en negrita, con 🌼 delante.
4. Separador. **UN ENCUENTRO VIVENCIAL**: título, frase en negrita, imagen 600×207, texto corto y
   botón "RESERVÁ TU LUGAR".
5. Separador. **LA AGENDA DE {MES} · espacios para la práctica**: una tarjeta por actividad
   (3 en octubre), alternando imagen a izquierda y derecha (300×375): fecha en chico, **título**,
   descripción de una línea, y cuatro líneas con emoji: 📅 Fecha · 🕙 Horario · 💻 Modalidad ·
   🌿 Facilitan. Botón con verbo: "INSCRIBITE", "SUMATE AL CÍRCULO", "HACÉ UNA PAUSA".
6. **RECURSOS PARA PROFUNDIZAR ESTE MES** (imagen 600×207) y tres líneas con link:
   📖 Lectura: *título*, de Brother David · 🎧 Ecos (podcast): *título*, con X · 🧘 Meditación
   guiada: *título*, con X.
7. **Cierre**: una frase de deseo para el mes + "Gracias por ser parte de esta comunidad." +
   "Fundación Vivir Agradecidos".
8. Pie: íconos Facebook / Instagram / YouTube / Spotify, © 2026, desuscribirse, dirección.

## Tipo 2 · "Reviví" (episodios de Ecos; "Volver al cuerpo para volver a nosotros", 14/10/2026)

Mismo contenedor y pie. Secuencia:

1. Saludo "Hola {Nombre}," y **párrafo de encuadre** (2 oraciones sobre el tema) + "Hoy reunimos
   tres episodios de Ecos para mirar ese territorio desde distintas perspectivas:".
2. **Tres bloques de episodio**: título en mayúsculas azul oscuro a la izquierda, foto del
   invitado con marca ECOS a la derecha; párrafo de 2-3 oraciones que presenta al invitado y el
   tema (nombre en negrita cursiva); link al episodio.
3. Frase de cierre en mayúsculas ("TRES CONVERSACIONES PARA ELEGIR SEGÚN EL VÍNCULO QUE HOY
   NECESITE MÁS ATENCIÓN."), invitación a compartir, "¡Que lo disfrutes!", "Con cariño, Equipo
   de Vivir Agradecidos".

## Qué puede hacer el bot y qué no

- **Sí, hoy mismo**: redactar todo el texto de cada bloque a partir del corpus (reflexión del mes
  con la voz de Br. David, preguntas, textos de los episodios de Ecos, recursos con sus links
  reales). Ya lo hace en el chat; Beto y Julián lo pidieron esta semana.
- **Sí, con trabajo**: armar el HTML del newsletter con una plantilla propia (misma estructura,
  mismos colores, 600 px) y mostrar una **vista previa** en la app, con los campos editables
  (textos, qué foto va en cada tarjeta desde el banco, links de los botones). Salida: archivo
  HTML para pegar en Perfit (o en lo que lo reemplace) y vista previa en pantalla.
- **No**: mandar el email. Eso sigue en Perfit hasta que se decida el reemplazo (card de
  Decisiones). El bot deja el HTML listo y aprobado.

## Datos que el bot no tiene y hay que pedirle a quien arma el newsletter

Agenda del mes (actividades con fecha, horario, modalidad, facilitadores y link de inscripción),
imagen de cabecera y del encuentro, y los links de Perfit de cada botón. Los datos fijos de
facilitadores y actividades recurrentes (La Pausa de los Viernes, Círculo de Gratitud) van en la
card "Datos fijos de la Fundación" que Julián tiene que cargar.

## Propuesta de implementación (para decidir con Julián y Beto)

1. Canal nuevo **Newsletter** en el recuadro de publicar, con dos plantillas: *Mensual* y *Reviví*.
2. El chat genera los bloques de texto; el formulario pide lo que falta (agenda, fotos, links).
3. Vista previa HTML en la app; "Guardar como borrador", "Enviar a aprobación" como cualquier pieza.
4. Al aprobar: se guarda el HTML final en WordPress (biblioteca) o Drive y se avisa a quien lo
   pega en Perfit. Cuando haya reemplazo de Perfit con API, el mismo botón lo manda.

No se pudo guardar el HTML original de Perfit desde Gmail (bloqueo del navegador sobre los links de
seguimiento). Si hace falta el HTML exacto, Julián lo exporta desde Perfit ("exportar HTML").
