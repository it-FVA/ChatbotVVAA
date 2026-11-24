# Perfit: listas, export de contactos y cómo mandar campañas grandes (24/11/2026)

Material técnico para la reunión con Adri (Julián, Beto, Franco) sobre las listas de Perfit, según lo acordado el 24/11 (tarjeta https://trello.com/c/AIhKQAo4). Tres partes: (1) inventario de las listas, exportado por API y clasificado; (2) qué da la API para exportar contactos, y la consulta a soporte; (3) comparación de tres maneras de mandar campañas grandes, sin recomendación.

Reglas de este documento: cada dato dice de dónde salió; lo que no se comprobó está marcado como **supuesto** o **sin verificar**. No se modificó nada en Perfit: todo lo que se leyó fue con GET. Las claves no están acá ni en el repo.

Fuentes consultadas el 24/11/2026:
- Referencia de la API de Perfit en Apiary: https://perfitapiv2.docs.apiary.io/ (leída con el navegador; el índice se ve completo: Autenticación, Listas, Contactos, Reportes Campañas, Intereses, Campos Personalizados, Tareas, Importación).
- Documentación para desarrolladores: https://developers.myperfit.com/ (Contacts API: introducción, autenticación, manejo de errores; Custom Triggers: introducción y activación).
- Auditoría de la cuenta del 30/10: `analisis/perfit-auditoria-2026-10-30.md` (250 listas en ese momento, leídas desde la pantalla).
- Conector del proyecto: `perfit.py` en ChatbotVVAA (listas y contactos por API, custom trigger).
- Precios de MailerLite: https://www.mailerlite.com/pricing (calculadora de la página, leída el 24/11 con el navegador). API de campañas: https://developers.mailerlite.com/docs/campaigns.html.
- Precios de MailPoet: https://account.mailpoet.com/ (estimador de la página, leído el 24/11 con el navegador). Planes y límites: https://kb.mailpoet.com/article/349-mailpoet-plans-and-limits-explained. Autenticación de dominio: https://kb.mailpoet.com/article/295-spf-dkim-dmarc.
- Reunión del 24/11 (Fathom https://fathom.video/share/ZM919SkJcE3r8xSpT6axe1y2THVxT8ML) y HANDOFF del 24/11.

---

## 1. Inventario de las listas

### 1.1 Cómo se hizo

Script `analisis/perfit_listas.py` (en este repo; usa `perfit._req` y `secretos.py` de ChatbotVVAA, que tiene que estar en la carpeta hermana). Solo GET:

1. `GET /lists` paginado: id, nombre, fecha de creación, contactos activos y totales de cada lista.
2. `GET /contacts?filter[list]=<id>` paginado, para cada lista y en todos los estados: el listado devuelve solo `id` y `email` (así lo documenta Apiary y así lo vio `perfit.py` desde octubre). Con eso se arma en memoria qué mails están en qué listas y se calcula, por lista, cuántos contactos están **solo en esa lista** y cuántos **se repiten en otras**, y el total de **contactos únicos** de la cuenta.
3. `GET /contacts` sin filtro, para medir cuánto tarda bajar la cuenta entera y contar por estado.
4. Clasificación automática por el nombre de la lista (reglas de palabras en el script) en las familias del proyecto, con una propuesta por lista: **conservar**, **fusionar en «Total»** o **archivar**. Es una primera pasada para que en la reunión se corrija lo que esté mal, no un veredicto.

El script no guarda mails ni nombres de personas: escribe `perfit-listas-<fecha>.csv` (una fila por lista) y `perfit-listas-<fecha>.json` (resumen, tiempos, campos vistos). Cómo correrlo:

```powershell
python analisis/perfit_listas.py --detalle 50
```

Necesita `PERFIT_API_KEY` y `PERFIT_CUENTA` en `%USERPROFILE%\.fva\secrets.toml` (o en el entorno).

### 1.2 Resultado (corrida del 24/11, 14:49 a 15:39, solo GET)

Fuente de todo lo que sigue: `analisis/perfit-listas-2026-11-24.csv` y `.json` (el CSV también como Sheet «Perfit · listas (24/11)» en la carpeta maestra: https://docs.google.com/spreadsheets/d/1dYIN2xaMErciShmxwBnEB48_4Cx6QRJ3It2AOUbNXOQ/edit), escritos por el script contra la API de la cuenta `viviragradecido`. Sin mails en ninguno de los dos archivos: solo ids de lista, nombres y conteos.

**La cuenta**

| Dato | Valor | Cómo se obtuvo |
|---|---|---|
| Listas | 184 | GET /lists (2 s) |
| Contactos en la cuenta | 27.853 | GET /contacts sin filtro, `paging.total`; coincide con los 27.853 bajados (253 s en páginas de 1.000) |
| Contactos únicos por mail | 27.853 | ningún mail repetido entre ids |
| Contactos en al menos una lista | 27.853 | unión de las 184 listas bajadas una por una (2.674 s = 45 min) |
| Contactos sin ninguna lista | 0 | |
| Contactos que están en una sola lista | 797 | suma de la columna `solo_en_esta` |
| Suma de los tamaños de las 184 listas | 280.705 | cada contacto está, en promedio, en 10 listas |
| Listas vacías o con 1 contacto | 4 | |

Dos lecturas de esos números. La primera: la base real son 27.853 contactos y las listas no agregan contactos, los repiten. Las 26 copias históricas («todos los contactos», sus mitades p01/p02, «Todos los contactos 29/09», «listas presencia unificadas 11/2023», «Aperturas 08/04», los «históricos OCT/NOV 2026») suman 170.531 filas y solo 7 contactos que no estén en otra lista. La segunda: 797 contactos viven en una única lista, y 553 de ellos en «Compradores de WooCommerce»; son los únicos que una fusión descuidada podría perder, y están identificados por lista en el CSV.

El listado por API no trae el estado del contacto (la columna «estados» del JSON quedó en `None` para los 27.853): el estado solo aparece en el detalle por id. Por eso las columnas `activos` y `totales` del CSV son las que informa Perfit por lista (por ejemplo «todos los contactos»: 20.059 activos de 24.450), y `bajados` coincide con `totales`.

**Por familia** (listas, contactos sumados, contactos que solo están en esa familia y propuesta del script)

| Familia | Listas | Filas sumadas | Solo en esa lista | Propuesta |
|---|---|---|---|---|
| histórico / copia completa | 26 | 170.531 | 7 | fusionar en «Total» (las 26) |
| otra | 60 | 48.069 | 32 | 31 conservar (segmentos de actividad 2026, eventos vigentes, equipo, Tiendanube), 29 revisar |
| docentes / Presencia | 39 | 38.208 | 0 | archivar (las 39; decidir con Beto, los contactos quedan en la base) |
| producto o tienda | 8 | 6.905 | 565 | 4 conservar (WooCommerce, Tienda Nube), 3 fusionar, 1 archivar |
| campaña de donación | 5 | 5.851 | 0 | 2 conservar (DONANTES activos y bajas OCT/2026), 3 fusionar («Campaña Confiar» 2021, Navidad) |
| evento o retiro pasado | 40 | 5.278 | 116 | fusionar en «Total» (las 40) |
| newsletter | 4 | 3.590 | 71 | fusionar en «Total» («Boletin» 3.095, «Ecos - Podcast» 249) |
| frase del día | 2 | 2.273 | 6 | conservar («Frases del Dia-activos» 2.262; «Intersección de Frases del Dia-PPE» 11) |

Totales de la propuesta: **40 archivar, 76 fusionar en «Total», 39 conservar, 29 revisar**. Es la salida de la regla de 1.3, no una decisión: lo que diga Adri va en la columna `propuesta` del Sheet antes de tocar nada.

**Las listas más grandes** (bajados · solo en esta · en otras)

| Lista | Creada | Bajados | Solo en esta | Familia · propuesta |
|---|---|---|---|---|
| todos los contactos | 15/11/2023 | 24.450 | 2 | histórico · fusionar |
| todos los contactos 1-12 | 1/12/2023 | 23.138 | 0 | histórico · fusionar |
| Todos los contactos 29/09 | 29/9/2023 | 22.501 | 0 | histórico · fusionar |
| Contactos sin actividad | 10/6/2026 | 14.988 | 0 | otra · conservar |
| Contactos inutilizables | 10/6/2026 | 14.544 | 0 | otra · conservar |
| listas presencia unificadas 11/2023 | 2/11/2023 | 7.364 | 0 | histórico · fusionar |
| Total Presencia PPE-PVC-Facilitadores-Sos Vos | 29/12/2023 | 6.278 | 0 | Presencia · archivar |
| Contactos con actividad | 10/6/2026 | 6.246 | 0 | otra · conservar |
| Campaña Confiar | 13/5/2021 | 4.897 | 0 | donación · fusionar |
| Compradores de WooCommerce | 24/9/2020 | 4.705 | 553 | tienda · conservar |
| Boletin | 29/6/2020 | 3.095 | 66 | newsletter · fusionar |
| Frases del Dia-activos | 8/5/2020 | 2.262 | 6 | frase · conservar |

Las 29 marcadas «revisar» son talleres y cursos sin año en el nombre («Corrientes Indagacion» 544, «Vientos de Renovación» 522, «Maitri» 141, «DMR» 129, «interesados del Programa» 126 y 24 más de menos de 100 contactos); entre todas tienen 20 contactos que no estén en otra lista (18 en «Entretejernos 2024»).

**Tiempos medidos**, para dimensionar cualquier trabajo futuro sobre la API: listar las 184 listas, 2 s; bajar los 27.853 contactos de la cuenta (id y mail), 4 min 13 s; bajar las 184 listas una por una (280.705 filas), 44 min 34 s; el detalle completo de un contacto (GET /contacts/{id}), 0,9 s cada uno medido sobre 50, es decir unas 7 horas para la cuenta entera (sección 2.1).

### 1.3 Las familias y la regla de clasificación

| Familia (modelo del proyecto) | Qué entra (reglas del script, por nombre) | Propuesta automática |
|---|---|---|
| Frase del día | nombre con «frase» | Conservar: es la maestra «Frase del día» (`Frases del Dia-activos`, la que usa la plataforma desde el 2/11); las otras con «frase» se fusionan en ella |
| Newsletter | Boletín, newsletter, Círculo de Gratitud, Ecos | Fusionar en «Total» |
| Histórico / copia completa | «todos los contactos», Histórico, unificadas, Aperturas, Lectores de mails, Listado Mails, Lista CCK, pruebas | Fusionar en «Total» y archivar (sus contactos ya están en la base) |
| Docentes / Presencia | Presencia, PPE, PVC, docentes, certificados, Sos Vos, escuelas, Educación, Bienestar en Red, Jujuy, Comunidad PP, A_ / B_, vaovao | Archivar, con una condición: es otro programa que comparte la cuenta (47 listas el 30/10); decidir con Beto si Presencia sigue en Perfit |
| Campaña de donación | donantes, donación, campañas Confiar / Detenernos / Responder (Lead Ads 2021) | Las de 2026 (depuración de Julián) conservar; las partidas por mes o monto, fusionar en «Total» |
| Producto o tienda | Tienda Nube, compradores, WooCommerce, libros, talleres grabados, asincrónicos | Las dos de la integración de Tiendanube, conservar; el resto, fusionar en «Total» (si hace falta segmentar compradores, un interés, no una lista) |
| Evento o retiro pasado | retiros, talleres, links a Zoom, follow up, inscriptos, Yuimaaru, Noche y Mes de la Gratitud, clubes, Yoga, Pausa, constelaciones, Grehan, etc., con año 2025 o anterior en el nombre o en la fecha de creación | Fusionar en «Total» y archivar |
| Otra | eventos vigentes (2026), segmentos automáticos de Perfit (Contactos sin actividad, inutilizables, con actividad, Compradores 1 a 8), listas del equipo, lo que no matchea | Eventos vigentes: conservar y revisar al terminar. Segmentos automáticos: no se pueden borrar. Equipo: unificar en una. Lo demás: preguntar a Adri |

Regla transversal: una lista con 0 o 1 contacto se propone archivar, sea de la familia que sea (el 30/10 había 17 de una sola persona y 2 vacías).

Límites de la clasificación: es por nombre. Una lista llamada «Educación» puede ser de Presencia o de un curso propio; «Poder la Gratitud» puede ser un taller grabado a la venta o uno pasado. Por eso la columna «criterio» del CSV dice qué regla se aplicó, para discutirla en la reunión. **Supuesto:** que Adri reconoce las listas por el nombre; si no, la fecha de creación y los contactos solo-en-esta son la segunda pista (una lista cuyos contactos están todos en otras listas no pierde a nadie al archivarse).

### 1.4 Qué se puede hacer con las listas por API, y qué no se hizo

La referencia en Apiary (sección Listas → Acciones) documenta, además del alta, modificación y baja: **Clean** (limpia rebotados, desuscriptos, quejas), **Split**, **Duplicate**, **Substract** (saca de una lista los contactos que están en otras), **Sample**, **Join** (une varias listas en una nueva) e **Intersect**. O sea que la unificación en dos maestras se podría hacer por API con Join (crea una lista nueva, no toca las originales) y después borrar las viejas. **No se usó ninguna**: la decisión de qué fusionar es de la reunión, y el 26/10 Julián ya venía uniendo listas desde la pantalla («Unión de listas finalizada»). Queda anotado como opción para después de la reunión, si Julián prefiere que se haga de una vez con el CSV aprobado como entrada.

---

## 2. Export de contactos por API

### 2.1 Qué devuelve la API (documentado en Apiary y confirmado en vivo el 24/11: los campos de las tres llamadas GET coinciden con los de la tabla)

| Llamada | Qué trae | Fuente |
|---|---|---|
| `GET /{cuenta}/contacts` (listado) | Por contacto, **solo `id` y `email`**. Filtros: `q` (búsqueda por email), `filter[state]`, `filter[domain]`, `filter[interest]`, `filter[list]`; paginado `offset` / `limit` (ejemplo con 20; `perfit.py` pide 500 y Perfit lo acepta: confirmado en vivo el 26/10 y el 2/11, cuando la plataforma leyó la lista de la Frase) | Apiary, Contactos → Listado y búsqueda; `perfit.py` |
| `GET /{cuenta}/contacts/{id}` (detalle) | `id`, `email`, `firstName`, `lastName`, `gender`, `language`, `preferredFormat`, `source`, `state`, `quality`, `lastMailed`, `lastAction`, `created` (fecha de alta), `lastModified`, `inactivated`, `lists` [{id, name}], `interests`, `customFields` | Apiary, Contactos → Elemento → Obtener contacto |
| `POST /{cuenta}/contacts/export` | Cuerpo opcional `listId`, `state`, `interestId`. Responde 201 con una **tarea** (`type: CONTACT_EXPORT_TASK`, `state: QUEUED`, `fileName: <cuenta>-<fecha>.csv`) | Apiary, Contactos → Acciones → Export |
| `POST /{cuenta}/lists/{id}/export` | Lo mismo, para una lista | Apiary, Listas → Acciones → Export |
| `GET /{cuenta}/tasks/{id}` | Estado de la tarea: `state` (QUEUED, PROCESSING…), `completed` (0 a 1), `eta`, `result` | Apiary, Tareas → Obtener una tarea |

Entonces la respuesta a «¿la API devuelve los contactos completos?» es: **sí, pero no en el listado**. Hay dos caminos:

- **Camino A, detalle uno por uno:** `GET /contacts` para los ids y después `GET /contacts/{id}` por cada uno. Trae todo (email, nombre, estado, listas, fecha de alta). Para ~28.900 contactos son ~28.900 pedidos. **Medido el 24/11 sobre 50 contactos: 0,9 s por pedido (45 s los 50), es decir unas 7 horas para los 27.853 de la cuenta**, sin que apareciera ningún 429 ni 503 en toda la corrida (unos 320 pedidos de listado más los 50 de detalle). No hay límite documentado de pedidos por hora para la Contacts API (la página de errores solo menciona un 503 «el servidor está limitando el acceso al recurso», sin números: https://developers.myperfit.com/contacts-api/manejo-de-errores).
- **Camino B, tarea de export:** un POST que encola un CSV. Es el mismo export de la pantalla, pero por API. **Lo que la referencia no dice:** qué columnas trae el CSV ni **cómo se descarga el archivo** cuando la tarea termina (en el ejemplo `result` es `null` y `fileName` es un nombre, no una URL). Es un POST: crea una tarea en la cuenta, no modifica contactos ni listas, pero **no se ejecutó** en esta sesión porque la consigna fue solo lectura; es la primera prueba a hacer cuando Franco lo autorice (un export de una lista chica, por ejemplo «Equipo Interno», 31 contactos), y es una de las preguntas a soporte.

Lo que la API **no** da, según la referencia completa de Apiary: campañas (crear, cargar HTML, programar o enviar); la sección «Reportes Campañas» solo lee métricas de campañas ya enviadas. Confirma lo verificado el 20/11.

### 2.2 El export desde la pantalla

Julián intentó bajar una lista el 24/11 y no salió (Fathom). El centro de ayuda de Perfit (ayuda.myperfit.com) no resolvió DNS el 24/11 desde acá, así que no se pudo leer el instructivo del export. **Supuesto, de la referencia:** el export de pantalla es la misma tarea asincrónica (`CONTACT_EXPORT_TASK`): el archivo no baja al instante, queda en una cola de tareas y se avisa cuando está. Si Julián esperaba una descarga directa, puede que la tarea haya quedado encolada. Se le pregunta a soporte dónde queda el archivo.

### 2.3 Consulta a soporte de Perfit (redactada, no enviada)

Para mandar desde administracion@ o desde la cuenta de Julián, a soporte de Perfit (desde la app, Ayuda → Contactar soporte; o a dev@myperfit.com para lo de la API, mail que figura en la tarjeta del 23/10 como contacto de desarrolladores). Franco la revisa antes de enviarla.

> Asunto: Export completo de contactos por API y tope de eventos de Custom Triggers (cuenta viviragradecido)
>
> Hola, escribo desde la Fundación Vivir Agradecidos (cuenta viviragradecido). Estamos ordenando las listas de la cuenta (184 listas, unos 28.900 contactos) y usamos la API v2 con API key. Tengo tres consultas:
>
> 1. **Export de contactos por API.** En la referencia (perfitapiv2.docs.apiary.io) `POST /{cuenta}/contacts/export` y `POST /{cuenta}/lists/{id}/export` devuelven una tarea `CONTACT_EXPORT_TASK` con un `fileName`. ¿Cómo se descarga ese archivo cuando la tarea termina? ¿Qué columnas trae (email, nombre, apellido, estado, listas, fecha de alta, campos personalizados)? ¿Hay un tope de contactos por export o de exports por día?
> 2. **Listado de contactos.** `GET /{cuenta}/contacts` devuelve solo `id` y `email`. ¿Existe algún parámetro para que el listado incluya `firstName`, `lastName`, `state`, `lists` y `created`, o la única forma es pedir `GET /contacts/{id}` uno por uno? Si es uno por uno, ¿cuál es el límite de pedidos por minuto u hora de la Contacts API? (La documentación de errores menciona un 503 por limitación de acceso, sin cifras.)
> 3. **Custom Triggers.** La documentación dice que se reciben hasta 200 eventos por hora y que el resto responde 429 y se descarta. Nosotros mandamos una frase diaria a unos 2.260 contactos por ese mecanismo, lo que lleva 11 horas. ¿Ese tope es por cuenta o por trigger? ¿Se puede ampliar en nuestro plan (25.000 contactos) o con algún plan superior? Si no, ¿qué mecanismo recomiendan para un envío diario automático a 2.000 a 25.000 contactos desde un sistema propio, dado que la API transaccional se discontinuó el 1/3/2026 y la API no permite crear campañas?
>
> Gracias. Quedo atento.

**Supuesto** en la consulta: que el export de la pantalla y el de la API son la misma tarea. Si soporte lo contradice, se corrige el documento.

### 2.4 El tope de 200 eventos por hora, con fuente

«El uso de los custom triggers está limitado a la recepción de un máximo de 200 eventos por hora. Superado este volumen, la API responderá error 429 (too many requests) y los eventos serán descartados.» (https://developers.myperfit.com/custom-triggers/introduccion, leída el 24/11). Nada en la documentación dice si se puede ampliar: va en la consulta. Con 2.262 contactos activos en la lista de la Frase (HANDOFF 24/11) son 12 tandas, unas 11 horas; con 22.500 serían 113 horas, por eso el disparador no sirve para newsletters.

---

## 3. Cómo mandar campañas grandes: tres opciones

Las tres se evalúan para el mismo caso: un newsletter (1 o 2 por mes) a ~22.500 contactos con el HTML que ya genera la plataforma (Herramientas → Newsletter), más la Frase del día diaria a ~2.260. Sin recomendación: cada fila tiene lo que se sabe y lo que falta saber.

| | (a) Agente con control de computadora en la oficina | (b) Migrar a una herramienta con API de campañas (MailerLite o MailPoet) | (c) Seguir a mano en Perfit |
|---|---|---|---|
| **Qué es** | Un programa (modelo con «computer use») que abre la interfaz de Perfit en un servidor de la oficina, pega el HTML, elige la lista y manda la campaña, disparado por la plataforma cuando el newsletter se aprueba | La plataforma crea y programa la campaña por API; la base de contactos vive en la herramienta nueva | Julián entra a Perfit, pega el HTML que descarga de la plataforma, elige la lista y manda (lo que se hace hoy; el de Acción de Gracias del 26/11 sale así) |
| **Qué hay que construir** | Servidor con UPS (Beto lo va a comprar, 24/11) · el agente y sus instrucciones · una cuenta de Perfit para el agente · registro propio de qué mandó · un aviso cuando algo falla | Importar la base (CSV) · verificar el dominio remitente (DNS) · reescribir `perfit.py` y la pieza «newsletter» de la cola para la API nueva · migrar la Frase del día · dar de baja Perfit | Nada |
| **Pros** | Perfit sigue igual (listas, historial, remitentes) · no hay migración de base · el envío queda con el historial y las métricas de Perfit | Envío por API de verdad, sin tope por hora documentado · queda registrado en la plataforma como cualquier pieza (quién aprobó, cuándo salió) · métricas por API · dominio propio autenticado | Cero desarrollo · cero riesgo técnico · Julián controla cada envío |
| **Contras** | Frágil: cualquier cambio de pantalla en Perfit lo rompe (lo señaló Beto) · cuenta compartida: el agente opera con un usuario de la Fundación y Perfit no distingue quién mandó · sin registro en la plataforma salvo que el agente lo anote · un error de clic manda mal a 22.500 · depende de un equipo prendido en la oficina · mantenimiento permanente | Migración: 28.900 contactos, consentimientos y bajas se trasladan tal cual (los desuscriptos deben importarse como desuscriptos) · hay que reconstruir plantillas y automations que se usan (Bienvenida Círculo de Gratitud, Yoga, Pausa) · dos herramientas conviviendo durante la transición · precio en dólares | Depende de una persona · se repite cada vez · la plataforma no sabe si salió ni cuándo (hoy el newsletter no se ata a una campaña de Perfit: `metricas_perfit.py`) |
| **Costo** | Perfit sigue: ARS 156.663,50/mes (plan 25.000, 50 % de descuento, sube todos los meses; auditoría 30/10) + servidor (lo compra Beto; precio no cotizado) + consumo del modelo por corrida (**sin cotizar**: depende de cuántos pasos de pantalla lleve una campaña) | MailerLite (leído el 24/11, facturación mensual, en USD): Comfort 1.000 = 19 · 10.000 = 89 · 25.000 = 179; Power 1.000 = 39 · 10.000 = 129 · 25.000 = 239. Anual 10 % menos (1.000: 17,10 / 35,10; 10.000: 80,10 / 116,10; 25.000: 161,10 / 215,10 por mes). ONG: 30 % de descuento, no acumulable con el anual (FAQ de la página). **Ojo:** el HTML propio por API («emails.*.content») «no está disponible en todos los planes»: hay que confirmar en cuál antes de contratar. MailPoet Business (leído el 24/11): 1.500 = 20 · 10.000 = 80 · 25.000 = 200 USD/mes (anual: 170 en 25.000); no tiene escalón de 1.000 (va de 500 a 1.500); ONG 20 % a pedido (página de precios). Incluye el servicio de envío. Perfit se da de baja | Perfit: ARS 156.663,50/mes, sube ~2,5 % por mes (auditoría 30/10) + el tiempo de Julián por envío |
| **Precio hoy de Perfit, para comparar** | ARS 156.663 ≈ US$ 101 al oficial (tarjeta, 23/10) | ídem | ídem |
| **Listas: qué pasa con las 184** | Se limpian igual (reunión con Adri); el agente usa la maestra Total | Se importan solo las dos maestras (Total y Frase del día) más los intereses que se quieran conservar: la migración es la ocasión de no llevar las muertas | Se limpian igual |
| **Frase del día** | Sigue como hoy: custom trigger, 200/hora, 11 horas por día. El agente no la toca | MailerLite: una campaña diaria por API al grupo «Frase del día» (crear + programar: dos llamadas documentadas), sin el tope de 200/hora; sale a la hora elegida. MailPoet: **sin verificar** si su API crea y manda newsletters (la documentación de la API dio 404 el 24/11; por lo que se sabe cubre suscriptores y listas; hay que confirmarlo antes de elegirlo). Hasta que la herramienta nueva esté probada, la Frase sigue por Perfit | Sigue como hoy |
| **Qué falta para decidir** | Cotizar el consumo del modelo por campaña · probar una campaña a una lista de prueba y ver cuántas pantallas tiene el flujo de Perfit · definir quién revisa antes de que el agente apriete «Enviar» | Confirmar en qué plan de MailerLite entra el HTML por API · confirmar si MailPoet manda newsletters por API · probar con 10 a 15 personas del equipo (lo pidió Beto el 26/10) · cotizar en pesos al día de la decisión | Nada: es lo que hay |

Notas sobre la tabla:
- Los precios de MailerLite salen de la calculadora de su página con la cantidad de suscriptores puesta a mano (1.000, 10.000, 25.000) el 24/11; los de facturación mensual para 1.000 y 10.000 se leyeron como anual ÷ 0,9 (el 25.000 mensual se vio en pantalla: 179 y 239, que coincide con la regla). Los planes se llaman Comfort y Power desde 2026 (los «Growing Business» y «Advanced» de las notas de septiembre ya no existen). Comfort limita los envíos a 10 veces el escalón de suscriptores por mes; Power es ilimitado hasta 200.000.
- MailPoet es un plugin de WordPress: corre dentro del sitio (viviragradecidos.org está en WordPress.com con plugins; **sin verificar** que el plan actual lo admita y que el cron de WordPress.com aguante envíos de 22.500). El envío con su servicio exige DKIM y DMARC del dominio (dos CNAME y dos TXT), verificación manual.
- MailerLite factura por suscriptores activos: los desuscriptos y rebotados no cuentan (FAQ de precios). Con 22.552 activos (30/10) entraría en el escalón de 25.000.
- La opción (a) usa un modelo con control de computadora. **Supuesto** no cotizado en esta sesión: el costo por corrida es el de los tokens de pantalla; se mide con una prueba.

---

## 4. Qué queda abierto

1. Correr `perfit_listas.py` cuando la clave esté en local y completar 1.2, el CSV y el Sheet de la carpeta maestra.
2. Franco decide si se ejecuta la prueba del export por API (POST a una lista chica) y si se manda la consulta a soporte.
3. Antes de la reunión con Adri: que Julián marque en el CSV qué listas ya fusionó (las «Histórico OCT/2026»).
4. Para la decisión de la opción (b): confirmar plan de MailerLite con HTML por API; confirmar API de MailPoet; prueba con el equipo.
