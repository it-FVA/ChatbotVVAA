# Prácticas del día: muestra comparada Beto vs. asistente (20/11/2026)

**Qué es.** Beto mandó por Slack (20/11, 09:20) `Frase-del-Dia-corpus-completo-ES.xlsx`: 927 frases de Grateful Living traducidas, cada una con una «Práctica propuesta» escrita por su Claude, más las 71 que ya traían práctica de la comunidad inglesa. Pidió «correr lo mismo con el Claude que entrenaste vos, y con Pato fijarse si mejora». Esto es esa comparación sobre una muestra de 40, no sobre las 927.

**Dónde está.** Sheet «Prácticas del día · muestra comparada (20/11)» en la carpeta maestra del equipo: https://docs.google.com/spreadsheets/d/1WWl2Tl5-GcqLw5itDVaBBQdRULFJpXT41BnSvYSf8o8 (40 filas; columnas N°, Frase, Autor, Práctica de Beto, Práctica del bot, Fuente del bot, Verificar fuente, y dos vacías para la curaduría: «Mejor (B/bot/ninguna)» y «Nota de Pato»). Compartido igual que los otros Sheets de la carpeta (permisos heredados: Beto, Pato e it editan, Julián comenta).

## Cómo se hizo

- **Muestra:** las 30 primeras de «Prácticas nuevas» (la muestra que Beto ya vio) más 10 de Br. David elegidas al azar con semilla fija 20261120 entre las 88 suyas (N° 140, 200, 371, 529, 737, 795, 800, 822, 847, 896).
- **Bot:** el asistente real de la plataforma (`nucleo.py` de ChatbotVVAA, modelo `gpt-5.6-sol`, el mismo de producción): para cada frase se buscaron 4 fragmentos del corpus con el filtro «solo Br. David» (búsqueda híbrida, vectores locales), se armó el system message completo (fidelidad, procedencia, distinciones, datos fijos) y se le pidió una sola oración anclada en «hoy», en voseo, con un gesto concreto y medible, con otra persona del otro lado cuando la frase lo permita (el registro del banco de acciones de Br. David, `Acciones-de-Gratitud-61-corpus.txt`), sin citas ni comillas. Respondió en JSON con la práctica y qué fragmentos dijo haber usado. Script: `generar.py` en el scratchpad de la sesión (no está en el repo; se rehace en 60 líneas).
- **No se tocó** la tabla `frases` de la plataforma ni se programó nada.

## Qué cambia entre las dos versiones (40 frases)

| | Beto | Bot |
|---|---|---|
| Largo medio (palabras) | 14,2 (7 a 20) | 20,0 (14 a 30) |
| Empieza o ancla en «hoy» | 33 de 40 | 40 de 40 |
| Hay otra persona del otro lado (conteo con una lista de verbos: decile, llamá, preguntale, agradecele, alguien…) | 9 de 40 | 33 de 40 |
| Verbos de observación interior (anotá, notá, fijate, registrá) | 10 de 40 | 2 de 40 |
| Más de una oración | 9 de 40 | 0 de 40 |
| «Detenete / pausa / quedate en silencio» | 2 | 12 |
| «Un minuto / diez minutos / tres respiraciones» | 5 | 12 |
| «Escuchá / sin interrumpir» | 2 | 7 |
| Usa la palabra «concreto» | 0 | 11 |

Lectura:

- **Registro.** Es la diferencia de fondo y es exactamente la que Beto dejó planteada en «Leer primero»: las suyas son de observación interior (notar, anotar, quedarse con algo), coherentes con las 71 de Grateful Living; las del bot ponen a otra persona en 33 de 40, como el banco de acciones de Br. David. En frases como la 22 de Eckhart («gracias»), la 17 de Ram Dass («acompañarnos hasta casa»), la 529 de Br. David («al dar gracias nos damos») o la 847 (los árboles) el giro hacia el otro suma. En otras lo fuerza: la 30 de los Upanishads (deseo, voluntad, acto) termina en «hacé un gesto de ayuda a una persona», la 795 (la esperanza como apertura a la sorpresa) en «detenete frente a alguien», la 4 de Einstein (curiosidad) en «hacele una pregunta a alguien». Ahí la de Beto respeta mejor la imagen de la frase.
- **Largo y concreción.** Las del bot son un 40 % más largas y más explicativas («de manera explícita», «en un gesto concreto», «al final del día fijate si…»). Siempre miden (un minuto, tres personas, diez minutos): más verificables, menos refrán. Las de Beto son más cortas y con más filo («Metele juego a algo serio», «Decí hoy algo verdadero sin preparar la defensa», los gatos y las noticias), pero varias no se pueden tildar al final del día («Abrite hoy a lo inimaginable», «Florecé hoy donde estás»).
- **Repetición.** A escala de 927, el riesgo del bot es la monotonía: 12 de 40 arrancan con «detenete», 12 miden en minutos, 7 piden escuchar sin interrumpir, 11 dicen «concreto». Si se corre todo, hace falta una regla de variedad (pasarle las últimas prácticas generadas para que no repita el gesto) o una pasada de edición. Las de Beto repiten menos la fórmula, pero también tienen su molde («y fijate qué pasa», «anotá»).
- **Fidelidad.** Ninguna de las 40 del bot inventa una cita ni atribuye palabras: el system message lo prohíbe y se cumplió. Tampoco nombra fuentes en el texto, como se le pidió.

