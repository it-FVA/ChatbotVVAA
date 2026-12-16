# herramientas/
Utilidades que no son parte de la API pero la plataforma las necesita: `exportar_palabras.py` (palabras con tiempos para los subtítulos de los clips, lee los crudos de AssemblyAI del carpeta corpus-pipeline) y `set-dorado.csv` (consultas de prueba que leen `comparar_busqueda.py` y `medir_set_dorado.py`).

`google_ads_token.py` (16/12): genera una sola vez el `GOOGLE_ADS_REFRESH_TOKEN` con el flujo de escritorio de Google, a partir del id y el secreto de un cliente OAuth del proyecto de Cloud de la Fundación; imprime las variables para Render y no guarda nada.
