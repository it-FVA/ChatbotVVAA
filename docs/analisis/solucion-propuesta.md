# FVA — Solución propuesta (punta a punta)

*Nuestra propuesta, diseñada con el input de Beto: automatizar todo, al menor costo, multicanal desde un solo cerebro. Documento de trabajo.*

---

## Principio rector

**Un cerebro, muchos canales.** El contenido se procesa una sola vez y de ahí sale, automáticamente, la frase del día a cada canal. Nos quedamos en **SaaS** donde se pueda (menos mantenimiento) y usamos lo **gratis** donde exista. Los pilares tienen que ser **perpetuos y estables** ("no se caen nunca").

---

## 1. El cerebro (núcleo) — vive en un Linode

Un servidor Linode headless que concentra todo:

- **Corpus único** (web + YouTube + libros) con embeddings + búsqueda por significado. *Ya está hecho.*
- **La frase del día** seleccionada del corpus (`frases.json`).
- **Videos archivados** una vez (para cortar clips sin depender de YouTube). Se pueden guardar barato en Object Storage (US$0,02/GB).
- **Orquestador diario** (cron) que elige la frase y **publica un feed RSS**. Ese feed alimenta email y web.

**Sistema operativo:** Ubuntu Server LTS (headless, 5 años de soporte). Plan recomendado: **4 GB RAM (~US$24/mes)** para que el modelo de vectorización entre cómodo.

**Rotación perpetua:** la rotación de frases vive en **nuestro cron**, no en el SaaS. Cada día toma `frase[día % N]`. El módulo la hace **infinita**: 365 frases repiten al año, 720 a los 2 años, o del corpus entero años sin repetir; al terminar, recomienza sola. Perpetua porque el cron y el SaaS están **siempre encendidos**.

**Respaldo y migración:** con **Backups de Linode** (~US$2–10/mes) e **Imágenes/snapshots** se captura el disco entero (OS + apps + credenciales). Para migrar de server o subir de plan (cada ~5 años), se **despliega desde la imagen** y queda todo idéntico. Clon exacto, migración indolora.

---

## 2. Ingesta de contenido nuevo

- **Web:** API de WordPress. *Ya está hecho.*
- **Libros:** PDF → texto → vectorizar. *Ya está el proceso.*
- **YouTube (videos nuevos) — flujo manual mínimo:** como YouTube bloquea la descarga desde el server (IP de datacenter), una persona **baja el video desde su compu y lo suelta en una carpeta compartida** (Google Drive/Dropbox). El servidor la revisa con `rclone` (gratis), detecta el archivo nuevo y hace **todo lo demás automático**: transcribe (AssemblyAI) → fragmenta → **vectoriza incremental** (solo el video nuevo). Tarea humana: ~2 minutos, sin nada técnico.

**Sobre la vectorización:** corre en **CPU** (no necesita placa de video) y es **incremental** (liviana, minutos). Se programa en una **ventana tranquila** (ej. 3 AM), **después** del envío de la frase y los clips, y corre sola cuando hay material nuevo. No traba el servidor.

---

## 3. Distribución: los canales (pilares)

**El problema, simple:** partiendo de una base de N contactos (28k, curada o no), ¿cómo le entregamos la frase del día por cada canal, automático y perpetuo?

| Canal | Cómo se automatiza | Costo | Rol |
|---|---|---|---|
| **Email** (a los que la quieren en su casilla) | SaaS con **RSS-to-email**: el cron publica la frase en el feed y el SaaS la manda diario, solo. | MailerLite ~US$132 (con dto. ONG) / Mailchimp ~US$310 | Push, llave en mano |
| **Web** (el sitio) | Bloque "Frase del día" que lee el feed / API de WordPress. | Gratis | Presencia |
| **Instagram / Facebook** | Auto-post diario (imagen o Reel) por la Graph API de Meta. | Gratis (+ trámite Meta) | Descubrimiento |
| **Clips** (Reels/TikTok) | SaaS (Opus/Vizard) con **su propio auto-post** (sin API). Desde los videos archivados. | US$15–30 | Descubrimiento |

**Email:** Perfit (lo actual) **no** sirve para envío diario automático (topa en 4.800/día, sin campañas recurrentes). Proponemos **MailerLite (RSS)** principal y **Mailchimp** alternativa.

**Instagram:** los clips se publican por la **Graph API (gratis)** o por el **auto-post del propio Opus/Vizard**. Requiere cuenta Business + Página de Facebook + App Review. Reel: 9:16, 5–90 s, MP4 H.264.

