# Auditoría de la cuenta de Perfit de la Fundación (30/10/2026)

Cuenta `viviragradecido`, usuario administracion@. Leída desde el Chrome de franco@ el 30/10/2026 entre las 14:00 y las 15:30, sin modificar, borrar ni activar nada. Cada fila dice en qué pantalla se vio el dato. Lo que no se vio en pantalla está marcado como supuesto.

Para el equipo: el Automation «Frase del Dia (CORPUS)» es el que usa la plataforma nueva del chatbot para la Frase del día por mail. No se toca. Todo lo demás son propuestas y las aprueba Franco una por una (lista numerada al final).

## Resumen en diez líneas

1. Hay **168 automations**: 13 activos y 155 pausados. De los 13 activos, 7 mandan mails de verdad y 6 están activos pero no mandan nada (filtro de producto que no coincide o formulario sin suscripciones).
2. De los 155 pausados, **96 son de WooCommerce** (la tienda vieja del sitio) y la integración de WooCommerce ya no figura en Integraciones: son disparadores huérfanos. Otros 50 son de Tiendanube para talleres, retiros y clubes ya pasados.
3. El Automation viejo **«Automatizacion frase del dia»** mandó la Frase del día todos los días hasta el **8/7/2026 a las 6:02** (490.884 envíos en el último año) y está pausado desde entonces. La lista que usaba es, con casi seguridad, «Frases del Dia-activos» (3.144 contactos). Eso contesta la pregunta de Julián sobre la lista.
4. **Tienda:** faltan 3 pasos del onboarding: carrito abandonado, remarketing de visita y formulario en la tienda. Los dos automations de carrito y remarketing ya existen, pausados y con el mail armado por Perfit. Se recomienda activar solo carrito abandonado hasta diciembre.
5. **Contactos:** 28.900 totales, 22.552 activos, 3.039 desuscriptos, 2.999 rebotados. El plan cuenta los habilitados (22.601 de 25.000). **Ojo:** el «de 28.900 a 22.599» que anotamos el 26-29/10 no fue depuración, son dos números distintos que siempre estuvieron (totales vs. habilitados). La base total no bajó.
6. **Listas:** 250. Nueve son copias completas de toda la base de 2023 (de 11.600 a 25.285 contactos cada una), 47 son del Programa Presencia / Sos Vos / Bienestar en Red (49.086 contactos sumados), 17 tienen un solo contacto, 58 tienen diez o menos, 16 son de donantes partidas por mes o por monto.
7. Julián ya creó 6 listas «Histórico OCT/2026» (26/10) y 2 de donantes (20/10 y 13/4): es el trabajo de unificación en curso.
8. **Integraciones:** activas Tiendanube y Custom Triggers. Webhooks sin activar. No hay WooCommerce ni WordPress. Lead Ads no se pudo leer.
9. **Plan:** 25.000 contactos, envíos ilimitados, ARS 156.663,50 por mes con 50 % de descuento (precio de lista ARS 313.327), tarjeta Visa 6654, próxima acreditación 2/11/2026. Sin avisos de límite ni deuda. El precio sube todos los meses (ARS 138.218 en mayo, 156.663 en octubre).
10. **Envíos del mes:** 25.541 en 30 días, 22.531 de ellos del newsletter de octubre a toda la base. Aperturas 22 %, rebotes 0,10 %, desuscripciones 0,16 %, 0 spam.

Dos cosas que no se esperaban: la cuenta comparte remitentes y listas con Programa Presencia, Sos Vos, Bienestar en Red y Buenos Aires Aprende (dos dominios con la autenticación pendiente), y hay un usuario Administrador «Storeadmin» con mail storeadmin@storeadmin.com activo hace 2 días.

## 1. Automations

Pantalla: Automations → Todos, período «Últimos 90 días» (1/8 al 29/10, es el máximo que ofrece el selector). Para cada activo se abrió Reglas y Actividad → último trimestre. Iniciados = veces que el disparador arrancó. Envíos = mails que efectivamente salieron. Los 88 iniciados que se repiten en todos los de «compra completada» de Tiendanube son las mismas 88 compras pagadas del trimestre: cada compra arranca todos los automations de ese tipo y después el filtro de producto deja pasar o no.

### 1.1 Activos (13)

| Automation | Disparador (Reglas) | Actividad 90 días (iniciados / envíos / aperturas) | Último inicio | Veredicto | Propuesta |
|---|---|---|---|---|---|
| Frase del Dia (CORPUS) | Custom trigger `frase_del_dia_corpus`, sin espera, asunto «Frase del día · ${fecha_texto}», preheader ${frase} | 3 / 3 / 1 en el trimestre (1 / 1 / 1 en 30 días: la prueba de Franco del 29/10 13:49 a franco@) | 29/10/2026 | Se usa (es el de la plataforma nueva) | Dejar como está |
| Bienvenida Circulo de Gratitud | Suscripción a formulario «Circulo de Gratitud», no repetir por 7 días | 87 / 87 / 64 | 30/10/2026 14:35 | Se usa | Dejar |
| Yoga con Pilar - 2026 | Contacto añadido a lista «Yoga con Pilar» (no cuenta importaciones) | 77 / 77 / 60, 1 venta | 26/10/2026 | Se usa | Dejar |
| Bienvenida a La Pausa de los Viernes | Suscripción a formulario «La Pausa de los Viernes» | 42 / 42 / 20 | 30/10/2026 15:13 | Se usa | Dejar |
| La Espiral de la Vida - Noviembre 2026 | Tiendanube compra completada + filtro producto, sin espera | 88 / 41 / 37, 2 ventas | 25/10/2026 | Se usa (41 inscriptos recibieron el mail) | Dejar hasta que termine el taller. Después pausar |
| Club de Lectura: El Padrenuestro (Libro + Encuentros) | Tiendanube compra completada + filtro producto | 88 / 16 / 12 | 25/10/2026 | Se usa (16 mails) | Dejar hasta que termine el club |
| Bienvenida al Mes de la Gratitud | Suscripción a formulario «Mes de la Gratitud» | 2 / 2 / 2 | 5/8/2026 | Se usó en agosto, hoy no entra nadie (formulario con 0 suscripciones en el último mes) | Pausar hasta el Mes de la Gratitud 2027 |
| Recordatorio de pago pendiente | Tiendanube compra iniciada, espera 5 min, filtro medio de pago (una opción) + CVU de Pago Nube | 88 / 0 / 0 | 25/10/2026 | Activo pero nunca manda: el filtro de medio de pago no coincide con ninguna compra | No se puede saber si está mal configurado sin abrir el filtro. Preguntar a Julián qué medio de pago eligió. Si no se usa Pago Nube por transferencia, pausar |
| Abuelos y Nietos - taller grabado TN | Tiendanube compra completada + filtro producto, espera 15 min | 88 / 0 / 0 | 25/10/2026 | Activo pero no manda: nadie compró ese producto en 90 días | Pausar (o borrar si el taller grabado ya no se vende) |
| MIRAR A UN HIJO - Taller en Vivo | Idem, espera 2 min | 88 / 0 / 0 | 25/10/2026 | Activo pero no manda. Taller en vivo ya pasado (lista «Mirar a un Hijo» es de marzo 2025) | Borrar |
| Poder la Gratitud 2026 Asicrónico | Idem, sin espera | 88 / 0 / 0 (1 apertura vieja) | 25/10/2026 | Activo pero no manda en 90 días | Pausar. Si el asincrónico sigue a la venta, dejar |
| TALLER GRABADO DEJAR TU HUELLA EN EL MUNDO | Idem, espera 1 min | 88 / 0 / 0 | 25/10/2026 | Activo pero no manda | Pausar |
| Suscripción Anfitriones - Mail Bienvenida | Suscripción a formulario «Programa de Anfitriones» | 0 / 0 / 0 | nunca en el trimestre | No se usa: formulario con 0 suscripciones en el último mes | Pausar (el formulario sigue publicado, se reactiva si vuelve a abrir la inscripción) |

### 1.2 Pausados que importan (leídos uno por uno)

