# Plataforma de contenidos · qué está hecho al 14/12/2026

Resumen de todo lo que quedó implementado y en uso desde que arrancó el proyecto, el 24 de agosto de 2026, hasta hoy. Sale del diario de trabajo del repositorio (docs/HANDOFF.md). Está pensado para el equipo, no hace falta saber nada técnico para leerlo.

En números. 16 semanas de trabajo, unos 870 cambios subidos al repositorio, una web en chatbot-vvaa.vercel.app con su API, una base de datos con 22 tablas, 609 pruebas automáticas de la API y 151 de la web que corren en cada cambio.

Cómo leerlo. Cada sección es una parte de la plataforma. Adentro, lo hecho va en orden de tiempo, con el mes. Al final hay una lista de lo que existe pero está apagado o en prueba, y de lo que sigue.

---

## 1. El asistente (chat y buscador)

El chat conversa sobre el corpus de Br. David y arma piezas a partir de él.

**Septiembre**
- Búsqueda híbrida, por significado y por palabras exactas, con limpieza de fragmentos repetidos. Se prendió después de medir que nunca empeora.
- Un solo mensaje del sistema que gobierna al asistente, con las distinciones de la planilla de trabajo del equipo (22 pares) leídas en vivo.
- El asistente recibe el fragmento entero de cada fuente, antes solo los primeros 280 caracteres, y por eso ahora cita con precisión.
- Bloque de datos fijos de la Fundación (fechas, links) que se relee cada 10 minutos.
- Reglas de redacción. Lo propio se marca en el momento, no pide subir imágenes al chat, no da tutoriales de otras herramientas.

**Octubre**
- Línea de base del buscador medida contra un set dorado de 51 consultas validadas, y regla de medir todo cambio antes de prenderlo. Pasó de 33 a 41 aciertos de 50 con la búsqueda híbrida.
- Responde en el idioma de la persona, cita en el original y marca sus traducciones. Cuentas para las comunidades inglesa y alemana con interfaz y respuestas en su idioma.
- Fichas de persona en dos bloques, lo que dice el material y la síntesis del asistente. Pedidos directos como "analizame qué hay sobre X" buscan de una.
- Conteos reales del corpus para preguntas generales (cuántos documentos, de qué idioma).
- Botón Word debajo de cada respuesta larga y botón Excel cuando hay una tabla.
- Reranker ampliado con fusión en producción, 41 de 51 en el set dorado.
- Pantalla de chat nueva en la web. Conversaciones agrupadas, respuesta en streaming con botón detener, fuentes plegables con las citadas resaltadas, pedir un recorte desde la tarjeta de la fuente, pieza propuesta lista para Diseñar, papelera con deshacer.

**Noviembre**
- Procedencia. Cada fragmento sabe si es palabra directa de Br. David, coautoría, cita o de un tercero. Br. David sale primero y la tarjeta avisa cuando no es su palabra. Interruptor "Solo Br. David" al lado del cuadro de escribir. Medido, 43 de 51 sin perder precisión.
- Modo campaña. El asistente arma una campaña entera como carpeta con borradores por canal, conoce la guía de canales y tiene la herramienta "qué funcionó" que mira las métricas.
- La búsqueda consulta los vectores en la base de datos en vez de cargar un archivo grande en memoria. Mismos resultados, menos memoria en el servidor.
- Las herramientas del chat de distintas personas corren en paralelo.

**Diciembre**
- Engranaje "Cómo responde el asistente" con diez preferencias por usuario. Solo Br. David, autores, citas, idioma, canal por defecto, largo, fuentes, pregunta final, hashtags, modo campaña.
- Al pedir "otra" trae una cita distinta de las ya mostradas en la conversación, y se pueden pedir varias citas de un mismo libro.

## 2. El corpus

- Septiembre. Se sumó "Reflexiones sobre la Dignidad Humana". Se sacaron 28 documentos duplicados.
- Octubre. Material en alemán e italiano. Autores completados en 910 documentos desde el Inventario, los documentos sin autor pasaron de 49 % a 2,4 %. Las 61 Acciones de Gratitud entraron como artículo.
- Noviembre. Mensajes del Papa León XIV en Argentina. El corpus de la web se rehizo con la ortografía corregida del sitio. Facetas validadas por el equipo, que originó la decisión de priorizar a Br. David.
- Hoy el corpus tiene 26.712 fragmentos. Los 577 videos del canal están bajados en calidad original a Drive y hay un script para sumar videos nuevos de punta a punta (todavía sin corrida real).

## 3. Diseñar piezas

Donde se arma la pieza que después sale a cada canal.

