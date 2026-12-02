# Ticket S-S-13537 · Envíos de la tienda después de la baja de Urbano

Borrador para que Franco lo mande (1/12/2026). Responder a todos, sin sacar S-S-13537 del asunto. El cambio en OCA ya está aplicado (OK de Franco, 1/12 por la tarde).

---

Versión final, la que quedó en el borrador de Gmail y Franco programó el 1/12 a la noche (responder a todos, asunto Re: Solicitud de soporte - Ticket número S-S-13537). Franco armó la estructura con títulos y listas, Claude puso mayúsculas, puntos y conectores.

Hola Guille,

Revisé la tienda y el panel de OCA. Te dejo un resumen en tres líneas y abajo el detalle:

1. Hoy la tienda vuelve a enviar a domicilio por OCA, ya lo activé y lo probé.
2. Urbano queda pausado como lo dejaste, y la app no la desinstalo hasta que la baja sea definitiva, por si vuelve vía ATN o Libre Market.
3. Lo de las alternativas y cotizaciones es para decidir después y sin apuro, así que no instalé ni activé nada nuevo.

Qué pasaba:

- OCA sí aparecía en el checkout, pero con el nombre "Punto de retiro", que son las sucursales OCA, y por eso parecía que no estaba.
- Para confirmarlo lo probé con CP de Capital, Vicente López y Tucumán con un combo de libros, y en los tres casos salía retiro gratis en la oficina y Punto de retiro OCA a unos 9.200 pesos en AMBA y 10.000 a Tucumán.
- Lo que no salía era domicilio, y la causa es que OCA tenía habilitada una sola operativa, la 325289 Sucursal a Sucursal, tanto en el panel de OCA como en Tiendanube.
- La cuenta ya tiene la 325286 Sucursal a Puerta, que es la que entrega en el domicilio, pero no estaba elegida en ningún lado.
- Esto no tiene que ver con la baja de Urbano. El 30/11 OCA pidió reconfirmar el plugin por la actualización y lo dejamos igual que estaba, con sucursal sola.
- Aparte, Envia Paquetería es una app vieja de Envia.com que nunca se configuró y no está en uso.

Qué hice:

- Habilité Sucursal a Puerta en el panel de OCA y en Tiendanube.
- Con el combo de tres libros, el checkout ahora ofrece OCA a domicilio a 13.909 en Capital y zona norte y a 17.473 a Tucumán o Córdoba, además del retiro en la oficina y del Punto de retiro de siempre.
- Para vos no cambia nada, seguís llevando los paquetes a Labrador Turismo en San Isidro, solo que ahora algunos van a domicilio.
- No contratamos nada ni cambia la facturación de OCA.
- Si algún día preferís que OCA retire por la oficina, existe la modalidad Retiro en domicilio, pero piden un mínimo de 5 envíos por retiro o lo cobran, así que lo vemos aparte.
- Los envíos nuevos se crean desde Ventas, Aplicaciones, OCA Panel de órdenes NEW, porque el panel viejo deja de funcionar.

Sobre las alternativas que planteaste, esto es lo que pude verificar en las páginas oficiales de cada una:

- Envío Nube, la logística propia de Tiendanube, trabaja con Correo Argentino, Andreani y E-pick, pero no con OCA. No tiene abono ni mínimo de envíos, se activa con un botón desde el admin y se paga por etiqueta cargando saldo antes de imprimirla. El despacho es en sucursal del correo, porque la colecta en la oficina la ofrecen solo a tiendas con más de 15 paquetes por día. Como referencia, para 1 kg con Correo Argentino muestra desde 5.020 a sucursal y desde 7.885 a domicilio dentro de la misma ciudad. De todas, es la más rápida de sumar como segundo correo.
- Zipnova, que es el ex Zippin, es un agregador con app oficial en Tiendanube. El plan básico es gratis y se paga solo cada envío con saldo prepago. Su red incluye OCA, Correo Argentino, Cruz del Sur y Vía Cargo entre otros, aunque a Urbano no lo vi. Retiran en la oficina si juntamos 10 a 12 envíos por colecta, y si no se llega cobran 3.900 por cada envío que falte, así que con nuestro volumen habría que despachar en sucursal. Las tarifas se ven recién dentro de la cuenta.
- Envíopack es otro agregador con app oficial. Su servicio básico no cobra plataforma y trabaja con OCA y Urbano despachando en sucursal, o sea que sería la única forma de seguir con Urbano sin tener cuenta propia. También es prepago, con crédito que se carga por transferencia o Mercado Pago. La colecta en la oficina no tiene mínimo, pero el precio depende del volumen y la tiene que aprobar su soporte. Además pide tener peso y medidas cargados en todos los productos. Las tarifas, igual que en Zipnova, solo se ven dentro de la cuenta.
- ATN no la pude identificar por mi cuenta. No encontré ninguna empresa de logística con ese nombre, ni sitio ni app en Tiendanube, así que ahí vale lo que te contesten con la cotización que ya pediste.
- Libre Market tampoco la pude verificar. Hay una Libremarket S.A. de CABA que figura como correo postal, pero el sitio no abre, no tiene app en Tiendanube y no encontré costos ni mínimos. Lo mismo, con la cotización que te manden vemos si cierra.
- En resumen, ninguna publica las tarifas reales para nuestro paquete, se ven recién con la cuenta creada. Por eso no instalé Zipnova ni Envíopack, que requieren abrir cuenta, y prefiero que lo decidamos juntos cuando tengamos todos los datos.

