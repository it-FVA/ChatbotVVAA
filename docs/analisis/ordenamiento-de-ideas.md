# FVA — Ordenamiento de ideas

*Documento de trabajo para ordenar lo investigado. No es el reporte final; es el mapa para pensar y decidir con Beto.*

---

## 1. La visión (en una línea)

Construir un **corpus único** con todo el contenido de la Fundación (web, YouTube, libros de Br. David), buscable **por significado**, del que salgan **automáticamente** las piezas para cada canal (frase del día, clips, posteos, newsletter).

El objetivo de fondo de Beto: **automatizar absolutamente todo, al menor costo posible.**

---

## 2. Lo que YA está construido y funcionando

Esto no es teoría: está hecho y probado.

- **Corpus único vectorizado:** 12.456 fragmentos = 6.999 web (1.388 artículos, completo) + 3.749 YouTube (96 videos, muestra de 614) + 1.708 de 8 libros de Br. David.
- **Búsqueda por significado:** funcionando, con filtros por autor/fuente/fecha. Modelo `intfloat/multilingual-e5-base`, corre local y gratis.
- **Estructura del proyecto ordenada:** carpetas por fuente (web / youtube / libros / corpus) + scripts claros.
- **Circuito de distribución por email PROBADO de punta a punta:** frase del día → evento por API → MyPerfit → **email entregado** con contenido dinámico (frase, autor, botón). Funcionó.
- **`frases.json`:** las frases como dato reutilizable para *todos* los canales.

---

## 3. Cómo funciona el "cerebro" (embeddings, en criollo)

Cada texto se parte en **fragmentos**. A cada uno se le calcula un **embedding** (una lista de números que representa su *significado*). Los que quieren decir lo mismo quedan "cerca". Cuando buscás un tema, tu búsqueda se convierte en números y la base devuelve los fragmentos **más cercanos por sentido**, no por la palabra exacta.

Flujo: **contenido → fragmentos → vectores → búsqueda por significado → `frases.json` → canales.**

---

## 4. El descubrimiento estratégico más importante

Investigando la distribución, apareció algo más de fondo que el "cómo enviar":

- La base actual es de **28.878 contactos, sin curar.** Si se cura, se puede perder **50% o más**.
- Una lista de email **solo se achica** con el tiempo. **Sin un motor de captación, cualquier canal propio se apaga solo.**
- Entonces el problema real no es "cómo le mando a 28k todos los días", sino **"cómo dejo de depender de una lista que se vacía y construyo un motor que capte y retenga"**.
- **La frase del día es la mejor materia prima de captación** (contenido diario, breve, compartible). Su mayor potencia es como **imán para atraer gente nueva** (redes/web), no solo como envío a una lista estática.

**Embudo que cierra:** Descubrimiento (redes/web, gratis, trae gente nueva) → Captura (formulario/opt-in) → Retención (push al que se anotó).

---

## 5. Factibilidad por canal (lente: automático / mantenimiento / costo)

### Email masivo diario (28k)
- **Perfit no sirve para esto automático:** su única vía automática (Custom Triggers) topa en **200/hora = 4.800/día**; 28k no entra. Las campañas llegan a 28k pero **no se automatizan** (no tiene campañas recurrentes ni API de campañas). La API transaccional de Perfit **está discontinuada**.
- **Sí se puede con otro proveedor.** Ver costos reales en la sección 6.

### WhatsApp masivo diario (28k) — DESCARTADO
- Tarifa marketing Argentina: **€0,0982 por mensaje**, sin descuento por volumen.
- Diario a 28k: **~€85.000/mes (~US$92.000)**. Semanal: ~€12.300/mes. **Inviable por costo.**

### Clips — MUY VIABLE Y BARATO
- **SaaS (Opus Clip / Vizard):** US$15–30/mes, el de menor mantenimiento. Corta, reencuadra vertical, subtitula, programa/postea. En planes baratos queda un humano que sube/aprueba; el "100% sin humano" requiere su API (plan Enterprise, caro) o pegamento (Zapier/Make).
- **Pipeline propio:** ffmpeg (gratis) + nuestros timestamps + subtítulos que ya tenemos + **API de Instagram (gratis)**. Más control, corrida casi gratis, pero **más armado** y hardware (ver sección 7).

### Web + Redes — GRATIS Y AUTOMATIZABLE
- **Web:** el sitio es WordPress → su **API REST** publica/actualiza gratis.
- **Instagram/Facebook:** **Graph API de Meta gratis** (50–100 posteos/día). El "peaje" no es plata: es el **trámite de App Review + verificación de negocio** de Meta (tiempo).
- Son **canales propios/alquilados** ideales para lo diario a costo casi nulo; redes es sobre todo **descubrimiento**.

