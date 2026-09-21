# Distribución — Frase del día

Circuito de distribución de la "Frase del día" a partir del corpus. Primer canal: **email/newsletter (MyPerfit)**.

## Archivos

    frases.json                     Las 7 frases (dato reutilizable para todos los canales)
    enviar_frase_del_dia.py         Dispara el envío por MyPerfit (Custom Trigger)
    newsletter/
      plantilla-myperfit.html       Plantilla para pegar en el Automation de MyPerfit
      dia-1..7.html                 Los 7 emails ya renderizados (para ver o importar a mano)
      preview.html                  Los 7 juntos, para previsualizar

## Por qué Custom Triggers (y no "crear campaña por API")

La API de envíos **transaccionales de MyPerfit fue discontinuada** y la API pública no
expone "crear y enviar campaña". El camino soportado para automatizar es:
**Custom Trigger → Automation con contenido dinámico**. El script dispara un evento con
la frase del día en el `context`, y un Automation en MyPerfit envía el email usando esas
variables. Límite: 200 eventos por hora.

Nota de seguridad: este test **no usa la API key** de la cuenta (esa es para sincronizar
contactos). Usa la **URL secreta del webhook** de Custom Triggers, que va en una variable
de entorno — nunca en el código ni en el chat.

## Configuración (una sola vez, en MyPerfit)

1. **Activar la integración:** en MyPerfit, ir a *Integraciones > Custom Triggers* y
   activarla. Copiar la **URL del webhook** que aparece (es secreta).

2. **Crear el Automation:** en el catálogo de automations va a aparecer la categoría
   *Custom Triggers*. Crear uno nuevo, y en su configuración poner la trigger key:

       frase_del_dia_corpus

3. **Diseñar el email del Automation:** pegar el contenido de
   `newsletter/plantilla-myperfit.html` en el editor de código del email. Usa las
   variables `${frase}`, `${autor}`, `${fuente}`, `${url}` y `${fecha}`, que se completan
   solas con lo que manda el script.

4. **Activar el Automation** (los inactivos no se disparan).

5. Asegurarse de que el email de prueba exista como **contacto** en la cuenta.

## Cómo probar el envío

En la terminal, cargar la URL secreta en una variable de entorno (no queda en el código):

**Windows (cmd):**

    set PERFIT_TRIGGER_URL=https://webhooks.myperfit.net/events/customtriggers/....

Y disparar:

    cd distribucion
    python enviar_frase_del_dia.py --contacto vos@ejemplo.com

Opciones:

    python enviar_frase_del_dia.py --contacto vos@ejemplo.com --dia 3   (forzar la frase N)
    python enviar_frase_del_dia.py --contacto a@x.com,b@y.com           (varios destinos)

Sin `--dia`, elige la frase cuya fecha coincide con hoy; si ninguna coincide, rota por día.

## Variables de entorno

    PERFIT_TRIGGER_URL    (obligatoria) URL secreta del webhook de Custom Triggers
    PERFIT_TRIGGER_KEY    (opcional)   trigger key del Automation. Por defecto: frase_del_dia_corpus
    PERFIT_TEST_CONTACT   (opcional)   email de prueba por defecto

## Para escalar (más adelante)

Para enviar a toda una lista, hoy habría que disparar un evento por contacto respetando
el límite de 200/hora, o programar campañas desde la interfaz de MyPerfit. Lo vemos cuando
cerremos el test con un destinatario.
