# Analíticas en la app: qué se puede traer por API, canal por canal

Investigación del 8/11/2026 sobre documentación oficial de Meta, Google, Perfit y WordPress.com. Responde al pedido del 8/11: «que la app sea el centro de métricas de evolución de campañas, para que sepamos cómo nos está yendo». Lo que no se pudo confirmar con fuente oficial está marcado **sin confirmar**.

## Hoy

- La app registra todo lo que se publica: pieza, canal, fecha, quién la hizo, en qué proyecto está. Los Proyectos ya funcionan como campañas («Lo común nos convoca» tiene sus 3 piezas adentro).
- El Dashboard de Administración mide la actividad interna (conversaciones, piezas, recortes, costo de OpenAI). No mide alcance.
- Lo que vio la gente vive en cada plataforma: Instagram, Facebook, YouTube Studio, Perfit y las estadísticas de WordPress.com. Hoy hay que entrar a cinco lugares.

## El problema

Dos preguntas distintas se mezclan en «métricas»:

1. **Cuánto hicimos**: campañas, piezas por canal, ritmo en el tiempo. Sale de nuestra base, sin ninguna API externa.
2. **Cuánto llegó**: alcance, vistas, interacciones, aperturas, clics, visitas. Depende de cada plataforma, cada una con sus permisos, sus demoras y sus reglas.

La primera se puede tener en días. La segunda es un trabajo por canal, y no todos los canales la permiten.

## Qué da cada plataforma