**Septiembre y octubre**
- Texto sobre la foto. Recorte automático, velo, tamaño de letra automático, firma, formatos cuadrado, vertical e historia.
- Logos de la Fundación en cuatro versiones y seis posiciones, también foto con logo sin frase. Tipografía Raleway con tres pesos.
- Selectores de tipografía, posición y alineación. El formulario pasó a tres pasos, qué se publica, qué va en la pieza, cuándo y enviar.

**Noviembre**
- Menú nuevo. Chat, Canales, Campañas, Proyectos, Herramientas y Equipo. "Publicar" pasó a llamarse "Diseñar" y cada canal tiene su entrada.
- Instagram con tres entradas, Posteo, Reel e Historia, cada una con su formulario acotado.
- Carruseles de 2 a 10 fotos en Instagram y Facebook, con frase, firma y logo en cada foto, o cada foto con otra frase, sin frase o tal cual.
- El paso 2 arranca eligiendo foto o video. YouTube tiene el paso "Video" para elegir un recorte listo.
- Una prueba guarda el diseño completo y se puede retomar. Botones más claros, lenguaje sin jerga en toda la web.
- Las fotos grandes se reducen al abrirlas para no agotar la memoria del servidor.

**Diciembre**
- Formato retrato 1080 × 1440, el posteo nuevo de Instagram, también en carruseles.
- Color del texto a elegir, blanco, azul Fundación o negro, con fondo aclarado para texto oscuro.
- Hashtags en un campo aparte con contador, el asistente los propone.
- Placas tipo carátula, título con tamaño y negrita, texto debajo y firma, por placa en carruseles.
- Plantillas de campaña. Un diseño base con nombre por campaña, casi todo fijo y pocas variables. Selector en Diseñar con los controles plegados detrás de "Avanzado", "Aplicar plantilla" en la pieza, "Guardar como plantilla" y la pantalla Gestión → Plantillas. Quedó cargada una provisoria de "Lo común nos convoca" a la espera del diseño aprobado.
- Velo automático. Se mide el contraste donde cae el texto y si no alcanza se sube el velo, con aviso en pantalla.
- Encuadre con grilla de nueve posiciones y acercamiento, para elegir qué parte de la foto entra.
- Descarga de la pieza en JPG a 1080 y 2160.
- Zonas seguras de historia y reel dibujadas en la vista previa, botón para ver la pieza sola y pestaña "¿se lee en la grilla?" con la pieza a 128 píxeles.
- Varios formatos de una vez. La pieza se escribe una vez, se marcan las salidas, cada una se compone con su encuadre y van juntas a aprobación.
- Texto alternativo de la foto para accesibilidad, propuesto solo y editable, enviado a Instagram y Facebook donde lo aceptan.
- Facebook también ofrece historia en Diseñar.

## 4. Aprobación y publicación

- Septiembre. Pantalla Publicar con registro de lo publicado. Cola de publicaciones programadas que saca cada pieza a su hora, disparada cada 15 minutos desde un servicio externo.
- Octubre. Circuito de aprobación. Quien crea envía a aprobación, quien aprueba ve la vista previa, edita la fecha, aprueba y programa o rechaza con nota. Borradores. Registro de quién hizo qué. Todo pasado a la web con cola, registro, papelera y clips.
- Noviembre. Ya nadie publica directo, todo pasa por aprobación, incluido YouTube. La cola no puede publicar una pieza dos veces. Una pieza rechazada se corrige en el mismo lugar y vuelve al circuito. Compartir en Mis publicaciones y solapa Del equipo. Botón Retirar para sacar una pieza aprobada antes de que salga. Avisos al equipo por Slack, pieza para aprobar, aprobada, rechazada, cancelada, publicada con su link, falló al publicar.
- Diciembre. Las salidas de una misma pieza se juntan en una tarjeta de Aprobación con "Aprobar las N" o "Rechazar las N".

## 5. Los canales

**Instagram**
- Conectado en septiembre sin necesidad de revisión de Meta. En modo real desde el 5 de octubre. Primera prueba real del equipo el 8 de octubre.
- Posteos, historias, carruseles y reels. El token se renueva solo antes de vencer y Salud muestra el vencimiento.
- Diciembre. Los reels salen con la portada elegida. Conexión actualizada a la Graph API v27, la anterior vence en enero.

**Facebook**
- Conectado en septiembre a la página de la Fundación con token permanente. La app de Meta en modo Live desde el 5 de octubre, los posteos los ve todo el público. Primer posteo real desde el chat el 29 de septiembre.
- Historial completo de la página descargado, 8.998 posteos, con una planilla de los 100 de mayor alcance y una galería de las 50 fotos históricas para el banco.
- Diciembre. Historias de Facebook desde la plataforma, con prueba real el 14/12 y canal prendido para la Frase del día desde el 15/12.

