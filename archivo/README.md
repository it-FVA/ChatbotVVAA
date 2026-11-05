# archivo/
Material que dejó de usarse y se conserva por historial. Movido con `git mv` el 5/11/2026 en el housekeeping de los dos repos (`analisis/housekeeping-2026-11.md`). Nada de acá lo usa la plataforma. Los scripts conservan sus rutas de cuando vivían en la raíz y no andan sin ajustarlas.

- `distribucion/`: Frase del día por webhook de Perfit (septiembre). La reemplazó la cola de ChatbotVVAA (`frase_mail.py`).
- `conectores/`: publicador viejo (`publicar.py`), pruebas manuales (`probar_*.py`, `COMO-PROBAR.md`), `subir_banco.py`, `historial_facebook.py`, `ACCIONES-POR-CANAL.md`. Los reemplazan `publicar.py`, `canales.py`, `banco.py` y `api/tests/` de ChatbotVVAA.
- `scripts/`: motor local e5 (`vectorizar.py`, `buscar.py`), `armar_corpus.py` y `etiquetar_temas.py` (superados) y análisis de una sola vez (cobertura, inventario de libros en inglés, autores, basura y duplicados, banco de pruebas).
- `analisis/`: historial de la página de Facebook al 15/10 (`facebook-historial-2026-10-15.csv`).
- `capturas-web/`: capturas de pantalla de la web (`web/capturas/` de ChatbotVVAA). Los scripts que las generan siguen allá.