| Automation | Disparador | Qué se vio | Veredicto | Propuesta |
|---|---|---|---|---|
| Automatizacion frase del dia | «Fecha de cumpleaños» (en realidad un disparador recurrente diario, Perfit muestra «Próximo envío: 31/10 7:00»), no repetir por 23 h, paso «Buscar la frase del día o abortar si no hay una», remitente Vivir Agradecidos info@, asunto «Frase del día» | Actividad últimos 12 meses: **567.842 iniciados, 490.884 envíos, 221.704 aperturas, 734 clicks**. Último inicio 8/7/2026 6:02. En el trimestre: 0 iniciados y 761 aperturas tardías | Era la Frase del día diaria por mail hasta el 8/7/2026. Pausado desde entonces | Dejar pausado hasta que la plataforma nueva mande la frase una semana entera. Después borrar, con el contenido exportado antes (tiene el diseño del mail viejo) |
| Copia de RSS feed | `recurring.daily.6am`, misma obtención de datos y mismo mail que el anterior | 0 / 0 / 0 en 90 días, «Próximo envío: -» | Copia de trabajo del anterior. No se usa | Borrar |
| Pausa de los viernes 2026 | `recurring.weekly`, viernes 17:00, asunto «Nos volvemos a encontrar en La Pausa de los Viernes!» | 0 / 0 / 0 en 90 días. Pausado | No se puede saber si lo pausaron a propósito. Hoy La Pausa se manda como campaña (Círculo de Gratitud / Octubre, 1.012 envíos) | Preguntar a Julián. Si la campaña manual lo reemplazó, borrar |
| Carrito abandonado | Tiendanube carrito iniciado, no repetir 2 días, espera 3 h, filtro «no completó la compra», productos sugeridos, asunto «${contact.first_name} ¡Estos productos te siguen esperando! 🛒» | 0 / 0 / 0. Pausado. Creado por Perfit con el onboarding | Listo para activar | Activar hasta diciembre (ver sección 2) |
| Remarketing de visita | Tiendanube visita finalizada, filtro visitó un producto, espera 4 h, filtro sin compra en 24 h | 0 / 0 / 0. Pausado | Listo para activar | No activar (ver sección 2) |
| Suscripción al newsletter - Agregar a lista Boletín | Tiendanube suscripción a newsletter, espera 1 min, paso «Actualizar las listas del contacto», sin envío de mail | 0 / 0 / 0. Pausado | Es el que pasaría los suscriptos del popup de la tienda a la lista Boletín. Pausado, así que hoy esos contactos quedan solo en «Contactos de Tienda Nube» | Preguntar a Julián si quiere que los suscriptos de la tienda entren al Boletín. Si sí, activar |
| [PERFIT] Agradecimiento por compra | Tiendanube compra completada + filtro producto, 7 días, espera 15 min | 0 / 0 / 0. Pausado | Plantilla de Perfit con filtro de producto que nunca se configuró | Borrar (hay 12 copias por producto que hacen lo mismo) |
| Pago recibido con éxito | Tiendanube compra completada, sin filtro, sin espera, asunto «¡Ya recibimos tu pedido y procesamos tu pago!» | 0 / 0 / 0. Pausado | Mail genérico post-compra. Es el único que serviría para libros sin crear uno por producto | Activar hasta diciembre (ver sección 2) |
| Noche de la Gratitud 2026 | Tiendanube compra completada + filtro producto | 0 / 0 / 0. Pausado | Evento pasado | Borrar |

### 1.3 Los otros 146 pausados, por familia

Pantalla: la misma lista de Automations. Todos con 0 / 0 / 0 en 90 días.

| Familia | Cantidad | Qué son | Veredicto | Propuesta |
|---|---|---|---|---|
| «Compra de producto NNNN …» (WooCommerce, producto específico) | 79 | Un automation por producto de la tienda WooCommerce del sitio: talleres 2022-2024, retiros 2023-2024, constelaciones, donaciones ($0, $100-5000), PPE, PVC. Incluye 2 con «xxxx» en el id y 6 duplicados (11057 ×2, 8511 ×2, 9172 ×2, 10138 + copias) | No se usan: la integración WooCommerce no existe más en la cuenta, no pueden dispararse | Borrar los 79 |
| «Agradecimiento por primera compra» (1), (2), (3), (4) y «Copia de … (4)» (WooCommerce) | 5 | Cinco versiones del mismo mail de primera compra | Idem | Borrar los 5 |
| Opinión y recupero (WooCommerce): Cupon descuento comprador, Mail comprador recurrente, Pedido de opinión, Pedido de opinión de productos Custom, Recupero de cliente dormido | 5 | Plantillas de Perfit sobre WooCommerce | Idem | Borrar los 5 |
| Otros WooCommerce: producto 11456, RETIRO compasión Individual, TALLER ONLINE DEJAR TU HUELLA, Compra de taller 11339 ×3, copias | 7 | Idem | Idem | Borrar |
| Tiendanube «primera compra + filtro producto» de talleres, retiros, clubes 2024-2026 ya pasados (taller grabado TN ×15, Club Bitácora ×3, Club de Lectura ×8, Retiros ×10, Poder de la Gratitud ×2, Constelaciones 2025, Maritchu, Noche de la Gratitud, etc.) | 50 | Un automation por producto de Tiendanube. Disparador vigente, pero el producto ya no se vende o el evento pasó | No se usan (0 en 90 días). Si un taller grabado sigue publicado en la tienda, su automation sí tiene sentido | Preguntar a Julián cuáles productos siguen a la venta. Borrar el resto. Los «taller grabado TN» (15) son los únicos con chance de seguir vivos |
| Formulario Perfit: Danzar la Vida Bienvenida, Joaquín Grehan 4 de julio 2026, La Música del Silencio ×3, Noche de la Gratitud Streaming | 6 | Bienvenidas de eventos ya hechos | No se usan | Borrar (los formularios asociados también, ver sección 3) |

Lo que no se puede saber desde la pantalla: cuáles de los 50 productos de Tiendanube siguen publicados. Hay que cruzarlo con el panel de Tiendanube o preguntarle a Julián.

### 1.4 Qué falta crear

- Nada para la Frase del día: el Automation CORPUS está completo.
- Si se activa el canal mail de la plataforma nueva, no hace falta otro.
- Para la tienda, no crear nada nuevo: los dos genéricos ya existen (carrito abandonado y Pago recibido con éxito). Ver sección 2.

## 2. Tienda (tienda.viviragradecidos.org, Tiendanube)

Pantalla: Home → «Finalizaste 6 de 9 tareas» → Continuar tareas. Se abrió cada tarea.

| Paso del onboarding | Estado en pantalla | Qué hace | Para una tienda chica de libros hasta diciembre |
|---|---|---|---|
| 1. Integra tu tienda | Completado | Conexión con Tiendanube | Hecho |
| 1. Configuración de tu marca | Completado | Logo, colores y tipografía para los mails de automations | Hecho |
| 1. Registra un remitente | Completado | Remitente autenticado | Hecho (13 remitentes, ver sección 4) |
| 2. Recupera carritos abandonados | **Pendiente** | Activar el automation «Carrito abandonado» (ya existe, pausado): mail 3 h después de dejar un producto en el carrito sin comprar | **Sí, activar hasta diciembre.** Es el único que puede traer ventas de libros antes de Navidad con cero trabajo. Pausar o borrar en enero cuando los libros pasen a El hilo de Ariadna |
| 2. Remarketing de visita | **Pendiente** | Activar «Remarketing de visita» (ya existe, pausado): mail 4 h después de mirar un producto sin comprar | No. Para una tienda de 1.097 sesiones al mes y 190 identificadas es ruido para el contacto. Marcar como completada sin activar |
| 2. Recupera pagos pendientes | Completado | «Recordatorio de pago pendiente» activo | Activo pero con 0 envíos en 90 días por el filtro de medio de pago (ver 1.1). Revisar el filtro o dejarlo así |
| 3. Inserta un formulario en tu tienda | **Pendiente** | Popup o pie de página de suscripción en la tienda | No hace falta: Tiendanube ya tiene su propio formulario de newsletter y Perfit lo recibe por el disparador «Suscripción a newsletter». Marcar como completada |
| 3. Activa un automation de bienvenida | Completado | Hay bienvenidas activas (Círculo de Gratitud, Pausa, Yoga) | Hecho |
| 3. Envía una campaña a tu audiencia | Completado | Newsletter mensual | Hecho |

