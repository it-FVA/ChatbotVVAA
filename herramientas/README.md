# herramientas/
Utilidades que no son parte de la API pero la plataforma las necesita: `exportar_palabras.py` (palabras con tiempos para los subtítulos de los clips, lee los crudos de AssemblyAI del carpeta corpus-pipeline) y `set-dorado.csv` (consultas de prueba que leen `comparar_busqueda.py` y `medir_set_dorado.py`).

`google_ads_token.py` (16/12): genera una sola vez el `GOOGLE_ADS_REFRESH_TOKEN` con el flujo de escritorio de Google, a partir del id y el secreto de un cliente OAuth del proyecto de Cloud de la Fundación; imprime las variables para Render y no guarda nada.

`google_ads_campana_navidad.py` (16/12): las dos campañas de Navidad 2026 de la tienda («Tienda AR» y «Ebooks internacional»), creadas por la Google Ads API y en pausa: Búsqueda sola, Maximizar clics con tope de 2 USD, palabras de frase de dos o más palabras, dos anuncios por grupo, vínculos y callouts, del 17/12 al 6/1. Sin `--crear` solo muestra el plan y comprueba las URLs. Creadas el 16/12 (ids 24634029801 y 24634029972); se activan a mano en Google Ads.