### Generación de contenido con IA — CASI GRATIS
- La generación es **una vez por pieza, no por los 28k** → volumen minúsculo.
- Costo anual: **centavos a ~US$7** (DeepSeek el más barato; Claude/Gemini/GPT sólidos en español).
- Mucho **ni necesita IA**: selección desde el corpus + plantillas, y las tarjetas visuales se renderizan con HTML→imagen (gratis).

---

## 6. Costos reales de email (verificados)

Lista ~28–30k, envío diario. Números de tablas oficiales salvo donde se aclara.

| Proveedor | Precio a 30k | Modelo | Automatización | Nota |
|---|---|---|---|---|
| **MailerLite** (Growing Business) | **US$189** (~**US$132 con 30% ONG**) | Por suscriptor, envíos ilimitados | **RSS "llave en mano" (cero humano)** | Mejor combo precio/simpleza |
| **Mailchimp** (Standard) | ~US$310 | Por contacto | **RSS "llave en mano"** | Igual que MailerLite pero más caro |
| **Amazon SES** | ~US$110 | Por email | Automático pero **todo a construir** | Más barato en papel; no cumple "mantenimiento nulo" |
| **Brevo** | ~US$300–500+ | Por email | API (cron) | Caro a frecuencia diaria |
| **Doppler** (argentino) | **A cotizar** | Por contacto, ilimitado | Automation/API | Local, español, **paga en pesos** |

**Dos mecanismos para automatizar:**
- **A — RSS llave en mano** (MailerLite, Mailchimp): publicamos la frase en un feed, la plataforma manda sola. Cero humano, cero servidor.
- **B — Disparo por API** (Brevo, Doppler, SES): un cron chico (ya lo tenemos casi hecho) pega a su API cada día.

---

## 7. Infraestructura "siempre encendida"

- **Linode (lo tiene Beto):** ideal como **cerebro headless** (envío, cron, web, posteos). **Solo Linux** (no Windows); no hace falta escritorio gráfico. Nanode US$5, 4GB US$24, 8GB US$48.
- **La traba conocida:** IP de datacenter → **YouTube bloquea la descarga de video** (nos pasó con la transcripción). Solo afecta *ese* paso.
- **Solución limpia:** **archivar los 614 videos una vez** → los clips se cortan de esos archivos, sin tocar YouTube. Videos nuevos: bajar cada uno **una vez** (ocasional) desde IP residencial o con **proxy residencial (~US$10–30/mes)** para que sea 100% automático.
- **Re-vectorizar es incremental** (solo el video nuevo), rápido y barato; ideal dispararlo cuando aparece un video nuevo.

---

## 8. Las disyuntivas para decidir con Beto

1. **"100% automático + mantenimiento nulo" vs. "lo más barato":** el SaaS/RSS (MailerLite, Mailchimp) cumple lo primero por una cuota; SES es más barato pero es construir/mantener infra. *El combo perfecto de los tres no existe: se eligen dos.*
2. **¿Push diario a los 28k, o presencia diaria gratis (web/redes) + push a un subconjunto opt-in?** Lo primero es lo caro y delicado (entregabilidad, fatiga).
3. **Curación de la base:** imprescindible, aunque se pierda 50%. Pero **hay que emparejarla con un motor de captación**, o el activo se vacía.
4. **Qué proveedor de mail** (candidato fuerte: MailerLite + RSS).

---

## 9. Escenario recomendado (borrador de menor costo, automático)

- **Cerebro:** Linode headless (~US$5–24/mes) + videos archivados.
- **Email:** MailerLite + RSS (**~US$132–189/mes**), cero humano.
- **Clips:** Opus/Vizard (~US$15–30) para arrancar; pipeline propio después si se quiere control.
- **Web + Instagram:** APIs gratis (WordPress + Meta) + trámite Meta.
- **Frase diaria:** gratis en web/redes; el mail como refuerzo (frecuencia a definir).
- **IA de textos:** centavos.
- **WhatsApp:** fuera.

**Piso estimado: ~US$150–230/mes** para un stack multicanal 100% automático (el grueso es el mail).

---

## 10. Lo que falta confirmar (para no inventar nada)

- Cotización exacta de **Doppler** (local, en pesos).
- Precio de **Brevo** a ~866k emails/mes (su calculador).
- Que el **RSS de MailerLite** soporte la frecuencia diaria tal cual la necesitamos (prueba).
- Pasos y demora del **trámite de Meta** (App Review + verificación).
- Tamaño/costo de **archivar los 614 videos** y qué plan de Linode pide el encodeo.
- Estado real de **curación de la base** (cuánto queda vivo).

---

*Con esto ordenado, el próximo paso natural es transformarlo en el reporte para Beto (con escenarios y presupuesto). Pero primero: revisar este ordenamiento y ajustar lo que falte.*