**WordPress y el sitio**
- Blogpost desde la plataforma, en modo real desde noviembre. Frase del día publicada sola en la home cada mañana.
- Puesta a punto del sitio en noviembre. Plugins de 65 a 16, spam inyectado eliminado, 77 páginas huérfanas redirigidas o archivadas, tema Hello Elementor, 68 páginas con grillas viejas rehechas en Elementor, Elementor como único editor. Ortografía y estilo corregidos en las 38 páginas del menú y en las 1.388 entradas del blog, unos 7.300 reemplazos. Rendimiento con Jetpack Boost, móvil de 60 a 86 sobre 100. Arreglos de celular, videos al ancho, botones más grandes.
- Diciembre. Search Console conectado. SEO, lema y descripción de la portada, descripciones de unas 40 páginas, 12 páginas utilitarias fuera de Google, un solo título principal por página, ficha de Organización, sitemap limpio. Texto alternativo en más de 1.300 imágenes. Guía de citabilidad para los artículos. Saltos de diseño bajados a cero. Comentarios sin paginar para sacar 137 duplicados del índice.

**YouTube**
- En producción desde octubre con app de Google propia y token que no vence. Google cerró la revisión en noviembre y el canal está en real, los recortes salen como short.

**Newsletter y mail**
- Octubre. Canal Newsletter con plantillas mensual y "Reviví", redacción con el asistente, editor por bloques, cabecera armada sola con la foto y el título, recursos para profundizar, descarga del HTML y circuito de aprobación. El envío sigue siendo manual por Perfit.
- Auditoría completa de la cuenta de Perfit, 250 listas y 168 automatizaciones. Se borraron 96 automatizaciones huérfanas y se pausaron las sin uso, quedaron 9 activas. Se activaron carrito abandonado, pago recibido, recordatorio de pago pendiente y suscripción al newsletter.
- Noviembre y diciembre. La pieza de newsletter se ve completa para quien solo puede mirar. Aviso por mail y Slack al compartir una carpeta. Lista de Educación unificada con respaldo en Drive.

**WhatsApp**
- Prototipo en la plataforma. Arma el mensaje con imagen y texto y lo muestra como un chat. No se envía solo, está pendiente decidir por dónde.

## 6. Frase del día

- Octubre. Calendario anual en la plataforma. 578 frases importadas, repartidas en el año, mover, intercambiar, saltar, foto por día, rotación automática cuando se acaba el año, próximos 14 días, pendientes de validar.
- Mail por Perfit con envío escalonado desde la cola, lista de prueba y botón "Probar el mail de hoy".
- 2 y 3 de noviembre. Lanzamiento. Sale todos los días como historia de Instagram a las 07:00 y por mail a unos 2.200 contactos. Tarjeta "Mañana" con interruptores por canal, vistas previas, encolar y frenar. Los creadores pueden pedir un cambio de frase o de foto y quien aprueba lo acepta desde "Solicitudes del equipo". Solapa Diseño por frase.
- Noviembre. Planilla maestra única de frases con la validación del equipo aplicada, 388 validadas y 190 rechazadas, calendario sin huecos hasta noviembre de 2027. Se cargaron 979 frases de Grateful Living traducidas con su práctica del día, en total 1.557 frases en la base. Ortografía revisada con IA, 54 correcciones.
- Diciembre. Nueva validación aplicada, 399 validadas. Vista previa en formato historia. Historia de Facebook cada mañana. La campaña pasa a llamarse "Frase y Práctica del día". La segunda historia con la práctica sobre placa de color y el bloque de práctica en el mail están construidos y apagados a la espera del diseño.
- Sale sin fallas desde el 4 de noviembre. El mail de cada día termina cerca de las 11:30 por el tope de envío de Perfit.

## 7. Recortes de video

- Octubre. Recortes exactos de cualquier video del corpus, pedidos desde la tarjeta de la fuente o desde el chat, cortados desde el original en Drive y guardados en WordPress. Horizontal y vertical. Subtítulos quemados generados desde la transcripción, editables. Editor con tramo, estilo de subtítulos, quitar pausas largas, pedazos a conservar en una línea de tiempo con onda y miniaturas, zoom, atajos, presets. Publicación como reel o historia de Instagram, video de Facebook, short de YouTube, bloque de video en blogpost y en newsletter.
- Noviembre. Biblioteca compartida del equipo, solo lo que cada uno decide compartir. Descargar el recorte para editarlo afuera y subir un video propio de hasta 200 MB.
- Diciembre. Tira de 7 cuadros para elegir la portada del reel o subir una imagen propia. Encuadre del vertical, cuadro entero o llenar la pantalla a izquierda, centro, derecha o porcentaje, con vista previa.

## 8. Banco de imágenes