| Canal | Métricas clave disponibles | Permisos o tokens | ¿Revisión nueva de la plataforma? | Esfuerzo | Fuente |
|---|---|---|---|---|---|
| Instagram (cuenta profesional) | Por pieza: alcance, vistas, me gusta, comentarios, guardados, compartidos, interacciones, visitas al perfil, seguidores ganados. Reels: tiempo promedio de visualización, tasa de salto. Historias: alcance, vistas, respuestas, clics en el link, navegación (solo 24 h). Cuenta: alcance, vistas, cuentas que interactuaron, altas y bajas de seguidores, demografía. | `instagram_manage_insights` (los otros ya los tenemos) con el token de página | No, en acceso estándar sobre activos propios. Sí, si se quisiera acceso avanzado | Medio: las historias vencen a las 24 h, hay que capturarlas con un webhook o un cron | [ig-media insights](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-media/insights) · [niveles de acceso](https://developers.facebook.com/docs/graph-api/overview/access-levels/) |
| Facebook (página) | Por posteo: vistas, clics, reacciones por tipo, actividad, vistas de video. Página: vistas, vistas únicas, interacciones, seguidores, visitas a la página. | `read_insights` + `pages_read_engagement`, token de página con tarea «analizar» | No, en acceso estándar | Bajo a medio. Ojo: Meta podó métricas en 3/2024, 9/2024 y 11/2025, y en 6/2026 saca las impresiones únicas. Las series no son comparables con el histórico | [changelog Pages API](https://developers.facebook.com/documentation/pages-api/changelog) |
| YouTube | Por video y por canal: vistas, minutos vistos, duración promedio, porcentaje visto, me gusta, comentarios, compartidos, suscriptores ganados y perdidos, fuentes de tráfico, retención. **No da impresiones ni CTR de miniatura** (solo en YouTube Studio). Demora de 48 a 72 h. | Scopes nuevos `yt-analytics.readonly` y `youtube.readonly` (pantalla de consentimiento nueva) | No hay auditoría aparte: es el mismo proyecto. Conviene declarar el uso de analytics en la auditoría en curso | Medio. Reglas propias: datos guardados mientras dure la autorización, reconfirmar cada 30 días, no crear métricas derivadas | [reports.query](https://developers.google.com/youtube/analytics/reference/reports/query) · [políticas](https://developers.google.com/youtube/terms/developer-policies) |
| Perfit (newsletter) | Confirmado: eventos por mail (enviado, abierto, clic, baja, rebote) en `/activity` y por webhooks. **Sin confirmar vigente**: `/campaigns/{id}/metrics` con enviados, entregados, aperturas, clics, rebotes, bajas (está en el blueprint de 2017, no en la doc actual). No hay API de reportes de automations (la Frase del día es una automation). | API key por usuario, encabezado Bearer. **Sin confirmar** si la key está en todos los planes | No, solo pedir la key | Bajo si `/metrics` sigue vivo. Medio o alto si hay que reconstruir por campaña desde `/activity`. Alternativa: exportar Excel desde Campañas | [developers.myperfit.com](https://developers.myperfit.com/) · [blueprint 2017](https://raw.githubusercontent.com/perfitdev/apiblueprint/master/apiary.apib) |
| WordPress.com (sitio) | Visitas, visitantes, me gusta, comentarios, seguidores por período; páginas más vistas, referentes, clics salientes, países, términos de búsqueda, UTM; estadísticas de los mails a suscriptores del sitio. | Token OAuth2 de WordPress.com (app registrada, scope `stats`). La contraseña de aplicación del sitio **no sirve** para esta API | No, registrar una app y autorizar una vez | Bajo | [REST API stats](https://developer.wordpress.com/docs/api/rest-api-reference/) · [OAuth2](https://developer.wordpress.com/docs/oauth2/) |
| WhatsApp (grupo común) | Ninguna por API. Solo existen analíticas para una cuenta de WhatsApp Business con Cloud API. | — | — | Solo indirecto: links con UTM o acortador propio y contar clics | [WhatsApp analytics](https://developers.facebook.com/docs/whatsapp/business-management-api/analytics) |

## Las alternativas

**A. Primero lo nuestro: «cuánto hicimos» en la app.** Una pantalla de Campañas que, por proyecto y por canal, muestre piezas publicadas, programadas y en aprobación, con su línea de tiempo.
- A favor: sin permisos, sin esperas de terceros, en pocos días; ordena la conversación sobre qué métricas importan.
- En contra: no responde «cómo nos está yendo» en alcance, que es lo que pide el mensaje.

**B. Traer alcance por API, canal por canal, empezando por los baratos.** WordPress.com y Facebook son de esfuerzo bajo; Instagram medio; YouTube medio y con reglas de almacenamiento; Perfit depende de confirmar un endpoint.
- A favor: la app pasa a ser el único lugar donde mirar; series propias que no dependen de que la plataforma las conserve.
- En contra: cada canal es un trámite (token, scopes, consentimiento) y un mantenimiento (Meta cambia métricas cada pocos meses); YouTube obliga a reconfirmar autorización cada 30 días y a declarar el uso en la auditoría.

**C. Centralizar sin API: carga manual semanal más links fijos.** Una pantalla donde quien publica anota, una vez por semana, los números que ve en cada plataforma, y un panel con el link directo a las estadísticas de cada canal.
- A favor: cubre WhatsApp y cualquier canal sin API; se arma en un día; no hay permisos ni revisiones.
- En contra: depende de la disciplina de cargar; los números son los que la plataforma muestra ese día, sin historia fina.

**D. Combinar: A ahora, C como red para lo que no tenga API, y B canal por canal según valor.**
- A favor: hay algo útil pronto y el resto crece con evidencia de qué se mira.
- En contra: tres piezas distintas que hay que mantener coherentes.

**E. Panel único con resumen por IA (propuesta del 8/11).** Un panel «Métricas» con una tarjeta por canal: donde hay API se ven los números; donde no, el acceso directo a la plataforma y un campo para anotar a mano. Sobre eso, un botón «¿Cómo le fue a esta campaña?» que junta las piezas del proyecto, sus métricas (por API o cargadas) y la guía de canales, y devuelve un resumen en texto: qué rindió, en qué canal, comparado con la campaña anterior, y qué sugiere la guía para la próxima.
- A favor: una sola puerta para todo; el resumen traduce números a decisiones; lo que no tiene API igual queda a un clic.
- En contra: el resumen vale lo que valen los datos de entrada, así que necesita B o C antes; tiene que declarar la fuente de cada número y qué faltó, comparar contra algo (campaña anterior o promedio) y tolerar que Meta cambie las métricas; el modelo tiene costo por uso, bajo si se pide por campaña y no en cada vista.
- Orden posible: capa interna de campañas (A), Instagram y Facebook, sitio, botón de resumen; YouTube cuando Google responda; Perfit cuando se confirme el endpoint.

## Lo que hay que decidir

1. Qué significa «cómo nos está yendo»: ¿un tablero semanal para el equipo, un informe mensual para la comisión, o las dos cosas?
2. Qué canales valen el trámite de la API y cuáles se cargan a mano.
3. Si YouTube Analytics entra ahora, con la auditoría en curso, o después de que respondan.
4. Perfit: probar la API key con el endpoint de métricas de campaña antes de prometer nada; si no responde, preguntar a dev@myperfit.com.

## Supuestos y datos sin confirmar

- Cuota diaria por defecto de YouTube Analytics API (terceros citan 100.000 por día).
- Vigencia de los endpoints de campañas de Perfit del blueprint 2017 y si los webhooks cubren campañas además de transaccionales.
- Planes de Perfit que incluyen API key.
- Expiración del token OAuth de WordPress.com.
- Métricas del carrusel de Instagram como medio padre (la doc no lista métricas para los hijos).