Dashboard → Tienda, últimos 30 días: ventas asistidas ARS 216.945 (4 ventas, 14 % de los ingresos de la tienda), todas por campañas, automations ARS 0. Sesiones 1.097, identificadas 190.

Además, para la venta de libros hasta diciembre, conviene activar «Pago recibido con éxito» (mail genérico de confirmación, sin filtro de producto). Hoy ningún comprador de libros recibe mail de Perfit después de pagar, porque todos los activos tienen filtro de producto de talleres.

Solo hasta diciembre: carrito abandonado, pago recibido con éxito, recordatorio de pago pendiente. En enero, cuando los libros pasen a El hilo de Ariadna, se pausan los tres y se evalúa si Tiendanube sigue conectada.

## 3. Bases, listas y formularios

Sin tocar nada: Julián está en el medio de la depuración. Todo lo de acá es propuesta para él.

### 3.1 La foto de hoy

| Dato | Valor | Pantalla |
|---|---|---|
| Contactos totales | 28.901 | Audiencia → Contactos (28.900 en Dashboard → Contactos) |
| Activos (habilitados) | 22.552 | Contactos con filtro estado = activo |
| Desuscriptos | 3.039 | Contactos con filtro estado = desuscripto |
| Rebotados | 2.999 | Contactos con filtro estado = rebotado |
| Inhabilitados en total | 6.349 (22 %) | Dashboard → Contactos |
| Contactos utilizados para el plan | 22.601 de 25.000 | Dashboard y Plan |
| Con interacción reciente | 7.312 (25 %) | Dashboard → Contactos |
| Dormidos | 11.868 (41 %) | Dashboard → Contactos |
| Sin actividad nunca | 3.371 (12 %) | Dashboard → Contactos |
| Nuevos en 30 días | 37 | Dashboard → Contactos |
| Listas | 250 | Audiencia → Listas |
| Formularios | 17 | Formularios |

**Corrección a lo anotado el 26-29/10:** el plan cuenta solo los habilitados (22.601), y el total de la cuenta sigue en 28.900. La variación de totales en 30 días fue 0,08 %. No hubo una baja de 6.300 contactos: eran dos números distintos de la misma pantalla. Las 261 → 250 listas sí es depuración real de Julián (la notificación «Unión de listas finalizada» es de hace 3 meses, las listas «Histórico OCT/2026» son del 26/10).

### 3.2 Las listas, por familia (250)

Listado completo con contactos, actividad, inhabilitados y fecha de creación en el anexo al final. Por año de creación: 10 de 2020, 12 de 2021, 28 de 2022, 94 de 2023, 56 de 2024, 17 de 2025, 33 de 2026.

| Familia | Cantidad | Ejemplos (contactos) | Propuesta para Julián |
|---|---|---|---|
| Copias de toda la base (2023) | 9 | todos los contactos (25.285), todos los contactos 1-12 (23.946), Todos los contactos 29/09 (23.287) y sus mitades p01 y p02 (11.600 a 12.000 cada una) | Borrar las 9. Son volcados de noviembre y diciembre de 2023. Perfit ya tiene «todos los contactos» como filtro, no hace falta una lista. Borrar la lista no borra los contactos |
| Segmentos automáticos de Perfit | 15 | Contactos sin actividad (14.991), inutilizables (14.587), con actividad (6.311) y sus tres niveles, Contactos nuevos (245), Compradores 1 a 8 | No se borran, los mantiene Perfit. Sirven para la limpieza: «Contactos inutilizables» (14.587: 6 meses sin actividad y más de 5 mails recibidos) es el candidato a desuscribir si hiciera falta bajar de plan |
| Listas de integraciones | 4 | Contactos de Tienda Nube (739), Compradores de Tienda Nube (649), Contactos de WooCommerce (20), Contactos CustomTriggers (0) | Dejar las dos de Tiendanube. La de WooCommerce (2021, 20 contactos) y la de CustomTriggers (0) se pueden borrar si Perfit lo permite |
| Frase del día | 3 | **Frases del Dia-activos (3.144, 43 % actividad, 28 % inhabilitados, creada 8/5/2020)**, formulario «Frase del día» (2.911 suscripciones, 10 en el último mes), Intersección de Frases del Dia-PPE (19) | **Esta es la lista para `PERFIT_LISTA_FRASE`**, salvo que Julián diga otra. 28 % de inhabilitados dentro de la lista: la plataforma solo manda a activos, así que mandaría a unos 2.260. Borrar la intersección |
| Programa Presencia, Sos Vos, Bienestar en Red (docentes, certificados, PPE, PVC, escuelas) | 47 | Total Presencia (6.342), total presencia BBDD vaovao (6.213), PPE FEB 2024 (5.863), Sólo PPE sin PVC (5.857), Docentes Presencia (3.789), Educación (2.855), 11 listas de Certificados 2020-2023, A_6/6 y B_2/10 ×4, Sos Vos ×5 | Son de otro programa que comparte la cuenta. Preguntar a Beto si Presencia sigue usando Perfit. Si no, decidir juntos: son 49.086 contactos sumados (con repetidos) y la actividad es del 4 % al 16 % |
| Julián, octubre 2026 (unificación en curso) | 8 | TIENDA NUBE compradores históricos (770), RETIROS históricos interesados (674), JOAQUIN GREHAN Histórico (360), TALLERES ONLINE Históricos (156), CONSTELACIONES Histórico (116), DONANTES activos (27), DONANTES bajas (8), Facilitadores 2026 (9) | Dejar. Son el resultado de la depuración. Preguntar qué listas fuente ya fusionó para borrarlas |
| Segmentaciones por apertura de 2024 | 6 | Aperturas 08/04 (4.880) y sus tres niveles, Lectores de mails (4.846), Activos 9/2023-2024 (2.253) | Borrar: eran fotos de abril y agosto de 2024, los segmentos automáticos de Perfit hacen lo mismo hoy |
| Campañas de Lead Ads 2021 | 3 | Campaña Confiar (4.917, 5 % actividad), Campaña Detenernos (505), Campaña Responder (429) | Borrar. Son de 2021 con actividad del 5 % al 17 % |
| Eventos y talleres 2020-2023 (links a zoom, follow up, inscriptos, totales) | ~70 | Evento Cosecha (352, 2020), Yuimaaru ×6 (2022), Link a zoom ×5 (2022), Follow up ×4, Intensamente ×3, ronda de hermanos ×4, envejecer ×3, Estrés y bienestar ×2, etc. | Borrar las de 2020-2022 (50 listas). Las de 2023 revisar con Julián: algunas son fuente de las «Histórico OCT/2026» |
| Donantes partidas por mes o monto (2020-2022) | 13 | Donantes ARS 500, 600, 1000, 1200, 1500, Donantes septiembre, oct-nov, dic-ene, junio, julio, Feb-Marzo-Abril, feb-mar 22 | Borrar las 13 ahora que existen DONANTES activos OCT/2026 y Donantes Mensuales 2026 |
| Listas de una sola persona | 17 | Fabiana Fondevila, joaquin grehan, jack smart, guillermo taylor, Golletti, Ana Garcia, etc. (todas de 2023-2024) | Borrar las 14 con nombre propio (las otras 3 son segmentos automáticos). Para mandar a una persona no hace falta una lista |
| Pruebas | 2 | PRUEBA PERFIT (111, junio 2024), lista prueba de campaña (10, 2023) | Borrar |
| Equipos | 9 | Equipo Interno (31), Equipo Vivir Agradecidos (11), Equipo Comunicación (7), Equipo Operaciones ×2, Equipo de marketing, Operaciones VA, Colaboradores VA, Equipo Presencia | Unificar en una («Equipo Interno», la más nueva) y borrar las otras 8 |
| Vigentes 2025-2026 (clubes, Yoga, Pausa, Mes de la Gratitud, Noche de la Gratitud, Ecos, Anfitriones, Boletín, Compradores de Libros) | ~40 | Boletin (3.283), MES DE LA GRATITUD 2026 ACTIVOS (1.040), Compradores de Libros (757), Yoga con Pilar (294), Pausa de los Viernes (363), Ecos (266) | Dejar. Hay duplicados por fusionar: Mes de la Gratitud (392) + Mes de la gratitud 2024 ACTIVOS (727) + Mes de la Gratitud 2024 (1.450) + MES DE LA GRATITUD 2026 ACTIVOS (1.040); Noche de la Gratitud 2026 (303) + Streaming (222) + la unión ya hecha (424) + ES (21) + US (9) |

