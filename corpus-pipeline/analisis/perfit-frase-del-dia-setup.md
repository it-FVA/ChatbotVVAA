# Frase del día por mail con Perfit: qué tiene que hacer Franco (26/10/2026)

Decisión de Beto (reunión 26/10): la Frase del día vuelve por mail ya, con el disparador personalizado de Perfit
(200 envíos por hora), como solución provisoria hasta elegir la herramienta de email nueva. El código ya está
(`perfit.py`, `frase_mail.py`, canal `mail` en `programar_frases.py` y `procesar_cola.py`, pantalla en la web).
Faltan los secretos y la automation en Perfit, que son de la cuenta y los pone Franco.

## 0. Lo que ya existe desde agosto (encontrado el 26/10 en `distribucion/`)

En agosto se hizo un test de la Frase del día por Perfit con este mismo mecanismo: `distribucion/README.md`,
`distribucion/enviar_frase_del_dia.py` y la plantilla `distribucion/newsletter/plantilla-myperfit.html`. Según ese
README, en Perfit se activó Custom Triggers y se creó un Automation con la clave **`frase_del_dia_corpus`** y variables
`${frase}`, `${autor}`, `${fuente}`, `${url}` y `${fecha}` (fecha larga con año). El código nuevo manda esos mismos
nombres (y además `imagen_url`, `fecha_iso`, `fecha_texto`, `pie`, `link`) y usa esa clave por defecto, así que **si el
Automation sigue activo no hay que crear nada**: solo verificar en Perfit → Automations que exista y esté activo, y
copiar la URL del webhook de Integraciones → Custom Triggers (`PERFIT_TRIGGER_URL`). Si se quiere sumar la imagen con
la frase encima, agregar `${imagen_url}` a la plantilla.

## 0 bis. Lo que Claude verificó en Perfit el 26/10 (Chrome de franco@, sin tocar nada)

- **Cuenta:** `viviragradecido` (aparece arriba a la derecha y en la URL del webhook). Es `PERFIT_CUENTA`.
- **Custom Triggers:** activado. En Integraciones → Custom Triggers está el «Endpoint para envío de eventos» con el botón
  Copiar: eso es `PERFIT_TRIGGER_URL`.
- **Automation «Frase del Dia (CORPUS)»:** existe y está **activo**, disparador `Custom trigger: frase_del_dia_corpus`,
  sin espera, un envío de email. Iniciados: 0 (nunca se disparó).
- **Lo que falta ahí:** el email del Automation todavía tiene la plantilla por defecto de Perfit (asunto «¡Te damos la
  bienvenida!», logo de la tienda, botón «Leer más», «Contactar»): la plantilla de la Frase del día
  (`distribucion/newsletter/plantilla-myperfit.html`) **nunca se pegó**. Al entrar a «Editar contenido» Perfit avisa
  «Recuperar versión no guardada»: alguien empezó a editarla en su momento y no guardó. Hay que abrir el editor,
  revisar o descartar esa versión, pegar el HTML de la plantilla (bloque de código HTML), poner el asunto
  («Frase del día · ${fecha_texto}») y guardar. Si se quiere la foto con la frase encima, sumar `<img src="${imagen_url}">`.
- **Hecho por Claude el 26/10 (Chrome de franco@), ya guardado en Perfit:** el email del Automation quedó con asunto
  «Frase del día · ${fecha_texto}», preheader `${frase}`, un bloque de imagen con `${imagen_url}` (la foto con la frase
  encima) arriba de `${frase}` y `— ${autor}`, el botón «Leer más» (enlace `${url}`), y el pie de siempre; se borró el
  bloque «¿Tuviste alguna duda? / Contactar» de la plantilla de bienvenida. Queda el logo de «Tienda online» arriba:
  si Julián quiere otro, se cambia desde «Editar contenido». La versión no guardada del 19/8 era la plantilla por
  defecto, no se restauró.
- **API key:** Integraciones → «API para desarrolladores» → link «obtener un API Key» (lleva al Perfil). Es `PERFIT_API_KEY`.
- **Lista:** la de la Frase del día (3.140) se elige cuando Julián termine; nombre exacto o id → `PERFIT_LISTA_FRASE`.

## 1. En Perfit (con el usuario administración@)

1. **API key.** Perfit → Perfil → *API key* (si no existe, generarla). Es `PERFIT_API_KEY`.
2. **Nombre de la cuenta.** Es el `micuenta` que aparece en la URL de la API (`https://api.myperfit.com/v2/micuenta/…`)
   y en los links de Perfit. Es `PERFIT_CUENTA`. Si no está claro, el chat de soporte de Perfit lo dice en un minuto.