- Septiembre y octubre. Subida de fotos a la biblioteca de WordPress con etiquetas en el nombre. Búsqueda por formato según el canal. Páginas públicas de adjuntos desactivadas para que el banco no quede expuesto.
- Noviembre. La carpeta "Banco de Imágenes" de Drive se sincroniza sola a WordPress cada 15 minutos, etiquetas y formato salen del nombre del archivo, botón "Sincronizar ahora" en Configuración. Arreglado el duplicado de fotos cuando se tocaba un archivo en Drive.

## 9. Proyectos y campañas

- Octubre. Proyectos como carpetas para guardar conversaciones, recortes y piezas, vista tipo Drive, compartir con otra persona, "Compartidos conmigo".
- Noviembre. Permisos ver y editar en lo compartido. Presencia, se ve quién está editando o mirando y aviso de conflicto si alguien guardó antes. "Mover a campaña" para ordenar piezas sueltas.
- Diciembre. Cada campaña tiene objetivo escrito y fechas de inicio y fin, y en Métricas se compara contra las piezas sin campaña. Plantillas por campaña.

## 10. Métricas

- Noviembre. Métricas en Gestión. Captura cada hora de Instagram, Facebook, YouTube, el sitio por WordPress.com, Perfit y el mail de la Frase del día. Por cada pieza de Instagram, alcance, vistas, guardados y compartidos, las historias leídas cada hora mientras duran. Campañas con sus piezas y sus números. Asesor de campañas, un chat que mira los números y da un veredicto, con comparación contra los 28 días anteriores, tendencia, lo último que salió y lo que mejor anduvo.
- Diciembre. Tabla de piezas publicadas por tipo en cada red. La métrica principal pasa a ser guardados más compartidos por cada 100 personas alcanzadas. Tabla "Piezas una por una" ordenable con los atributos de cada pieza, plantilla, formato, fondo, autor, tema, largo, hora y campaña. Los enlaces al sitio llevan UTM con el id de la pieza y las visitas por pieza se leen del sitio.

## 11. Usuarios, permisos y administración

- Octubre. Tres roles, creador, aprobador y admin. Gestión de usuarios con lista blanca, alta con mail y Google, clave temporal. Papelera de conversaciones de 30 días. Dashboard con uso por persona, piezas, recortes y consumo de IA con costo estimado. Servicios y costos. Salud con 14 chequeos y qué hacer en cada uno. Configuración con registro de cambios. Secretos en un solo lugar fuera de los repositorios.
- Noviembre. Guía interactiva en pantalla con cartelitos, "¿Cómo se usa?" en cada pantalla. Vigía de la API cada 10 minutos que avisa por Slack si se cae y cuando vuelve. Avisos a un canal propio de Slack. Cuenta nueva creada en diciembre para una persona más del equipo.

## 12. Infraestructura

- Agosto a octubre. Primera versión como app de Streamlit. API propia en octubre y web nueva en React desplegada en Vercel con la API en Render, declarada definitiva el 22 de octubre.
- Noviembre. La app vieja dada de baja. Render en plan Starter para que la API no se duerma. Modelo único de pieza, registro único de canales, esquema completo de la base en el repositorio con migraciones numeradas, chequeo automático en cada cambio, lista única de variables de entorno, clave de permisos acotados para la cola, manejo global de errores. Un solo repositorio para la plataforma y el pipeline del corpus.
- Diciembre. Graph API de Meta actualizada a v27.

## 13. Tienda

- Noviembre y diciembre. Plugin nuevo de OCA configurado, envío a domicilio y a sucursal verificados en el carrito, Urbano pausado. Mails de carrito abandonado, pago recibido y recordatorio de pago en Perfit con remitente de la tienda.

---

## Existe pero está apagado o en prueba

- Frase y Práctica del día. Segunda historia y bloque del mail, apagados hasta el diseño aprobado. Ninguna frase programada hasta el 3 de enero tiene práctica cargada.
- Plantilla provisoria de "Lo común nos convoca", cargada y sin aplicar.
- Texto alternativo, enviado en las pruebas simuladas, falta una publicación real que lo confirme.
- "Buscar solo en el banco", apagado hasta que haya una primera tanda de fotos con la estructura acordada.
- WhatsApp, prototipo sin envío.
- Expansión de consulta y otras variantes del buscador que se midieron y no mejoraban, quedaron apagadas.
- Script para sumar videos nuevos al corpus, sin corrida real.

## Lo que sigue depende de otros

- Mockup de "Lo común nos convoca" para Instagram y Facebook, con qué es fijo y qué variable.
- Diseño del mail de frase y práctica, y de la segunda historia.
- Manual de marca para cargar paleta, logo y tipografía.
- Texto final de Gratitud en Acción y su plantilla.
- Decisiones abiertas en el tablero, reemplazo de Perfit, canal de WhatsApp, nombre del asistente, rediseño del sitio, convocatorias vencidas en la web.