Hay 58 listas con diez contactos o menos y 2 vacías (Compradores - 1. Campeones, automático, y Contactos CustomTriggers, de la integración).

### 3.3 Formularios (17)

Pantalla: Formularios. Suscripciones totales / último mes / última semana.

| Formulario | Suscripciones | Último mes | Veredicto |
|---|---|---|---|
| Boletín | 3.049 | 7 | Vivo |
| Frase del día | 2.911 | 10 | Vivo. Alimenta la Frase del día por mail |
| Circulo de Gratitud | 446 | 33 | Vivo, el que más crece |
| Yoga Con Pilar | 294 | 50 | Vivo |
| La Pausa de los Viernes | 363 | 18 | Vivo |
| Club de Lectura | 45 | 2 | Vivo |
| Mes de la Gratitud | 392 | 0 | De temporada |
| Noche de la Gratitud | 222 | 0 | Evento pasado |
| Joaquín Grehan - 4 de julio 2026 | 348 | 0 | Evento pasado |
| Danzar la Vida | 164 | 0 | 2025, pasado |
| Ecos | 264 | 0 | Sin altas |
| Club Orientacion 2026 | 132 | 0 | Pasado |
| La música del Silencio ×3 (Asincrónico 42, Jueves 15, Miércoles 30) | 87 | 0 | Pasado |
| Interesados en Retiros | 59 | 0 | Sin altas |
| Programa de Anfitriones | 73 | 0 | Sin altas |

Propuesta: borrar los 7 de eventos pasados (Noche de la Gratitud, Joaquín Grehan, Danzar la Vida, Club Orientación 2026, La música del Silencio ×3) junto con sus automations de bienvenida. Si están embebidos en alguna página del sitio hay que sacarlos primero.

## 4. Integraciones y cuenta

Pantalla: Integraciones (la grilla marca con una línea azul las activas), Ajustes.

| Integración | Estado | Evidencia | Observación |
|---|---|---|---|
| Tiendanube | Activa | Botón «Desactivar». Importa contactos históricos y nuevos, intereses, productos. Disparadores: suscripción a newsletter, carrito iniciado, compra iniciada, pagada, empaquetada, enviada, visita finalizada | Funciona: 88 compras dispararon automations en el trimestre |
| Custom Triggers | Activa | Pantalla con «Endpoint para envío de eventos» y botón Copiar. Límite 200 eventos por hora, 429 por encima | Es la que usa la plataforma nueva. No se copió el endpoint (es secreto) |
| API para desarrolladores | No se pudo leer | La página /integrations/api cargó vacía dos veces | Según el HANDOFF (77) la API key ya está en Render y funciona (Salud: «API de Perfit ok») |
| Webhooks | Sin activar | Botón «Activar» | No hace falta hoy |
| WooCommerce | No existe en la grilla | 17 tarjetas: dev api, web js, webhooks, custom triggers, Tiendanube, Jumpseller, VTEX, Lead Ads, Tiendup, Zapier, Nuby, Storydots, Crossup, Jivochat, Billowshop, Cliengo, Tray, Integrately | Los 96 automations de WooCommerce no tienen integración que los dispare |
| WordPress | No existe como integración | Idem | La Frase del día no pasa por WordPress en Perfit, pasa por Custom Triggers |
| Lead Ads | No se pudo leer | La página cargó vacía | Sin línea azul en la grilla, así que inactiva |

| Cuenta | Qué se vio (Ajustes) | Observación |
|---|---|---|
| Datos | Vivir Agradecidos, viviragradecido, Arenales 605, Vicente López | |
| Remitentes | 13. Autenticados: info@, pedidos@, retiros@, libreria@, cursosytalleres@, donaciones@ (viviragradecidos.org), administracion@ e info@ programapresencia.com, retirospresencia@somospresencia.org, info@bienestarenred.org («Buenos Aires Aprende»). **Con cambios pendientes:** Bienestar en Red (programabienestarenred.emaestros@bue.edu.ar) e Info Sos Vos (info@sosvos.org) | Perfit avisa arriba: «Es necesario realizar cambios en algunos de tus dominios para autenticarlos: bue.edu.ar, sosvos.org». Si nadie manda desde esos dos, borrar los remitentes y el aviso desaparece |
| Usuarios | 6: administracion@ (Administrador, activo hace 7 h), Adriana Cardona (Gestor, 3 meses), Amalia Insua (Administrador, nunca ingresó), Guillermo Taylor (Gestor, 2 años), «Usuario Api Key» agustin@ (Administrador, 6 años), **Storeadmin storeadmin@storeadmin.com (Administrador, activo hace 2 días)** | Preguntar quién es Storeadmin. Puede ser el usuario técnico de la integración de Tiendanube, pero es un Administrador con mail genérico que entró hace 2 días. Guillermo Taylor y agustin@ no entran hace años |
| Notificaciones | «Filtro de lista finalizado» y «Unión de listas finalizada», hace 3 meses | Son operaciones de Julián de julio |

## 5. Plan y uso

Pantalla: Plan, Dashboard → Emails y Contactos (últimos 30 días, 30/9 al 29/10).

| Dato | Valor |
|---|---|
| Plan | Mensual, 25.000 contactos, envíos ilimitados |
| Precio | ARS 156.663,50 por mes, «Plan Contactos 25.000 (50% off)», precio de lista tachado ARS 313.327, más percepciones si aplican |
| Historial | Mayo 138.218,50 · Junio 142.502,50 · Julio 146.072,50 · Agosto 149.702 · Septiembre 153.450,50 · Octubre 156.663,50. Todas PAGADAS con tarjeta. Sube cerca de 2,5 % por mes |
| Próxima acreditación | 2 de noviembre de 2026, por tarjeta (Visa terminada en 6654, vence 2/2031, registrada 23/5/2025) |
| Estado | «Activo. Todo está bien, continúa enviando tus campañas». Sin avisos de límite ni de deuda |
| Contactos utilizados | 22.601 de 25.000 (90 %). Quedan 2.399 de margen |
| Facturación a nombre de | Fundación Vivir Agradecidos, CUIT 33-71604174-9, administracion@ |
| Envíos en 30 días | 25.541 (100 % entregados). Newsletter de octubre a toda la base: 22.531. Círculo de Gratitud: 1.012. La Espiral de la Vida: 1.131 + 22 + 9. Ecos ×2: 239 cada uno. Yoga: 266 |
| Aperturas / clicks / rebotes / desuscripciones / spam | 22 % / 7,6 % de los abiertos / 0,10 % (26) / 0,16 % (41) / 0 |
| Campañas en total | 1.158 en la cuenta. 6 borradores hoy (dos «Noviembre: Newsletter», «Prueba CHATBOT», Círculo de Gratitud, Orientación Anfitriones, Copia de Aviso mensual de yoga) |

Lectura: el plan se paga por contactos habilitados. Con 22.601 de 25.000 no hay riesgo inmediato. Si Julián desuscribiera los 14.587 «Contactos inutilizables» la cuenta bajaría a unos 8.000 habilitados y entraría en un plan de 10.000 contactos. No es una recomendación, es la única palanca de costo que hay en Perfit: la decisión es de Beto y Franco (los dormidos abren el newsletter cada tanto).

## Propuestas para aprobar

Sí o no a cada una. Ninguna se ejecuta sin el sí. Las que dicen «Julián» se le pasan a él como pregunta o pedido.

**Automations**