## Cuántas se apoyaron en el corpus

La búsqueda devolvió fragmentos de Br. David para las 40 (siempre devuelve algo). **El bot dijo haber usado fragmentos en 40 de 40**, y la columna «Fuente del bot» del Sheet lista cuáles (libros con página, artículos con el pasaje resaltado, dos clips con minuto). Hay que leerlo con cuidado: es lo que el propio modelo declara, no una verificación nuestra, y el apoyo es temático (la práctica 6 de la sonrisa sale de «Confiar plenamente en la vida» pág. 66; la 140 de «Los ojos agradecidos…» encontró el artículo donde Br. David dice esa misma frase), no una cita. En una lectura rápida, en unas 25 de 40 el fragmento ilumina de verdad el gesto; en el resto el vínculo es genérico («la escucha y la atención»). Marcado como estimación: Pato puede validarlo con la columna de fuentes a la vista.

## Costo de correr las 927 con el bot

Medido en la corrida de 40 (el `usage` de cada llamada, también en la tabla `uso_openai`; modelo `gpt-5.6-sol`; precios de `config.openai_precios`: US$ 4 por millón de entrada, 0,40 cacheada, 20 de salida):

| | Muestra (40) | Proyección 927 |
|---|---|---|
| Tokens de entrada | 335.611 (275.535 cacheados: el system message se repite) | ~7,8 M |
| Tokens de salida | 2.774 | ~64.000 |
| Costo OpenAI | US$ 0,41 | **~US$ 9,40** |
| Tiempo (secuencial, 6,6 s por frase) | 4 min 23 s | ~1 h 40 min |

Los embeddings de las consultas suman centavos. Ojo: el precio de `gpt-5.6-sol` es promocional y la nota en la config dice revisarlo después del 21/11/2026; si vuelve a lista, el número sube pero sigue en decenas de dólares. Si se agrega una regla de variedad (pasar las últimas prácticas en el prompt), la entrada crece un poco y el costo tal vez llegue a US$ 12 a 15.

## Las 111 «Verificar fuente», por tipo

Clasificación de la columna de Beto (texto literal, agrupado por el motivo que él escribió). La N° 15 de Anne Frank dice «neerlandés» y se cuenta ahí, no entre las españolas.

| Tipo | Cuántas | Quiénes |
|---|---|---|
| Traducción de traducción (original en otro idioma, no inglés) | 95 | persa 14 (Rumi 12, Hafiz, Khayyam) · francés 15 (Camus 2, Saint-Exupéry 2, Voltaire, Pascal, Weil, Gide, Flaubert, Renard, Colette, Prévert, Ionesco, Bresson, Aïvanhov) · japonés 13 (Murakami 2, Dōgen 2, Suzuki, Ikkyu, Musashi, Kawabata, Ikeda, Tanahashi, Abe, Otogawa, Izumi Shikibu) · neerlandés 11 (Hillesum 5, Anne Frank 5, Van Gogh) · alemán 7 (Schweitzer 2, Hesse, Rilke, Bonhoeffer, Tillich, Eckhart) · tibetano 6 (Dalai Lama 5, Dzigar Kongtrul) · griego 5 (Epicteto, Esopo, Esquilo, Marco Aurelio, Aristóteles) · chino clásico 3 (Lao Tzu 2, Chuang-Tzu) · portugués 3 (Coelho) · sueco 2 (Hammarskjöld) · bengalí 2 (Tagore, Ramakrishna) · maratí 2 (Nisargadatta) · latín 2 (Cicerón, Hildegarda) · hebreo, yidis o arameo 2 (Baal Shem Tov, Talmud) · uno cada uno: sánscrito (Upanishads), catalán (Casals), checo (Havel), danés (Andersen), italiano (Padre Pío), hindi (Kabir), siksika (Crowfoot), lakota (Crow Dog) |
| **Escritas originalmente en español y retraducidas (urgentes)** | **9** | ver lista abajo |
| Atribución dudosa o genérica | 4 | Juliana de Norwich (N° 3, la segunda mitad parece agregado moderno), Milton (615), proverbio beduino (23), dicho africano (439) |
| Repetidas | 2 | 734 Ross Gay = 153 · 914 Pema Chödrön = 190 |
| Casi repetida | 1 | 859 Kristi Nelson amplía la 311 |

**Las 9 urgentes** (publicar una retraducción teniendo el original en castellano es lo que la comunidad nota enseguida):

