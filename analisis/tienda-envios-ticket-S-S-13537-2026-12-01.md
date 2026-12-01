# Ticket S-S-13537 · Envíos de la tienda después de la baja de Urbano

Borrador para que Franco lo mande (1/12/2026). Responder a todos, sin sacar S-S-13537 del asunto. El cambio en OCA ya está aplicado (OK de Franco, 1/12 por la tarde).

---

Hola Guille, revisé la tienda y el panel de OCA. Resumen en tres líneas y abajo el detalle.

- Hoy la tienda vuelve a enviar a domicilio por OCA, ya está activo y probado.
- Urbano queda pausado como está. No desinstalo la app hasta que la baja sea definitiva, por si vuelve vía ATN o Libre Market y se reusa esa integración. Verifiqué que no aparece en el checkout.
- La comparación de alternativas con las cotizaciones que pediste es para decidir después, sin apuro. No activé ni instalé nada nuevo.

Qué encontré

- OCA sí está activa y sí aparece en el checkout, pero con el nombre Punto de retiro. Son las sucursales y puntos OCA. Lo probé con códigos postales de Capital, de Vicente López y de Tucumán con un combo de libros en el carrito. En los tres casos ofrece retiro gratis en la oficina y Punto de retiro OCA a unos 9.200 pesos en AMBA y 10.000 a Tucumán.
- Lo que no aparece es el envío a domicilio. La causa es que OCA tiene habilitada una sola operativa, la 325289 Sucursal a Sucursal, tanto en el panel de OCA como en Tiendanube. La cuenta ya tiene la operativa 325286 Sucursal a Puerta, que es la que entrega en el domicilio del comprador, pero no está elegida en ningún lado.
- Esto no tiene que ver con la baja de Urbano. El 30/11 OCA pidió reconfirmar el plugin por la actualización y lo hicimos copiando la configuración que había, así que quedó igual que antes, con sucursal sola.
- Urbano quedó apagado en Medios de envío y la app sigue instalada. Envia Paquetería es una app instalada hace tiempo, de Envia.com, que nunca se configuró y no está en uso.

Qué hice hoy

- Habilité Sucursal a Puerta en los dos lados, en el panel de OCA y en Tiendanube. Ya está andando. Con un combo de tres libros en el carrito el checkout ofrece OCA envío a domicilio a 13.909 pesos en Capital y zona norte y a 17.473 a Tucumán o Córdoba, además del retiro en la oficina y del Punto de retiro OCA que ya estaba. OCA aplica el cambio solo a los envíos nuevos.
- Para vos no cambia nada en la operatoria. Seguís llevando los paquetes al punto OCA Labrador Turismo de San Isidro, con la diferencia de que ahora algunos van a domicilio. No contratamos nada ni cambia la facturación de OCA.
- Si en algún momento preferís que OCA pase a retirar por la oficina, existe la modalidad Retiro en domicilio, pero OCA pide un mínimo de 5 envíos por retiro o cobra el retiro. Lo vemos aparte si te sirve.
- Los envíos nuevos de OCA se crean desde Ventas, menú Aplicaciones, OCA Panel de órdenes NEW. El panel viejo deja de funcionar.

Las alternativas que planteaste, con lo que pude verificar en las páginas oficiales

- Envío Nube de Tiendanube. Integra Correo Argentino, Andreani y E-pick, no OCA. Sin abono ni mínimo, se activa con un botón en el admin y se paga por etiqueta de forma prepaga cargando saldo con tarjeta o Mercado Pago. Se despacha llevando el paquete a una sucursal o punto de Correo Argentino o Andreani. La colecta en la oficina es para tiendas de más de 15 paquetes por día, no aplica a nuestro volumen. Precios de referencia que muestra el admin para 1 kg con Correo Argentino, desde 5.020 a sucursal en la misma ciudad y desde 7.885 a domicilio en la misma ciudad. Es la opción más rápida de sumar como segundo correo.
- Zipnova (antes Zippin). Agregador con app oficial en Tiendanube, plan Starter gratis, se paga solo el envío con saldo prepago, recarga por Mercado Pago con 2 por ciento de recargo. Red con OCA, Correo Argentino, Cruz del Sur y Vía Cargo entre otros, no encontré a Urbano. Retiro en la oficina con 10 a 12 envíos por colecta en zona norte o se paga 3.900 pesos por envío faltante. Sin colecta se despacha en sucursal del correo o en su centro de Tortuguitas. Alta autogestionada con CUIT. Tarifas solo se ven dentro de la cuenta.
- Envíopack. Agregador con app oficial en Tiendanube. El servicio básico no tiene costo de plataforma y usa OCA y Urbano con despacho en sucursal, o sea que por acá se podría seguir usando Urbano sin cuenta propia. Prepago, se carga crédito por transferencia o Mercado Pago. La colecta en la oficina no tiene mínimo pero el precio depende del volumen y la tiene que aprobar su soporte. Pide peso y medidas cargados en todos los productos. Tarifas solo se ven dentro de la cuenta.
- ATN. No encontré ninguna empresa de logística con ese nombre, ni sitio ni app en Tiendanube. Necesito que Urbano te pase el nombre completo y el contacto.
- Libre Market. Encontré una sociedad Libremarket S.A. de CABA con actividad de correo postal, pero su sitio no abre y no tiene app en Tiendanube. Tampoco pude verificar costos ni mínimos. Mismo pedido, que Urbano pase el contacto.

Lo que no pude comprobar en ningún caso son las tarifas reales para nuestro paquete, porque ninguno las publica. Se ven recién con la cuenta creada. Por eso no instalé Zipnova ni Envíopack, los dos piden cuenta propia. Envío Nube es nativo de Tiendanube y se activa cuando lo decidamos. Envia Paquetería queda instalada sin configurar como estaba.

Para avanzar

- Probá vos el checkout con algún código postal que no hayas usado antes, porque la tienda guarda unos minutos la cotización de cada CP y los que ya consultaste pueden seguir mostrando solo sucursal.
- Si querés un segundo correo para comparar precios, Envío Nube se activa sin compromiso y vemos las tarifas reales en el checkout.
- Cuando tengas los contactos de ATN y Libre Market los sumamos a la comparación.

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