**Clips (Opus vs Vizard):** ambos **postean solos** (sin API) y **sostienen los 365 días** (generan muchos clips por video y se programan repartidos; el límite es de minutos de video procesados, no de posteos). *Opus:* mejor selección de momentos "virales". *Vizard:* más clips por dólar y más plataformas. **Recomendación:** probar los dos con videos reales de FVA y elegir por calidad.

---

## 4. Embudo de captación (para hacer crecer N)

- **Descubrimiento:** la frase diaria en redes/web (gratis) atrae gente nueva.
- **Captura:** un formulario/landing → alta en el email.
- **Retención:** la frase diaria llega a quienes la eligieron.

Así N = personas que **quieren** la frase, y el embudo lo hace crecer.

---

## 5. Costos del plan (solo lo que usamos)

| Pieza | Costo mensual |
|---|---|
| Linode (cerebro, 4 GB) | ~US$24 |
| Backups Linode | ~US$5–10 |
| Mantenimiento (Jorge, tiempo interno ~2–4 h/trim.) | — (o gestión administrada US$50–100) |
| Email SaaS (MailerLite con ONG / Mailchimp) | ~US$132 / ~US$310 *(a validar)* |
| Clips (Opus / Vizard) | US$15–30 |
| Web + Instagram (APIs) | Gratis |
| Proxy residencial (opcional, para bajar video) | US$0–30 |
| **Total estimado** | **~US$180–250/mes** |

El grueso es el email. Todo lo demás es gratis o casi.

---

## 6. Mantenimiento del server — tareas para Jorge

Son pocas y chicas (conoce Ubuntu/servidores más que nosotros):

1. Verificar que los servicios corran (cron de envío, posteo, vectorización).
2. Confirmar que los **parches de seguridad automáticos** (`unattended-upgrades` + Livepatch) se aplicaron.
3. Revisar **espacio en disco** (videos archivados) y limpiar/rotar si hace falta.
4. **Renovar tokens** que caduquen (ej. token de Instagram cada ~60 días — se puede automatizar).
5. Verificar que los **backups** corran.
6. **Upgrade mayor de Ubuntu LTS** cada ~2 años (con imagen previa por seguridad).
7. Monitorear **logs/errores** del pipeline (ej. si un envío falló).
8. **Migración de servidor** cada ~5 años (vía imagen/clon).

---

## 7. WhatsApp — FUERA del plan (sección aparte, como referencia)

Se analizó y **se deja fuera de los pilares** por costo y, sobre todo, por riesgo. Dos vías posibles:

- **A) Mensaje a cada contacto (Business API oficial):** estable, pero **carísimo**. Marketing en Argentina **€0,0982/mensaje**, sin descuento por volumen → **~€85.000/mes (~US$92k)** para 28k diarios. Inviable.
- **B) Publicar en un Canal de WhatsApp (difusión):** el Canal es **gratis**, pero **automatizarlo requiere APIs no oficiales** (WAHA gratis self-host, o Whapi ~US$35). El problema **no es el costo, es el riesgo:** estas herramientas hacen ingeniería inversa de WhatsApp Web y Meta **las detecta y banea a nivel de red**. Dato: **~68% de cuentas baneadas dentro de los 12 meses**; suelen durar **2–8 semanas**. Whapi da guías de calentamiento para mitigar, pero **no elimina** el riesgo.

**Conclusión:** WhatsApp **no cumple** el estándar de "automatización perpetua que no se cae". Se lo deja como **posible extra** solo si se asume el riesgo, con **número dedicado** (nunca el de la Fundación) y Whapi para minimizarlo. No es parte del plan central.

---

## 8. Qué YA tenemos hecho (no arrancamos de cero)

- Corpus único vectorizado (12.456 fragmentos) + búsqueda por significado.
- Frase del día **probada de punta a punta por email** (funcionó).
- `frases.json` reutilizable para todos los canales.
- Estructura del proyecto ordenada.

---

## 9. Lo que hay que validar sí o sí antes de presentar

1. **Email SaaS:** que el RSS-to-email de **MailerLite/Mailchimp** ande diario a 28k, con buena entregabilidad; confirmar **costo exacto** y **descuento ONG**.
2. **Clips:** probar **Opus vs Vizard** con videos reales y comparar calidad/costo.
3. **Instagram:** pasos y demora del **trámite de Meta** (App Review + verificación).
4. **Base:** estado de curación (cuántos quedan activos y con qué calidad).

---

*Próximo paso: validar los 4 puntos (sobre todo el email SaaS) y, con eso firme, armar el documento final de propuesta + presupuesto para Beto.*
