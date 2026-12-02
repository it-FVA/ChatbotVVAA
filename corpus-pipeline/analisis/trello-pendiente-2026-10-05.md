# Trello — textos pendientes de cargar (5/10/2026)

Claude Code no pudo escribir en Trello (permiso bloqueado por el modo automático). Pegar a mano, o habilitar el permiso y pedirle que los cargue.

## Card 📅 Reunión semanal (Referencia) — renombrar a "Próxima: lunes 12/10" y agregar al principio de la descripción

**Reunión 5/10 (hecha, 28 min; Fathom: https://fathom.video/share/uqtHXGTTVsAqJDxUbAUSzZgkFx_xdzxc):**
- **Facebook:** el posteo real del 29/9 salió, pero solo lo ve Franco en el muro; Julián y Pato solo en Fotos. Causa encontrada a la tarde: la app de Meta está en modo Desarrollo (lo que publica solo lo ven quienes tienen rol en la app). Franco la pasa a Live y después Julián prueba Instagram real.
- **Banco de imágenes:** Julián lo arma en Drive en tres carpetas por formato (FB cuadrado, IG post, Stories), medidas + etiquetas en el nombre (`1080x1080_mano_flor_naturaleza`), subcarpetas por categoría ("Brother David"). Franco lo sube a WordPress como repositorio accesible solo por link.
- **Sitio:** plugins 68 → 31 en staging (Franco); Julián clasifica las landings fantasmas (borrar / backup / decisión de Beto o Lizzie).
- **Pato:** da por terminados los conceptos relacionados (en el Sheet hay 44 de 111; aclarar alcance), sigue con autores (~700 sin autor; los de la Fundación sobre citas ajenas van como "Vivir Agradecidos" y deberían pesar menos) y después set dorado. Propone dos grandes temas nuevos: arraigo/desarraigo y el cuidado del mundo (decide Beto).
- **Uso:** Pato usó el bot para todos los conceptos relacionados; Julián sacó de él el guion de un reel para "La espiral de la vida" (artículos de Fabi Fondevila sobre ciclos).
- Reunión semanal de 30 min hasta estado estacionario; después quincenal.

**Lunes 12/10, 10:30.** Trae Julián: resultado de la prueba de Instagram, banco (cuántas imágenes, en qué carpetas), landings clasificadas. Trae Pato: alcance de conceptos relacionados, avance de autores, propuesta de los dos temas por escrito. Trae Franco: app de Meta en Live y post de Facebook visible para todos, banco subido a WordPress, revisión de conversaciones.

## Card "📣 Publicar · Prueba real en Facebook" (En progreso) — comentario

5/10: el post del 29/9 está público según la API (is_published, EVERYONE) pero sin sesión Facebook dice "contenido no disponible", y el reel manual del 1/10 sí se ve. Es la app de Meta en modo Desarrollo: solo lo ven los roles de la app. Pendiente Franco: pasar la app a Live en developers.facebook.com (pide URL de política de privacidad). Después chequear el post deslogueado; si no aparece, republicar. La prueba de programar con fecha (fix de zona horaria) sigue pendiente.

## Card "🔌 Publicar · Circuito seguro con switch por canal" (En progreso) — comentario

5/10: acordado habilitar Instagram real para que Julián pruebe una frase + imagen esta semana. Orden: app de Meta en Live → PUBLICAR_INSTAGRAM="real" en secrets local, Streamlit Cloud y secrets del repo de GitHub (cola). Sin cambios de código.

## Card "📣 Publicar · Banco de imágenes" (En progreso) — comentario

5/10: convención final de Julián: carpetas FB / IG / Stories, medidas + etiquetas en el nombre (`1080x1080_mano_flor_naturaleza`), subcarpetas por categoría ("Brother David"). Hecho: subir_banco.py deduce el formato (cuadrado/vertical/historia) y lo etiqueta; el recuadro busca primero las del formato del canal. Pendiente Franco: desactivar las páginas de adjunto de WordPress (hoy cada imagen tiene página pública) antes de subir el banco; subirlo cuando Julián avise.

## Card "🔎 Buscador · Decisiones de contenido de la taxonomía" (Pato) — comentario

5/10: Pato dio por terminados los conceptos relacionados en la reunión (en el Sheet: 44 de 111, temas 1 y 3 cubiertos y salteadas hasta F108; términos cortos, promedio 2,8 palabras). Aclarar si sigue con el resto. Propone dos grandes temas nuevos: arraigo/desarraigo y el cuidado del mundo → decide Beto. Sugerencias y Revisar siguen sin decisión.

## Card "🔎 Buscador · Autores sin identificar" (Pato) — comentario

5/10: Pato arranca ahora (~700 artículos). Criterio dicho en la reunión: los artículos de la Fundación que reflexionan sobre una cita ajena (ej. Martin Luther King) van como "Vivir Agradecidos" y deberían pesar menos en el buscador que Br. David y los facilitadores. El ranking de autores lo define el equipo y alimenta la card T5.

## Nueva card en 🚧 Decisiones pendientes

**🚧 Taxonomía · ¿Entran "arraigo/desarraigo" y "el cuidado del mundo" como grandes temas? — propone Pato (5/10), decide Beto.** Pato: el desarraigo es un tema recurrente de Br. David, no un artículo; y los temas actuales quedan intimistas frente al énfasis en la acción y la mirada hacia afuera. Si entran, hay que agregarlos en Temas y asignarles facetas.
