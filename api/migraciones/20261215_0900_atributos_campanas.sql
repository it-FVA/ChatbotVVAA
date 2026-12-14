-- (15/12, documento de Beto del 12/12 sobre medición, aprobado por Franco el 14/12) Dos cosas:
--   1. publicaciones.atributos (jsonb): los atributos de la pieza derivados solos al capturar las métricas (metricas.atributos_de):
--      plantilla, tipo, formato, fondo (foto o placa), autor y tema de la frase, largo del texto en tramos, hora de salida, campaña y canal.
--      Los escribe la cola (rol «cola», que ya tiene select/insert/update/delete sobre publicaciones: una columna nueva entra en ese grant).
--   2. proyectos.objetivo, inicio y fin: la campaña como objeto (el objetivo escrito antes de arrancar y sus fechas), editables en Proyectos
--      y mostrados en Métricas. La cola ya lee proyectos (grant de 20261112_1200_metricas_grant_cola).
-- Aplicar con el MCP de Supabase (apply_migration) o el SQL Editor y registrar con `python api/migrar.py --registrar 20261215_0900_atributos_campanas`.
-- Idempotente.
alter table public.publicaciones add column if not exists atributos jsonb;
comment on column public.publicaciones.atributos is '(15/12) atributos derivados de la pieza para los cortes de Métricas (metricas.atributos_de): plantilla, tipo, formato, fondo, autor, tema, largo, palabras, hora, campana, campana_id, canal, derivado';

alter table public.proyectos add column if not exists objetivo text;
alter table public.proyectos add column if not exists inicio date;
alter table public.proyectos add column if not exists fin date;
comment on column public.proyectos.objetivo is '(15/12) la campaña como objeto: qué se busca, escrito antes de arrancar; Métricas lo muestra tal cual';
comment on column public.proyectos.inicio is '(15/12) primer día de la campaña (opcional)';
comment on column public.proyectos.fin is '(15/12) último día de la campaña (opcional)';

-- El rol «cola» ya tiene los permisos de tabla que necesita; se repiten por si la base se armó sin manual_cola_rol.sql.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'cola') then
    grant select, insert, update, delete on public.publicaciones to cola;
    grant select on public.proyectos to cola;
    grant select on public.proyecto_items to cola;
    grant select, insert, update, delete on public.frases to cola;
  end if;
end $$;