| N° | Autor | Frase (como vino) |
|---|---|---|
| 370 | Papa Francisco | «Gracias» es una expresión fundamental para la vida… es una llave que abre el camino a una… |
| 855 | Papa Francisco | Qué maravilloso sería que, mientras descubrimos planetas lejanos, redescubriéramos las nec… |
| 474 | Isabel Allende | La realidad no es solo lo que vemos en la superficie; tiene también una dimensión mágica… |
| 544 | Isabel Allende | Todos nacemos felices. La vida nos va ensuciando por el camino, pero podemos limpiarlo. |
| 646 | Isabel Allende | Todos tenemos una reserva insospechada de fuerza adentro que aparece cuando la vida nos po… |
| 725 | Isabel Allende | Solo tienes lo que das. Es gastándote como te vuelves rico. |
| 788 | Santa Teresa de Ávila | Lo importante no es pensar mucho, sino amar mucho; y así, haz lo que más te mueva a amar. |
| 816 | Frida Kahlo | Nada vale más que la risa. Es fuerza reír y abandonarse, ser ligero. |
| 817 | San Óscar Romero | La paz es el aporte generoso y tranquilo de todos al bien de todos. |

Para estas 9 el trabajo no es traducir sino encontrar el texto original (Santa Teresa en «Las moradas» o «Camino de perfección», Romero en sus homilías; en Allende y Kahlo verificar también la atribución, porque varias circulan sin fuente). Las 95 de otro idioma se pueden publicar como están si se acepta «traducción de traducción», o reemplazar de a poco por la versión castellana publicada (Rumi, Hillesum, Camus y el Dalai Lama tienen ediciones en español conocidas).

## Recomendación (una línea)

**Mezclar:** quedarse con las 927 de Beto como base y correr el bot sobre todas (US$ 9,40, 1 h 40) como segunda columna «con otra persona», con una regla de variedad para que no repita «detenete un minuto», para que Pato elija fila por fila; y decidir antes el registro de la cuenta, porque hoy conviven dos (interior en la Frase del día, hacia el otro en Gratitud en Acción).

## Lo que no se hizo

- No se corrieron las 927 ni se cargó nada a `frases`.
- La columna «Fuente del bot» es autodeclarada por el modelo (ver arriba).
- Las 71 de Grateful Living no se tocaron: son de ellos.

## Corrida completa de las 927 (20/11, mediodía; Franco aprobó «mezclar»)

**Sheet:** «Prácticas del día · 927 para curar (20/11)» en la carpeta maestra: https://docs.google.com/spreadsheets/d/1miy4_TGkIhkhBimLrc6K2-1PCuD7PsTMomf1bH6fxDQ. Hoja «927 para curar» (las mismas columnas de la muestra, con «Mejor (B/bot/ninguna)» y «Nota de Pato» vacías) y hoja «Las 71 de Grateful Living» tal cual vinieron. Las 40 de la muestra se reusaron; se generaron las 887 restantes.

**Método:** igual que la muestra, más la regla de variedad: en el prompt van las últimas 10 prácticas generadas con la orden de no repetir gesto ni arranque, no empezar con «Detenete» ni «Hoy,», no usar «concreto» y no medir siempre en minutos. Tres llamadas en paralelo, reintento por tres, guardado parcial tras cada frase (se podía cortar y seguir), tope US$ 20 con corte automático.

| | Real |
|---|---|
| Frases generadas | 887 (más 40 reusadas = 927; 0 fallidas, 0 repetidas textualmente) |
| Tokens | 8,16 M de entrada (6,54 M cacheados), 69.745 de salida |
| Costo OpenAI (las 927, incluida la muestra) | **US$ 10,47** (estimado previo: 9,40) |
| Tiempo | 30 min 34 s (3 en paralelo) |

**Qué logró y qué no la regla de variedad** (sobre las 887 nuevas):

- Funcionó para lo pedido: 0 arrancan con «Detenete», 0 con «Hoy,», «concreto» bajó de 11 en 40 a 0 en 887, «minuto» de 12 en 40 a 0 en 887.
- Pero el bot cambió una muletilla por otra: «Antes de que termine el día…» abre 178 (20 %), «En algún momento de este día…» 93, «En una conversación de este día…» 76, «A lo largo de este día…» 59, «En un encuentro de este día…» 54. Entre las cinco, el 52 % de los arranques. Casi todas dicen «de este día» en vez de «hoy» (solo 6 de 887 usan la palabra «hoy»).
- Se alargaron: 25,6 palabras de promedio (la muestra tenía 20; Beto, 14). Siguen siendo una sola oración.
- Otra persona del otro lado: 801 de 927 del bot contra 205 de 927 de Beto (conteo con la misma lista de verbos de la muestra, aproximado).
- Apoyo en el corpus autodeclarado en 926 de 927; vale la misma advertencia que en la muestra.

**Para la curaduría:** las del bot sirven como segunda columna «hacia el otro», pero la mayoría necesita que Pato les corte la fórmula de arranque y las acorte. Una pasada de edición con el bot («reescribí más corto, sin la muletilla de arranque») costaría otros ~US$ 10 y no se corrió para no pasar el tope de 20. La alternativa barata es que la regla de variedad prohíba también esos cinco arranques y pida máximo 18 palabras.

**No se cargó nada** a la tabla `frases` ni al calendario.
