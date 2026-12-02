-- (2/12) preferencias_chat: preferencias del chat por persona (pedido de Franco). Reemplazan al interruptor «Solo Br. David»
-- por un panel de parámetros: solo_david, autores (popes), citas, idioma_citas, canal_defecto, largo, fuentes, pregunta_final,
-- hashtags, modo_campana. Un jsonb parcial: lo que no está toma el valor por defecto de api/preferencias.py
-- (PREFERENCIAS_DEFECTO), así agregar una clave nueva no exige migración. Las lee y escribe la API (service_role) con
-- GET/PUT /chat/preferencias; la cola no las toca.
-- Aplicar con `python api/migrar.py --aplicar` (o SQL Editor + `--registrar 20261202_1714_preferencias_chat`). Idempotente (if not exists).

alter table usuarios add column if not exists preferencias jsonb not null default '{}'::jsonb;
comment on column usuarios.preferencias is '(2/12) Preferencias del chat de la persona, parciales; las claves y los valores permitidos viven en api/preferencias.py.';