1. Borrar los 96 automations de WooCommerce (79 «Compra de producto», 5 «Agradecimiento por primera compra», 5 de opinión y recupero, 7 sueltos) porque la integración WooCommerce no existe en la cuenta y tienen 0 actividad en 90 días.
2. Borrar «Copia de RSS feed» porque es una copia de trabajo del automation viejo de la Frase del día, sin próximo envío.
3. Dejar pausado «Automatizacion frase del dia» hasta que la plataforma nueva mande la frase una semana seguida, y después borrarlo con el contenido exportado. Mandó 490.884 mails en el último año hasta el 8/7/2026.
4. Borrar «MIRAR A UN HIJO - Taller en Vivo» (activo, taller de marzo 2025, 0 envíos) y «Noche de la Gratitud 2026» (pausado, evento pasado).
5. Pausar «Abuelos y Nietos - taller grabado TN», «TALLER GRABADO DEJAR TU HUELLA EN EL MUNDO» y «Poder la Gratitud 2026 Asicrónico» porque están activos y no mandaron nada en 90 días. Si Julián confirma que esos productos siguen a la venta, se dejan.
6. Pausar «Bienvenida al Mes de la Gratitud» y «Suscripción Anfitriones - Mail Bienvenida» porque sus formularios no tienen altas (2 y 0 inicios en el trimestre).
7. Preguntar a Julián por el filtro de medio de pago de «Recordatorio de pago pendiente» (88 inicios, 0 envíos).
8. Preguntar a Julián cuáles de los 50 productos de Tiendanube con automation pausado siguen publicados, y borrar los automations del resto.
9. Preguntar a Julián si «Pausa de los viernes 2026» (recurrente semanal pausado) fue reemplazado por la campaña manual mensual. Si sí, borrarlo.
10. Borrar los 6 automations de bienvenida de eventos pasados (Danzar la Vida, Joaquín Grehan 4/7/2026, La Música del Silencio ×3, Noche de la Gratitud Streaming) junto con sus formularios (propuesta 20).

**Tienda, solo hasta diciembre**

11. Activar «Carrito abandonado» (ya existe con el mail armado) para la campaña de Navidad de libros. Pausar en enero.
12. Activar «Pago recibido con éxito» (confirmación genérica, sin filtro de producto) porque hoy ningún comprador de libros recibe un mail de Perfit después de pagar. Pausar en enero.
13. No activar «Remarketing de visita». Marcar la tarea del onboarding como completada sin activar.
14. Marcar como completada la tarea «Inserta un formulario en tu tienda» sin crear nada: Tiendanube ya tiene su formulario y Perfit lo recibe. Si Julián quiere que esos suscriptos entren al Boletín, activar «Suscripción al newsletter - Agregar a lista Boletín» (propuesta 15).
15. Preguntar a Julián si los suscriptos del popup de la tienda tienen que entrar a la lista Boletín. Si sí, activar el automation que ya existe para eso.

**Bases y listas (todo para Julián, nada se toca ahora)**

16. Confirmar con Julián que la lista de la Frase del día es «Frases del Dia-activos» (3.144 contactos, 28 % inhabilitados, creada en mayo de 2020, la que usaba el automation viejo). Si confirma, `PERFIT_LISTA_FRASE` toma ese nombre y el lunes se prende el canal mail.
17. Corregir en el HANDOFF y en Trello la lectura del 26-29/10: la base no bajó de 28.900 a 22.599. 28.900 son los contactos totales y 22.601 los habilitados que cuenta el plan. Lo que sí bajó es la cantidad de listas (261 a 250).
18. Proponer a Julián borrar 9 copias completas de la base de 2023 (todos los contactos y variantes), 6 segmentaciones por apertura de 2024, 3 listas de campañas de Lead Ads de 2021, 13 listas de donantes por mes o monto de 2020-2022, 14 listas de una sola persona, 2 de prueba y 8 de equipos duplicadas. Son 55 listas sin uso posible. Borrar una lista no borra los contactos.
19. Proponer a Julián borrar las 50 listas de eventos y talleres de 2020-2022 (links a zoom, follow ups, inscriptos, Yuimaaru, Intensamente, Cosecha) y revisar con él las de 2023 que todavía no fusionó.
20. Proponer a Julián borrar los 7 formularios de eventos pasados (Noche de la Gratitud, Joaquín Grehan, Danzar la Vida, Club Orientación 2026, La música del Silencio ×3), antes revisando que no estén embebidos en el sitio.
21. Preguntar a Beto si Programa Presencia, Sos Vos y Bienestar en Red siguen usando esta cuenta de Perfit: son 47 listas (49.086 contactos sumados) y 4 remitentes, dos con la autenticación de dominio pendiente (bue.edu.ar, sosvos.org). Si no se usan, borrar los remitentes y decidir qué hacer con las listas.
22. Pedir a Julián la lista de las fuentes que ya fusionó en las 6 «Histórico OCT/2026» para borrarlas.

**Cuenta y plan**

23. Preguntar quién es el usuario Administrador «Storeadmin» (storeadmin@storeadmin.com, activo hace 2 días). Si es el usuario técnico de Tiendanube, anotarlo. Si nadie lo conoce, bajarle el rol o borrarlo.
24. Dar de baja los usuarios que no entran hace años: Guillermo Taylor (Gestor, 2 años) y «Usuario Api Key» agustin@ (Administrador, 6 años), después de confirmar que la API key que usa la plataforma nueva no está atada a ese usuario.
25. Anotar en Trello que el plan sube cerca de 2,5 % por mes (de ARS 138.218 en mayo a 156.663 en octubre) y que la única palanca de costo es bajar los habilitados por debajo de 10.000 desuscribiendo a los «Contactos inutilizables» (14.587). Decisión de Beto y Franco, no de esta auditoría.

## Anexo: las 250 listas

Formato: nombre | contactos / actividad / inhabilitados | creación. Pantalla: Audiencia → Listas, ordenadas por contactos. Las fechas sin año son de 2026 (Perfit omite el año en curso).

