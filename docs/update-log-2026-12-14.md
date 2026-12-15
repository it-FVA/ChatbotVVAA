# update de la plataforma de contenidos · 14/12/2026

che, les cuento en qué estuve estos meses con la plataforma, porque fueron muchas cosas y creo que vale tenerlas todas juntas en un solo lugar. arrancamos el 24 de agosto y hoy ya tenemos la web andando con su api, la base de datos y pruebas automáticas que corren con cada cambio. abajo va todo lo que quedó hecho y en uso, y al final lo que necesitaría de ustedes para seguir avanzando.

## lo que hice

**el asistente**
- armé el buscador sobre el corpus de br. david, primero por palabras y después híbrido, por significado también. lo medí contra un set de 51 consultas validadas antes de prender cada cambio y pasó de 33 a 43 aciertos.
- el asistente ahora cita con precisión porque recibe el fragmento entero de cada fuente, responde en el idioma de la persona y marca sus traducciones. hay cuentas en inglés y alemán.
- cada fragmento sabe si es palabra directa de br. david, coautoría, cita o de un tercero. br. david sale primero y hay un interruptor de solo br. david al lado del cuadro de escribir.
- modo campaña. el asistente arma una campaña entera como carpeta con borradores por canal, conoce la guía de canales y mira las métricas para decir qué funcionó.
- engranaje con diez preferencias por usuario, y cuando le piden otra trae una cita distinta de las ya mostradas.
- pantalla de chat nueva. conversaciones agrupadas, respuesta en vivo con botón detener, fuentes plegables, pedir un recorte desde la fuente, pieza propuesta lista para diseñar, botones word y excel.

**el corpus**
- sumé reflexiones sobre la dignidad humana, material en alemán e italiano, los mensajes del papa león xiv en argentina y las 61 acciones de gratitud. saqué 28 duplicados y completé el autor de 910 documentos.
- hoy son 26.712 fragmentos. los 577 videos del canal están bajados en calidad original a drive.

**diseñar piezas**
- texto sobre la foto con recorte automático, velo, letra automática, firma y logo en cuatro versiones. formatos cuadrado, retrato, vertical e historia. color del texto a elegir.
- carruseles de 2 a 10 fotos, placas tipo carátula, hashtags aparte con contador.
- menú nuevo con chat, canales, campañas, proyectos, herramientas y equipo. instagram separado en posteo, reel e historia. facebook con historia también.
- esta última semana sumé plantillas de campaña con un diseño base por campaña, velo automático cuando el texto no se lee, encuadre con grilla para elegir qué parte de la foto entra, descarga en jpg, zonas seguras dibujadas en la vista previa y una pestaña para ver si se lee en la grilla.
- varios formatos de una vez. la pieza se escribe una vez, se marcan las salidas y van juntas a aprobación. y texto alternativo de la foto para accesibilidad, propuesto solo y enviado a instagram y facebook.

**aprobación y publicación**
- ya nadie publica directo. quien crea envía a aprobación, quien aprueba ve la vista previa, edita la fecha y aprueba o rechaza con nota. lo rechazado se corrige en el mismo lugar y vuelve.
- la cola saca cada pieza a su hora y no puede publicar dos veces. botón retirar para frenar algo aprobado antes de que salga.
- avisos por slack en cada paso, para aprobar, aprobada, rechazada, publicada con su link, falló.
- las salidas de una misma pieza se juntan en una tarjeta con aprobar las n o rechazar las n.

**los canales**
- instagram en real desde el 5 de octubre. posteos, historias, carruseles y reels con portada elegida. el token se renueva solo.
- facebook con posteos desde septiembre y, desde ayer, historias. la primera sale mañana con la frase del día.
- wordpress con blogpost desde la plataforma y la frase del día en la home cada mañana.
- puesta a punto del sitio. plugins de 65 a 16, spam eliminado, 77 páginas huérfanas resueltas, 68 páginas rehechas en elementor, ortografía corregida en 38 páginas y 1.388 entradas, velocidad en celular de 60 a 86. después seo, search console, texto alternativo en más de 1.300 imágenes y 137 duplicados afuera del índice.
- youtube en real desde noviembre, los recortes salen como short.
- newsletter con plantillas, editor por bloques y aprobación. el envío sigue manual por perfit. en perfit ordené la cuenta, borré 96 automatizaciones huérfanas y activé carrito abandonado, pago recibido y suscripción.
- whatsapp quedó como prototipo, arma el mensaje pero no lo envía.

**frase del día**
- calendario anual con 1.557 frases en la base y sin huecos hasta noviembre de 2027, con la validación de ustedes aplicada.
- sale todos los días desde el 3 de noviembre, sin fallas desde el 4. historia de instagram a las 7, mail a unos 2.200 contactos y desde mañana historia de facebook.
- los creadores pueden pedir cambio de frase o de foto y quien aprueba lo acepta desde solicitudes del equipo.
- la segunda historia con la práctica y el bloque de práctica en el mail ya están construidos, apagados hasta tener el diseño.

**recortes de video**
- recortes exactos de cualquier video del corpus, horizontal y vertical, con subtítulos generados desde la transcripción y editables. editor con línea de tiempo, quitar pausas, presets y atajos.
- biblioteca compartida, subir video propio de hasta 200 mb, portada del reel a elegir entre 7 cuadros y encuadre del vertical.

**banco de imágenes, proyectos y métricas**
- la carpeta banco de imágenes de drive se sincroniza sola a wordpress cada 15 minutos.
- proyectos como carpetas con permisos ver y editar, presencia y aviso de conflicto. cada campaña tiene objetivo y fechas y en métricas se compara contra las piezas sin campaña.
- métricas en gestión desde noviembre. captura cada hora de instagram, facebook, youtube, el sitio, perfit y el mail. por pieza alcance, vistas, guardados y compartidos. tabla de piezas una por una con plantilla, formato, autor, tema, hora y campaña. los links al sitio llevan utm por pieza. la métrica principal es guardados más compartidos por cada 100 alcanzados.

**administración e infraestructura**
- tres roles, gestión de usuarios, dashboard de uso y costo de ia, salud con 14 chequeos, vigía que avisa por slack si la api se cae y cuando vuelve.
- guía interactiva en cada pantalla y lenguaje sin jerga en toda la web.
- la app vieja de streamlit quedó dada de baja. web en vercel, api en render en plan pago para que no se duerma, un solo repositorio, esquema completo de la base con migraciones y chequeos automáticos.
- tienda con el plugin nuevo de oca, envío a domicilio y sucursal verificados.

## para poder seguir adelante necesitaríamos

- el mockup de lo común nos convoca para instagram y facebook, marcando qué es fijo y qué varía. con eso cargo la plantilla definitiva y la probamos.
- el diseño del mail de frase y práctica, y el de la segunda historia con la práctica. lo técnico ya está, solo falta cómo se ve.
- el manual de marca, aunque sea una versión corta con paleta, logo y tipografía, para cargarlo una vez y que todo salga igual.
- el texto final de gratitud en acción para armar su plantilla.
- la lista de procesos actuales de contenidos, para ver cuáles entran en la plataforma y cuáles no.
- una primera tanda de fotos al banco con la estructura que acordamos, para prender la búsqueda solo en el banco.
- y las decisiones que están en el tablero. si seguimos con perfit o cambiamos, por dónde va whatsapp, el nombre del asistente, el rediseño del sitio y qué hacemos con las convocatorias vencidas de la web.

cualquier cosa me dicen y lo vemos. gracias por el aguante de estos meses.