3. **Custom Triggers.** Perfit → Integraciones → *Custom Triggers* → activar. Perfit muestra una URL del tipo
   `https://webhooks.myperfit.net/events/customtriggers/<cuenta>/init/<id1>/<id2>`. Es `PERFIT_TRIGGER_URL`
   (lleva las claves adentro: es secreta).
4. **La automation.** Perfit → Automations → nueva → disparador «Custom trigger» → clave del evento `frase_del_dia_corpus` (la que ya existe)
   → acción «Enviar email». Plantilla del mail con las variables del contexto del evento (Perfit las muestra como
   `{{context.nombre}}` o parecido; confirmar en el editor):
   - `frase` (el texto), `autor`, `fuente` (vacío por ahora), `url` (el sitio)
   - `imagen_url` (la foto con la frase encima, 1080×1080, ya alojada en WordPress; va como imagen del mail)
   - `fecha` («lunes 27 de octubre de 2026»), `fecha_iso` (AAAA-MM-DD), `fecha_texto` («lunes 27 de octubre»)
   - `pie` (los hashtags) y `link` (el sitio)
   Asunto sugerido: «Frase del día · ${fecha_texto}» (en Perfit las variables del contexto van como `${nombre}`, según la plantilla de agosto). Remitente: el de siempre.
   Activar la automation.
5. **La lista.** Cuando Julián termine la depuración, el nombre exacto o el id de la lista de la Frase del día
   (hoy 3.140 contactos). Es `PERFIT_LISTA_FRASE`. El sistema lee los contactos **activos** de esa lista por la API,
   no hace falta exportar nada; cada día toma la lista como esté en ese momento.

## 2. Secretos (los pega Franco, nunca Claude)

| Variable | Dónde | Valor |
|---|---|---|
| `PUBLICAR_MAIL` | Render (ya está en `simulado` por render.yaml) + GitHub Actions secrets + local | `simulado` para probar sin mandar; `real` para mandar |
| `PERFIT_API_KEY` | Render + GitHub Actions + local | paso 1 |
| `PERFIT_CUENTA` | ya está (`viviragradecido`, en render.yaml y cola.yml) | — |
| `PERFIT_TRIGGER_URL` | Render + GitHub Actions + local | paso 3 |
| `PERFIT_LISTA_FRASE` | Render + GitHub Actions + local | paso 5 |

GitHub Actions: repo `it-FVA/ChatbotVVAA` → Settings → Secrets and variables → Actions (la cola corre ahí cada 15 min).
Render: servicio `fva-api` → Environment (la API usa Perfit para la pantalla y el botón de prueba).
Local: `.streamlit/secrets.toml` (procesar_cola y la API local los leen de ahí).

## 3. Probar, en este orden

1. Con `PUBLICAR_MAIL=simulado`: Administración → Configuración → Frase del día → cargar los mails de prueba del equipo
   (10 a 15) y guardar. En Frase del día → panel «Frase por mail» → «Probar el mail de hoy»: registra sin mandar.
2. Pasar a `PUBLICAR_MAIL=real` en Render y volver a apretar «Probar el mail de hoy»: tienen que llegar los mails a
   la lista de prueba. Si no llegan, mirar en Perfit → Automations si el evento entró (y la clave es `frase_del_dia_corpus`).
3. Prender el canal `mail` en Configuración → Canales y poner `PUBLICAR_MAIL=real` también en GitHub Actions. Esa
   misma tarde a las 15:00 (config `frase_mail_inicio`) la cola arma la lista y empieza a mandar de a 50 por pasada;
   el panel muestra enviados / pendientes / errores. A la mañana están todos.

## 4. Lo que hay que saber

- Perfit descarta con 429 lo que pasa de 200 por hora: por eso 50 por pasada de 15 minutos. Si Perfit frena, la tanda
  para y sigue en la pasada siguiente, no se pierde nada.
- Solo se manda a contactos en estado *active* de la lista (los rebotados, desuscriptos y marcados como spam quedan
  afuera solos).
- El mail es un canal más del calendario: si la frase de un día se mueve o se salta, el mail también.
- Costo: el disparador entra en el plan actual de Perfit; no hay costo extra por evento (verificado en la doc el
  26/10; confirmar con Perfit si cambia el plan).