```
todos los contactos|25.285/18%/20%|nov 15, 2023
todos los contactos 1-12|23.946/18%/20%|dic 01, 2023
Todos los contactos 29/09|23.287/18%/19%|sep 29, 2023
Contactos sin actividad|14.991/0%/0%|jun 10, 2026 (segmento automático)
Contactos inutilizables|14.587/0%/0%|jun 10, 2026 (segmento automático)
todos los contactos 1-12 p02|12.026/18%/19%|dic 01, 2023
todos los contactos p02|11.971/17%/20%|nov 15, 2023
todos los contactos 1-12 p01|11.920/18%/20%|dic 01, 2023
todos los contactos p01|11.849/19%/19%|nov 15, 2023
Todos los contactos 29/09 p02|11.644/18%/19%|nov 15, 2023
Todos los contactos 29/09 p01|11.643/18%/19%|nov 15, 2023
listas presencia unificadas 11/2023|7.504/16%/27%|nov 02, 2023
Total Presencia PPE-PVC-Facilitadores-Sos Vos|6.342/9%/33%|dic 29, 2023
Contactos con actividad|6.311/100%/0%|jun 10, 2026 (segmento automático)
total presencia BBDD vaovao|6.213/9%/33%|nov 07, 2023
PPE - FEB 2024|5.863/8%/33%|feb 16, 2024
Sólo PPE sin PVC|5.857/8%/34%|nov 15, 2023
Compradores de WooCommerce|4.917/32%/26%|sep 24, 2020
Campaña Confiar|4.917/5%/12%|may 13, 2021
Aperturas 08/04|4.880/56%/22%|abr 15, 2024
Lectores de mails|4.846/53%/19%|ago 05, 2024
Listado Mails|4.075/27%/14%|jun 29, 2020
Docentes Presencia 2020-2022|3.789/9%/34%|oct 05, 2022
Boletin|3.283/34%/16%|jun 29, 2020
Frases del Dia-activos|3.144/43%/28%|may 08, 2020
Educación|2.855/30%/17%|sep 08, 2023
Contactos con actividad - interacción alta|2.844/100%/0%|jun 10, 2026 (segmento automático)
Aperturas 08/04 Interacción alta|2.575/69%/21%|abr 15, 2024
Activos 9/2023-2024|2.253/50%/15%|ago 05, 2024
Lista CCK|2.222/33%/16%|ago 24, 2020
Contactos con actividad - interacción baja|1.970/100%/0%|jun 10, 2026 (segmento automático)
Contactos con actividad - interacción media|1.497/100%/0%|jun 10, 2026 (segmento automático)
Mes de la Gratitud 2024|1.450/58%/18%|jun 19, 2024
Aperturas 08/04, interacción media|1.350/50%/22%|abr 15, 2024
Comunidad PP|1.281/9%/31%|mar 31, 2022
MES DE LA GRATITUD 2026 - ACTIVOS|1.040/90%/2%|jul 28, 2026
Certificados Jujuy Camada 2 y 3|884/9%/34%|mar 07, 2022
Aperturas 08/04, interaccion baja|859/28%/23%|abr 15, 2024
Listado caba escuelas privadas|827/19%/22%|ene 17, 2024
TIENDA NUBE - compradores históricos OCT/2026|770/71%/0%|oct 26, 2026
Compradores de Libros|757/53%/16%|sep 12, 2025
Contactos de Tienda Nube|739/70%/0%|sep 19, 2024 (integración)
Mes de la gratitud -2024 ACTIVOS|727/87%/3%|jun 19, 2026
Cultivar la Fuerza Vital|698/45%/24%|feb 20, 2024
RETIROS históricos interesados OCT/2026|674/71%/0%|oct 26, 2026
Compradores de Tienda Nube|649/73%/0%|sep 19, 2024 (integración)
Email Educacion|605/23%/12%|dic 22, 2022
Vientos de Renovación|563/38%/28%|ene 24, 2024
Corrientes Indagacion|545/6%/22%|jun 08, 2022
Campaña Detenernos|505/17%/9%|sep 14, 2021 (Lead ads audiolibro DETENERNOS)
Certificados (CABA/ Corrientes / Mendoza) 2022|497/10%/30%|feb 01, 2023
Certificados Jujuy 2022|449/8%/37%|feb 01, 2023
Campaña Responder|429/15%/12%|dic 15, 2021
Noche de la Gratitud 2026, Noche de la Gratitud - Streaming 2026 (unión)|424/81%/9%|jul 28, 2026
Mes de la Gratitud|392/95%/2%|jun 05, 2026
Pausa de los Viernes|363/64%/16%|abr 03, 2024
JOAQUIN GREHAN - Histórico OCT/2026|360/89%/0%|oct 26, 2026
Evento Cosecha|352/45%/11%|dic 12, 2020
PVC - FEB 2024|333/37%/27%|feb 16, 2024
Sólo PVC sin PPE|329/37%/28%|nov 15, 2023
Talleres Pagos 2024|324/53%/19%|jul 29, 2024
Noche de la Gratitud 2026|303/77%/11%|jun 26, 2026
Certificados Corrientes 2023|298/11%/25%|feb 08, 2024
Yoga con Pilar|294/85%/4%|ene 30, 2026
Invitación Yuimaaru pago agosto|267/38%/17%|ago 03, 2022
Ecos - Podcast|266/76%/10%|nov 28, 2024
zoom presencia|263/44%/17%|sep 07, 2023
Contactos nuevos|245/0%/0%|jun 10, 2026 (segmento automático)
Certificados Jujuy 2020|232/5%/24%|feb 01, 2023
Noche de la Gratitud - Streaming 2026|222/90%/4%|jun 09, 2026
A_6/6_Corrientes|195/5%/32%|sep 14, 2023
A_6/6_Mendoza|192/6%/46%|sep 14, 2023
B_2/10_Mendoza|191/6%/40%|sep 13, 2023
B_2/10_Corrientes|191/4%/34%|sep 13, 2023
Link a zoom Ver al otro|182/46%/18%|sep 29, 2022
Sos Vos Mza y San Rafael|169/11%/30%|may 22, 2023
Danzar la Vida 2025|164/75%/9%|mar 06, 2025
TALLERES ONLINE - Históricos OCT/2026|156/97%/0%|oct 26, 2026
Link a paretesis en newsletter|149/59%/13%|oct 24, 2023
Maitri|145/45%/17%|nov 14, 2023
Compradores - 8. Por Perder|138/69%/7%|may 22, 2023 (segmento automático)
DMR|134/41%/22%|ago 22, 2025
interesados del Programa|127/97%/0%|jul 18, 2026
CL - Orientación Febrero 2026|126/77%/7%|ene 23, 2026
Abuelos y Nietos - Un vínculo entrañable|118/58%/20%|abr 16, 2024
CONSTELACIONES - Histórico OCT/2026|116/62%/0%|oct 26, 2026
Evento por la Paz 2025|113/69%/12%|nov 13, 2025
Yuimaaru gratuito 7 de julio - Link al zoom|111/35%/10%|jun 30, 2022
Sos Vos Mendoza Capital|111/13%/24%|may 12, 2023
Rebotados Newsletter Junio|111/34%/22%|jun 11, 2024
PRUEBA PERFIT|111/34%/22%|jun 12, 2024
Hicieron Clic en Abuelos y Nietos|106/65%/21%|abr 16, 2024
SOS VOS - FEB 2024|101/9%/38%|feb 16, 2024
Intersección de Compradores de WooCommerce-PPE|98/22%/23%|nov 15, 2023
Yuimaaru - Mail confirmación|96/40%/25%|jun 20, 2022
Yuimaaru - Quedaron afuera|94/40%/21%|jun 20, 2022
Entretejernos 2024|91/51%/24%|may 21, 2024
CL - Orientación 2026 - MIERCOLES|89/75%/7%|ene 15, 2026
Cuando no encajamos en el mundo total|82/36%/20%|jul 03, 2023
Total Ser Hermanos|80/51%/12%|may 29, 2023
Link al zoom Mis ancestros|79/36%/18%|oct 20, 2022
Del lugar en mi familia, a mi lugar en el mundo|74/55%/14%|may 10, 2024
Programa de Anfitriones|74/70%/8%|jun 30, 2025
Donantes|73/49%/0%|oct 02, 2020
Mirar a un Hijo|73/64%/4%|mar 13, 2025
CL - La música del Silencio 2026|72/77%/12%|mar 11, 2026
Link al zoom Diálogo sagrado|70/44%/17%|nov 11, 2022
Compradores - 7. En riesgo|69/84%/4%|may 22, 2023 (segmento automático)
Certificados Mendoza Camada 2 (2021)|68/8%/22%|feb 01, 2023
Listado Certificados Mendoza 2023|67/14%/41%|feb 08, 2024
Campaña Navidad 2023|65/50%/15%|jul 26, 2024
Roles y pactos de la pareja|64/54%/17%|oct 12, 2023
Total Adolescentes 1|62/51%/20%|may 31, 2023
Compradores - 5. Necesitan incentivo|59/72%/1%|may 22, 2023 (segmento automático)
inscriptos taller Ser hermanos|57/49%/12%|abr 24, 2023
Dejar Tu Huella en el Mundo|57/70%/12%|nov 21, 2024
BBDD FACILITADORES 23/1/24|55/38%/18%|ene 23, 2024
Facilitadores - FEB 2024|55/38%/18%|feb 16, 2024
Certificados PPE_Particular 2023|53/24%/26%|sep 15, 2023
Certificados OEI 2022(Esp)|52/3%/21%|sep 15, 2023
Follow up Intensamente 30 agosto|50/44%/22%|ago 30, 2022
Profesionales de salud|48/41%/16%|dic 22, 2020
Bitácora - Tienen el libro|47/57%/23%|sep 23, 2024
Link al zoom Intensamente 27 agosto|46/50%/19%|ago 26, 2022
Inscriptos Adolescentes|46/56%/21%|may 24, 2023
Cl - Orientación 2026 - MARTES|46/78%/8%|ene 23, 2026
suscriptores 100% 2023|45/24%/31%|abr 28, 2023
Club de Lectura|45/64%/8%|feb 03, 2025
Estres y bienestar total|44/36%/29%|jun 29, 2023
Certificados CABA 2021|41/43%/19%|feb 01, 2023
Certificados Mendoza Camada 1(2020)|41/12%/34%|feb 01, 2023
Mi trabajo y yo|41/43%/14%|sep 22, 2023
Cl - La Música del Silencio - Asincronico 2026|41/75%/12%|mar 11, 2026
La sabiduría de la simplicidad|40/50%/20%|jun 14, 2024
Jugar en Grande|39/61%/15%|mar 19, 2024
Sos Vos San Rafael 19-05|37/8%/32%|may 19, 2023
el tesoro de la pertenencia|36/58%/16%|ago 23, 2023
Colaboradores  VA|35/25%/8%|dic 23, 2020
Formación CRC Aletea|34/29%/14%|ene 26, 2021
Cuando no encajamos en el mundo|34/35%/26%|jun 29, 2023
envejecer activos total|34/52%/17%|jul 19, 2023
STD fundación y presencia|33/54%/18%|ene 10, 2024
No Pagaron - Dejar tu huella|33/75%/6%|nov 29, 2024
Escuelas experimentales Sos Vos|31/6%/19%|jun 23, 2023
Equipo Interno|31/64%/3%|ago 13, 2024
Gratitud, Corazón de la Plegaría|31/48%/16%|ago 22, 2025
Estres y Bienestar|30/33%/33%|jun 26, 2023
Cl - La música del Silencio - Miércoles 2026|29/79%/17%|mar 11, 2026
Inscriptos Como educarnos|28/42%/17%|mar 17, 2023
totales la ciencia y el arte|27/55%/22%|jun 13, 2023
envejecer activos|27/55%/18%|jul 14, 2023
DONANTES activos OCT/2026|27/48%/18%|abr 13, 2026
Vida Cotidiana 2|26/38%/26%|jun 01, 2022
Base Facilitadores camada 2|25/52%/16%|jun 07, 2021
Brujula totales|25/32%/32%|oct 24, 2023
Certificados PPE_Madre Teresa|24/41%/25%|sep 15, 2023
Parentesis|24/37%/20%|oct 27, 2023
Equipo Presencia|23/60%/8%|dic 22, 2020
Compradores - 3. Recientes|23/69%/0%|may 22, 2023 (segmento automático)
erratas proteico|23/82%/8%|ago 24, 2023
Donantes Mensuales  2026|23/60%/0%|mar 06, 2026
SUSCRIPTORES SIN APERTURA|22/13%/18%|may 15, 2023
Inscriptos la ciencia y el arte|22/50%/27%|jun 07, 2023
ronda de hermanos 2 total|22/40%/13%|jul 19, 2023
Follow up Brújula pago|21/33%/28%|sep 07, 2022
Noche de la Gratitud ES|21/61%/14%|jul 25, 2025
Contactos de WooCommerce|20/30%/35%|mar 17, 2021 (integración)
padres de adolescentes 1 y 2|20/70%/0%|ago 11, 2023
Intensamente 27 agosto|19/52%/15%|ago 17, 2022
Intersección de Frases del Dia-PPE|19/21%/42%|nov 15, 2023
Club de Lectura - Más Allá de las Palabras|19/84%/5%|jul 03, 2025
ronda 2|18/38%/16%|jul 10, 2023
Pagaron - Dejar Tu Huella en el Mundo|18/66%/16%|nov 29, 2024
Follow up Volver a Ser Bosque|17/52%/11%|may 08, 2023
padres de adolescentes 3 y 4|17/76%/0%|sep 11, 2023
Intersección de Boletin-PPE|17/11%/11%|nov 15, 2023
Mails institucionales de Somos Presencia|17/0%/64%|dic 28, 2023
Follow up Yuimaaru noviembre 11|16/43%/25%|nov 11, 2022
inscriptos taller ser hermanos segunda tanda|16/62%/6%|may 03, 2023
Interesados PVC OCT 2024|16/68%/25%|sep 10, 2024
Actualización Donaciones Dic 2024|16/37%/0%|dic 12, 2024
Maritchu - Mejorando la Comunicación|16/93%/0%|jun 13, 2025
Link al zoom Diálogo sagrado 2do envío|15/93%/0%|nov 14, 2022
Cl - La música del Silencio - Jueves 2026|15/60%/20%|mar 11, 2026
Link al zoom Yuimaaru 11 agosto|14/42%/21%|ago 09, 2022
inscriptos Ser Bosque|14/64%/14%|may 02, 2023
El arte de gestionar - Jack Smart|13/38%/15%|oct 28, 2024
Donantes cl orientacion 2026|13/100%/0%|mar 17, 2026
envejecer 2x1|12/41%/33%|jul 12, 2023
Club de Lectura - Patricio Grehan|12/75%/0%|mar 07, 2025
Donantes ARS 500|11/27%/0%|may 30, 2022
Equipo Vivir Agradecidos|11/36%/45%|mar 01, 2023
Donantes septiembre|10/60%/0%|oct 25, 2021
ronda de hermanos|10/50%/30%|jun 17, 2023
lista prueba de campaña|10/60%/10%|nov 03, 2023
Club Bitácora|10/50%/30%|oct 09, 2024
Club de Lectura - Trilogia|10/90%/10%|sep 01, 2025
Donantes oct-nov|9/33%/0%|dic 13, 2021
Donantes ARS 600|9/44%/0%|may 30, 2022
Interesados Bitácora|9/66%/11%|sep 13, 2024
Quienes compraron libro Música del Silencio|9/55%/0%|feb 27, 2025
Noche de la Gratitud US|9/55%/33%|jul 25, 2025
Club de Lectura - Gratitud, corazon 2025|9/88%/0%|nov 03, 2025
Facilitadores 2026|9/77%/0%|oct 20, 2026 (para invitar al evento NOV2026)
condición medica|8/62%/12%|sep 08, 2023
DONANTES bajas OCT/2026|8/12%/50%|oct 20, 2026
Equipo Comunicación|7/28%/57%|feb 02, 2023
Donantes Feb-Marzo-Abril|6/16%/0%|abr 15, 2021
Donantes junio|6/66%/0%|jul 16, 2021
Donantes dic - ene|6/100%/0%|feb 04, 2022
Ronda 1 y combo segundo mail|6/16%/16%|jun 21, 2023
entretejernos junio|6/66%/0%|jun 19, 2024
Equipo Operaciones- Marketing|6/16%/50%|feb 26, 2025
Donantes julio|5/40%/0%|ago 03, 2021
Equipo de marketing|5/20%/60%|mar 06, 2024
Donantes feb-mar 22|4/50%/0%|abr 04, 2022
Donantes ARS 1000|4/75%/0%|may 31, 2022
padres de adolescentes 1-2 follow|4/50%/0%|sep 01, 2023
Equipo Operaciones|4/25%/75%|mar 21, 2024
Entretejernos 8 de agosto|4/50%/25%|ago 08, 2024
Voluntarias retiro 09/2024|4/50%/25%|ago 13, 2024
Equipo Operativo Presencia|3/66%/0%|abr 27, 2021
Equipo Pedagógico|3/100%/0%|mar 31, 2022
Donantes ARS 1500|3/33%/0%|may 31, 2022
suscriptores 50% 2023|3/33%/0%|abr 28, 2023
cancelación Crianzas|3/66%/0%|may 03, 2023
Entretejernos julio 8 2024|3/33%/33%|jul 08, 2024
Compradores - 4. Alto potencial|2/100%/0%|may 22, 2023 (segmento automático)
Abuelos Reenvio link|2/0%/0%|abr 24, 2024
Abuelos - Poli / Muñoz Prada|2/100%/0%|abr 26, 2024
Operaciones VA|2/0%/100%|dic 13, 2024
Donantes ARS 1200|1/100%/0%|may 31, 2022
Marcela Schon Philip the Apostle College|1/100%/0%|feb 14, 2023
Gustavo Rodio|1/100%/0%|abr 24, 2023
Matías Muñoz|1/100%/0%|may 02, 2023
Fabiana Fondevila|1/100%/0%|may 08, 2023
Compradores - 2. Leales|1/100%/0%|may 22, 2023 (segmento automático)
Compradores - 6. No se pueden perder|1/0%/100%|may 22, 2023 (segmento automático)
lorena llobenes|1/0%/0%|jun 02, 2023
joaquin grehan|1/0%/0%|jun 13, 2023
gonzalo berzosa|1/0%/0%|jul 21, 2023
jack smart|1/100%/0%|sep 29, 2023
guillermo taylor|1/100%/0%|sep 29, 2023
MarceloSalusso|1/100%/0%|mar 07, 2024
julieta Keene - Abuelos|1/100%/0%|abr 24, 2024
Ana Garcia|1/0%/100%|may 16, 2024
Gabriela De Titta|1/0%/0%|jun 12, 2024
Golletti|1/100%/0%|jul 11, 2024
Compradores - 1. Campeones|0/0%/0%|may 22, 2023 (segmento automático)
Contactos CustomTriggers|0/0%/0%|ago 13, 2026 (integración)
```