Para seguir:

- Te pido que pruebes el checkout con algún CP que no hayas usado antes, porque la tienda guarda un rato la cotización de cada CP y los que ya consultaste pueden seguir mostrando solo sucursal.
- Si querés tener un segundo correo para comparar precios, Envío Nube se activa sin compromiso y las tarifas reales las vemos directamente en el checkout.
- Las cotizaciones de ATN y Libre Market las seguís vos como venías, y cuando lleguen las ponemos al lado de estas para comparar.

Abrazo,
Franco

---

## Tabla comparativa (para Franco, con fuentes)

| Opción | Qué es | Correos | Integración Tiendanube | Costo de plataforma | Mínimos | Despacho desde Vicente López | Domicilio / sucursal | Alta | No comprobado |
|---|---|---|---|---|---|---|---|---|---|
| **OCA Sucursal a Puerta** (ya contratada) | Operativa 325286 de la cuenta OCA 170833/000 | OCA | App OCA nueva, ya instalada | Ninguno extra, OCA factura a fin de mes | Sin mínimo (se despacha en punto OCA) | Igual que hoy, punto OCA Labrador Turismo | Ambos (con 325289 para sucursal) | Elegir la operativa en el panel de OCA y encender el switch en Tiendanube | Tarifa a domicilio hasta que se calcule en el checkout |
| **Envío Nube** | Logística propia de Tiendanube | Correo Argentino, Andreani, E-pick (no OCA) | Nativa, botón en el admin | Sin abono, prepago por etiqueta, hasta 15 % menos que directo | Ninguno; colecta solo con más de 15 paquetes/día | Llevar a sucursal o punto paq.ar / Andreani (máx. 5 por visita) | Ambos | Minutos, requiere datos de facturación | Tabla de tarifas (solo referencia 1 kg: $5.020 sucursal misma ciudad, $7.885 domicilio misma ciudad) |
| **Zipnova** (ex Zippin) | Agregador | OCA, Correo Argentino, Oro Negro, Cruz del Sur, Vía Cargo… (Urbano no figura) | App oficial «Zipnova Envíos AR» | Starter gratis, Pro $75.000/mes (sin IVA); envío a valor de mercado, prepago, +2 % recarga MP | Colecta bonificada con 10 a 12 envíos por retiro en GBA Norte, si no $3.900 por envío faltante | Colecta, sucursal del correo o centro de Tortuguitas | Ambos | Autogestión con CUIT | Costo por etiqueta, tarifas, si Urbano está en la red |
| **Envíopack** | Plataforma logística | Básico: OCA y Urbano con despacho en sucursal; con Colecta más de 15 operadores | App oficial «Envíopack» | Básico sin costo de plataforma, prepago por crédito | Colecta sin mínimo pero precio según volumen y con aprobación | Colecta (zona Norte) o sucursal del correo | Ambos | Autogestión; Colecta la aprueba soporte en 24 h hábiles | Planes pagos, comisión, tarifas, requisitos de Colecta |
| **ATN** | No identificada | — | No hay app | — | — | — | — | — | Todo: pedir nombre y contacto a Urbano |
| **Libre Market** | Posiblemente Libremarket S.A. (CUIT 30-71154634-7, correo postal, CABA) | — | No hay app; sitio con SSL vencido | — | — | — | — | — | Todo salvo la existencia de la sociedad |
| **Urbano directo** (baja) | App «Urbano Express Argentina», instalada | Urbano | Oficial, requiere nro. de shipper | No publica | Nueva política: más de 1.000 envíos o $6.000.000/mes (dicho por Urbano a Guille, sin fuente pública) | Retiro en domicilio | Ambos | Por ejecutivo de cuentas | Política nueva |

Fuentes: tiendanube.com/envio-nube; ayuda.tiendanube.com/es_ES/envio-nube/que-es-envio-nube; ayuda.tiendanube.com/envio-nube/tarifas-envio-nube; ayuda.tiendanube.com/es_AR/envio-nube/como-solicitar-el-servicio-de-colecta-de-mis-paquetes-con-envio-nube; ayuda.tiendanube.com/es_ES/122816-oca/como-integrar-oca-con-mi-tiendanube; ayuda.tiendanube.com/es/articles/1206051-que-son-y-como-conseguir-los-numeros-de-operativa-de-oca; www5.oca.com.ar/ocaepak/help/serviviosbasicos.asp; tiendanube.com/blog/oca-envios/; tiendanube.com/tienda-aplicaciones-nube/zipnova-ar; zipnova.com/zipnova-envios/precios-zipnova-envios-ar/; app.zipnova.com.ar/terms; ayuda.tiendanube.com/es_AR/zipnova/como-integrar-zipnova-con-mi-tiendanube; tiendanube.com/tienda-aplicaciones-nube/enviopack; ayuda.enviopack.com/es/articles/10581735-nuestros-servicios; ayuda.enviopack.com/es/articles/10581724-servicio-colecta; ayuda.enviopack.com/es/articles/10581788-pago-del-servicio; ayuda.tiendanube.com/es_AR/envio-pack/como-integrar-enviopack-con-mi-tienda; atn.com.ar (es una empresa de telefonía, no de envíos); indicadores.ar/empresa/30711546347; ayuda.tiendanube.com/es_ES/urbano/como-integrar-urbano-con-mi-tiendanube.
