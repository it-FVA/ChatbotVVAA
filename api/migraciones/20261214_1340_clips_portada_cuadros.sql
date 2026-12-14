-- (14/12, documento de Beto del 12/12: portada del reel y encuadre del vertical) Dos columnas en clips, las dos las escribe la cola
-- (procesar_clips.py) o la API (api/recortes.py):
--   cuadros     JSON {"tira": [url…], "horizontal": url}: 7 cuadros JPG del video terminado a intervalos regulares (para elegir la
--               portada) y, en vertical, un cuadro del tramo horizontal tal como está en el original (vista previa del encuadre).
--   portada_url la portada del reel elegida en «Mis recortes» (un cuadro de la tira o una imagen propia); null = al publicar
--               va el cuadro del medio de la tira. Se manda como cover_url del contenedor de Instagram (canales._instagram_video).
-- El encuadre («completo» o «recorte» con x 0..100) viaja en clips.edicion["encuadre"], sin columna.
-- Rol «cola»: el grant de clips es por tabla (manual_cola_rol.sql: select, insert, update, delete), así que las columnas nuevas
-- entran solas; no hace falta otro grant.
-- Aplicar con el MCP de Supabase (apply_migration) o el SQL Editor y registrar con
-- `python api/migrar.py --registrar 20261214_1340_clips_portada_cuadros`. Idempotente.
alter table public.clips add column if not exists portada_url text;
alter table public.clips add column if not exists cuadros jsonb;
comment on column public.clips.portada_url is '(14/12) portada del reel elegida en Mis recortes (cuadro de la tira o imagen propia); null = el cuadro del medio de cuadros.tira';
comment on column public.clips.cuadros is '(14/12) {"tira": [url...], "horizontal": url}: cuadros JPG del video terminado (la cola los sube a WordPress) y, en vertical, un cuadro del tramo horizontal';