## Anexo: los 168 automations, nombre, estado, disparador y origen

Pantalla: Automations → Todos, 90 días. Todos los pausados tienen 0 / 0 / 0. Código: 1aCompra = primera compra con filtro de producto, ProdEsp = compra de producto específico, FormPerfit = suscripción a formulario de Perfit, Tie = Tiendanube, woo = WooCommerce.

Activos (13): Abuelos y Nietos - taller grabado TN (1aCompra Tie) · Bienvenida a La Pausa de los Viernes (FormPerfit) · Bienvenida al Mes de la Gratitud (FormPerfit) · Bienvenida Circulo de Gratitud (FormPerfit) · Club de Lectura: El Padrenuestro (Libro + Encuentros) (1aCompra Tie) · Frase del Dia (CORPUS) (Custom trigger) · La Espiral de la Vida - Noviembre 2026 (1aCompra Tie) · MIRAR A UN HIJO - Taller en Vivo (1aCompra Tie) · Poder la Gratitud 2026 Asicrónico (1aCompra Tie) · Recordatorio de pago pendiente (PagoPend Tie) · Suscripción Anfitriones - Mail Bienvenida (FormPerfit) · TALLER GRABADO DEJAR TU HUELLA EN EL MUNDO (1aCompra Tie) · Yoga con Pilar - 2026 (contacto añadido a lista).

