-- (14/12, weekly: plantillas de campaña) Una plantilla es un diseño base con nombre: casi todos los valores de composición de
-- Diseñar quedan fijos (`parametros`) y la persona solo toca las `variables` (foto, texto, frase, bajada, firma, fecha, canal).
-- Pertenece a una campaña (proyecto_id; null = general) y puede ser la plantilla por defecto de esa campaña (por_defecto).
-- La pieza guarda qué plantilla usó en publicaciones.resultado.plantilla_id (y en resultado.pieza.plantilla_id).
-- Aplicar con el MCP de Supabase (apply_migration) o el SQL Editor y registrar con
-- `python api/migrar.py --registrar 20261214_2000_plantillas`. Idempotente.
create table if not exists public.plantillas (
  id uuid primary key default gen_random_uuid(),
  nombre text not null,
  descripcion text,
  proyecto_id uuid references public.proyectos(id) on delete set null,
  canales text[] not null default '{instagram,facebook}',
  parametros jsonb not null default '{}',
  variables text[] not null default '{foto,texto,frase,fecha,canal}',
  por_defecto boolean not null default false,
  activa boolean not null default true,
  creado_por text,
  creado timestamptz not null default now(),
  actualizado timestamptz not null default now()
);
create index if not exists plantillas_proyecto_idx on public.plantillas (proyecto_id, activa);
comment on table public.plantillas is '(14/12) plantillas de campaña: diseño base con nombre; parametros = valores fijos de Diseñar, variables = lo que se puede tocar';
comment on column public.plantillas.parametros is 'claves de api/pieza.Pieza: formato ({canal: formato}), tipografia, peso, tamano, color, posicion, alineacion, logo, posicion_logo, firma, usar_compuesta, subtitulo';
comment on column public.plantillas.variables is 'subconjunto de api/plantillas.VARIABLES: foto, texto, frase, bajada, firma, fecha, canal';

alter table public.plantillas enable row level security;

-- La cola no la lee hoy, pero la regla del repo es dar grant al rol «cola» a toda tabla nueva: solo lectura.
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'cola') then
    grant select on public.plantillas to cola;
    if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'plantillas' and policyname = 'cola_lee') then
      create policy cola_lee on public.plantillas for select to cola using (true);
    end if;
  end if;
end $$;
