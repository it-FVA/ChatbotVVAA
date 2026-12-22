# herramientas/
Utilidades que no son parte de la API pero la plataforma las necesita: `exportar_palabras.py` (palabras con tiempos para los subtítulos de los clips, lee los crudos de AssemblyAI del carpeta corpus-pipeline) y `set-dorado.csv` (consultas de prueba que leen `comparar_busqueda.py` y `medir_set_dorado.py`).

`google_ads_token.py` (16/12): genera una sola vez el `GOOGLE_ADS_REFRESH_TOKEN` con el flujo de escritorio de Google, a partir del id y el secreto de un cliente OAuth del proyecto de Cloud de la Fundación; imprime las variables para Render y no guarda nada.

`google_ads_campana_navidad.py` (16/12): las dos campañas de Navidad 2026 de la tienda («Tienda AR» y «Ebooks internacional»), creadas por la Google Ads API y en pausa: Búsqueda sola, Maximizar clics con tope de 2 USD, palabras de frase de dos o más palabras, dos anuncios por grupo, vínculos y callouts, del 17/12 al 6/1. Sin `--crear` solo muestra el plan y comprueba las URLs. Creadas el 16/12 (ids 24634029801 y 24634029972); se activan a mano en Google Ads.

`google_ads_anuncios_trafico.py` (16/12): anuncios responsivos nuevos, escritos por nosotros, para los grupos de las campañas «Trafico a la web …» (gratitud, meditación, abundancia, sufrimiento, crecimiento espiritual, nuestra alma y el mundo, hermano david), con páginas de destino reales del sitio. Sin opciones muestra el plan; `--crear` agrega uno por grupo (dos en Argentina) y no duplica; `--detener` detiene los viejos con destino a la búsqueda interna o texto vencido y todos los de Argentina; `--prender-ar` deja Argentina en 60 USD por día y la activa. Corrido el 16/12: 62 anuncios nuevos, 59 viejos detenidos, Argentina prendida.

`google_ads_marca_ar.py` (16/12): limpieza de las dos campañas de marca de Argentina que seguían con los anuncios de julio (Noche de la Gratitud, programa El Poder de la Gratitud con inscripción cerrada): detiene esos dos grupos, pone anuncios nuevos de marca y de prácticas en los otros dos (dos por grupo), detiene los viejos y cambia los vínculos a sitio vencidos por tres aprobados. Sin opciones muestra el plan; `--aplicar` lo hace, idempotente. Corrido el 16/12.


- `google_ads_ar_frase.py` — rehace «Trafico a la web AR» en concordancia de frase (22/12): detiene los grupos fuera de tema y las palabras amplias, agrega pocas precisas y negativas, baja el presupuesto y la prende. Idempotente. La cola la vigila con `metricas_google_ads.guardia_ctr`.

- `google_ads_marca_br_david.py` — segundo grupo de anuncios «1D | Br. David Steindl-Rast» en la campaña de marca de Argentina (Ad Grants exige dos grupos por campaña): palabras clave de marca y dos anuncios a /hno-david-steindl-rast/. Idempotente. `--aplicar` para crearlo.