Pausados Tiendanube 1aCompra (50): (doble) RETIRO: La ciencia y el arte de la compasión · (simple) RETIRO: La ciencia y el arte de la compasión · [PERFIT] Agradecimiento por compra · ADOLESCENTES: CONOCERLOS MÁS PARA ACOMPAÑARLOS MEJOR - taller grabado TN · Club Bitácora + Libro Digital 2025 · Club Bitácora + Libro Físico 2025 · Club Bitácora solo Encuentros · Club de Lectura Online (Libro físico + Taller) 253974754 · Club de Lectura Online (Solo Talleres) 254043865 · Club de Lectura: Gratitud Corazón de la Plegaria (Libro + Encuentros) · Club de Lectura: Gratitud Corazón de la Plegaria (Solo Encuentros) · Club de Lectura: Más allá de las Palabras (Libro + Encuentros) · Club de Lectura: Más allá de las Palabras (Solo encuentros) · Club de Lectura: Trilogia (libros fiscos) · Club de Lectura: Trilogia (solo encuentros) · CÓMO EDUCAMOS - taller grabado TN · Constelaciones Familiares Online- Julio 2025 · Copia de Club de Lectura: Trilogia (libros digitales) · Copia de Jugar en grande: Animarnos a la expansión. Taller Grabado. TN · Diálogo sagrado del cuerpo y las emociones - taller grabado TN · ENVEJECER ACTIVOS - taller grabado TN · ESTAR BIEN. La gratitud como camino hacia la salud - taller grabado TN · Estrés y bienestar - taller grabado TN · Intensamente - taller grabado TN · Jugar en grande: Animarnos a la expansión. Taller Grabado. TN · LA PRÁCTICA DE LA AMISTAD INCONDICIONAL CON UNO MISMO - taller grabado TN · MAITRI. LA PRÁCTICA DE LA AMISTAD INCONDICIONAL CON UNO MISMO- taller grabado TN · Mejorando la comunicación familiar con Maritchu Seitún - Taller online · Mi trabajo y yo - taller grabado TN · MIS ANCESTROS EN MI, YO EN MIS ANCESTROS - taller grabado TN · Noche de la Gratitud 2026 · Pago recibido con éxito (sin filtro) · Poder de la Gratitud 2026 lunes 9:30 · Poder la Gratitud 2026 miercoles 18:30 · Retiro 2026 - Hab Doble- De la Raíz al Corazón (2) · Retiro 2026 - Hab Simple- De la Raíz al Corazón (2) · Retiro Contemplación - Habitación Doble · Retiro Contemplación - Habitación Simple · Retiro Ternura: Habitación Compartida con Baño Privado · Retiro Ternura: Habitación individual · RETIRO: Contemplación (doble) · RETIRO: Contemplación (Simple) · RETIRO: La ciencia y el arte de la compasión · ROLES Y PACTOS EN LA PAREJA - taller grabado TN · Ser hermanos - taller grabado TN · TALLER ONLINE DEJAR TU HUELLA EN EL MUNDO 2 · Ver al otro tal como es - taller grabado TN · Carrito abandonado (Carrito) · Remarketing de visita (Visita) · Suscripción al newsletter - Agregar a lista Boletín (FormTN).

Pausados WooCommerce (96): Agradecimiento por primera compra, (2), (3), (4) y Copia de (4) · Compra de producto 10504 Abuelos y Nietos_confirmación y su Copia · 10676 De mi lugar en el mundo · 10800 La sabiduría de la simplicidad · 10953 ESTAR BIEN · 11057 Taller de Constelaciones Familiares VF y 11057 (sin VF) · 11312 Presencia en la vida cotidiana Inicia 1/10 y 8/10 · 10138 Retiro Presencia, Copia y Copia (2) · 10171 Retiro Presencia promocion · 10202 Constelaciones Familiares 2024 · 10499 Jugar en grande · 10517 Abuelos y Nietos y su Copia · 10811, 10839, 10842 Retiro Gratitud Sep 2024 (tres habitaciones) y Copia de 10842 · 11052 ESTAR BIEN taller grabado · 11502 El Arte De Gestionar Emociones · 292 Donación $100-5000 y 292 Donación $0 · 5571 Curso Sábado y Martes y 5571 Curso Jueves · 5942 Yuimaaru · 6004 Brujula · 6110 Intensamente · 6206 PPE · 6298 Ver al otro · 6305 Retiro Presencial · 6748 Mis ancestros · 6905 Dialogo sagrado · 7272 Combo Talleres · 7549 PVC 2023 Miércoles y Jueves · 7566 Constelaciones · 7804 Cómo educamos · 7822 PPE Marzo · 8040 PVC 2023 Mayo · 8066 Constelaciones abril · 8078 Ser hermanos · 8142 Cómo educamos grabado · 8213 Comunidad Crianzas · 8255 Volver a ser Bosque · 8350 Adolescentes · 8372 Ser hermanos grabado · 8375 Retiro Presencial 2023 y 8375 Retiro (información) · 8437 Volver a ser bosque grabado · 8439 Programa Brújula Junio · 8489 La ciencia y el arte de la gratitud · 8504 Ronda de hermanos · 8511 Estrés y bienestar (×2) · 8531 ronda de hermanos 1ra · 8533 ronda de hermanos combo · 8677 Cuando no encajamos · 8827 Envejecer activo · 8927 PPE Agosto · 8993 Adolescentes grabado · 9010 La ciencia y el arte grabado · 9012 Estrés y bienestar grabado · 9024 Cuando no encajamos grabado · 9027 Padres de adolescentes · 9151 Envejecer activo grabado · 9172 Tesoro de la pertenencia (×2) · 9370 Mi trabajo y yo · 9408 Tesoro de la pertenencia grabado · 9461 Paréntesis · 9548 Roles y pactos · 9583 Mi trabajo y yo grabado · 9727 Maitri · 9746 Roles y pactos grabado · 9970 Maitri grabado · xxxx La ciencia y el arte grabado · xxxx Retiro Presencial 2024 · Compra de taller +libro 11339 Club Bitácora digital y físico · Compra de taller 11339 Club Bitácora · producto 11456 EL ARTE DE GESTIONAR EMOCIONES · RETIRO: La ciencia y el arte de la compasión Individual · TALLER ONLINE DEJAR TU HUELLA EN EL MUNDO · Cupon descuento comprador · Mail comprador recurrente · Pedido de opinión · Pedido de opinión de productos Custom · Recupero de cliente dormido.

Pausados sin integración (9): Automatizacion frase del dia (recurrente diario) · Copia de RSS feed (recurrente diario) · Pausa de los viernes 2026 (recurrente semanal) · Danzar la Vida Bienvenida · Joaquín Grehan 4 de julio 2026 · La Música del Silencio 2026 Asincrónico, Jueves y Miércoles · Noche de la Gratitud 2026 - Streaming (todos FormPerfit).
