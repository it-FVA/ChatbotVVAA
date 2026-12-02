# Sitio viviragradecidos.org · correcciones de ortografía, tanda 1 del blog (entradas de 2025 y 2026)

*Preparado el 12/11/2026 en solo lectura. Fuente: el contenido crudo de cada entrada leído con el conector WordPress.com (`wpcom-mcp-posts-get`, `context=edit`, sitio 235490878). No se cambió nada en el sitio. Los reemplazos están en `analisis/sitio-ortografia-blog-1-2026-11.json`, con el mismo formato que el de las páginas.*

> **Aplicado el 13/11/2026 (03:50)** por REST desde el wp-admin de producción, en 4 lotes con conteo de ocurrencias antes de cada reemplazo. 83 entradas, 4 lotes, todas con respuesta 200. Saltados y resueltos a mano: 29200 (dos cierres de cita con punto antes de `</blockquote>`), 39158 (el crudo dice `negro spiritual`, no `espiritual`), 62310 (el doble espacio era otro carácter), 60456 (dos reemplazos que no aparecían, aplicados con el crudo actual). **Saltados por criterio** (no son ortografía): «Brother David» → «Br. David» en 65463 (contenido y título), 62377 y 59987, **aplicado el 13/11 (04:10) con el OK de Franco** (12 reemplazos); la raya añadida en 63771 queda sin aplicar. Chequeo posterior: en las 83 entradas, « y » quedaron emparejadas y no quedó ninguna “ ” suelta. Verificado en pantalla: 29200.

## Hoy

- **110 entradas** publicadas entre 2025-01-01 y 2026-12-31 (lista completa con `wpcom-mcp-posts-list`, 2 páginas), **436 reemplazos** en 83 entradas. Sin reemplazos: 27.
- Por motivo: forma 226, acento 75, mayuscula 70, tipeo 32, puntuacion 19, voseo 13, link 1.
- Cada entrada tiene un objeto con `campo` = `content` (aunque sea con lista vacía) y, si corresponde, otros de `title` o `excerpt`. Ninguna entrada tiene extracto con cambios.
- Las comillas curvas se convierten con reemplazos `"todas": true` sobre “ y ” (van al final de cada lista; si una lista tiene un reemplazo específico que contiene “ o ”, se aplica antes: se respeta el orden de la lista). El resto de los `antes` deben aparecer una sola vez.

## Cómo aplicarlo

- Cada objeto: `id`, `titulo`, `campo`, `reemplazos` (`antes`, `despues`, `motivo`, `todas`) y `modified` (fecha de la entrada al leerla). Antes de aplicar, comparar `modified` con la actual: varias entradas se modificaron el 12/11 (65714, 65463) y conviene releerlas.
- Los cambios de `title` se aplican con el campo `title`; para `content` y `excerpt`, sobre el crudo tal cual (HTML, 
 y entidades).

## Qué no se pudo verificar

- **Unicidad por script: ninguna.** El contenido crudo vuelve del conector solo como respuesta de la herramienta, sin pasar por disco. Cada `antes` se verificó **leyendo** el crudo (ocho lecturas en paralelo, una por lote). La sesión que aplica tiene que contar ocurrencias contra el contenido actual antes de reemplazar y saltar (y avisar) cualquier `antes` que no aparezca exactamente una vez.
- Los reemplazos con comillas curvas `todas: true` suponen que todas las comillas “ ” de la entrada son de citas o términos y van emparejadas.
- Contenido dinámico (listados, formularios, bloques de plugins) no está en el crudo y no se revisó.

## Link corregido

- 22016: el link de la imagen «El precio de la plenitud» apuntaba a la propia entrada (`el-precio-de-la-paz-2`); ahora apunta a `https://viviragradecidos.org/el-precio-de-la-plenitud/` (entrada 10016, publicada, verificada).

## Por entrada

| id | Título | Campo | Reemplazos | Por motivo |
|---|---|---|---|---|
| 65714 | Alimentar la Gran Canción | content | 10 | acento 2, forma 2, mayuscula 2, puntuacion 1, tipeo 3 |
| 60437 | Del «yo» al «nosotros» | content | 6 | acento 3, forma 3 |
| 65463 | 100 años de Brother David Steindl-Rast | content+title | 10 | acento 2, forma 4, mayuscula 2, tipeo 2 |
| 65238 | La muerte como maestra: presencia, amor y lo que de verdad importa con Rochi Hernández | - | 0 |  |
| 65173 | El juego como camino de presencia, humor y libertad con Eduardo Jáuregui | - | 0 |  |
| 29200 | Hermano David: una semblanza | content | 20 | forma 8, mayuscula 8, tipeo 4 |
| 15812 | Aceptarse y aceptar | content | 4 | acento 1, forma 2, puntuacion 1 |
| 64101 | El poder sanador del arte: por qué necesitamos más creatividad en la vida con Mariana Attwell | - | 0 |  |
| 16423 | La comunicación no violenta | content | 7 | acento 1, forma 2, mayuscula 3, puntuacion 1 |
| 62195 | Tres consejos para cambiar el mundo | content | 1 | mayuscula 1 |
| 63780 | Qué es realmente el trauma y cómo empezar a sanar con María Macaya | content | 1 | puntuacion 1 |
| 63636 | Una nueva noción de Dios | content | 2 | forma 2 |
| 63434 | El poder de la Vida | content | 3 | acento 3 |
| 63775 | Felicidad, dinero y relaciones: lo que la ciencia dice sobre vivir bien con Lucía Macchia | - | 0 |  |
| 3607 | Estrecho es el camino | content | 16 | acento 1, forma 12, mayuscula 3 |
| 63771 | Cómo reconciliar mente, cuerpo y corazón para volver a sentir la vida? con Christian Plebst | content+title | 2 | puntuacion 2 |
| 63148 | El torrente vital del universo | content | 1 | forma 1 |
| 63017 | Una misteriosa Fuerza evolutiva | - | 0 |  |
| 63002 | Nadie Puede Cambiar por Vos / Claves Reales para la Transformación Personal, con Santiago Buompadre | content+title | 2 | forma 1, mayuscula 1 |
| 53952 | Cinco gestos para la paz | content | 5 | acento 1, forma 4 |
| 26460 | ¿Le tenemos miedo al silencio? | content | 9 | acento 1, forma 6, mayuscula 1, voseo 1 |
| 62902 | Br. David habla del Yoga | content+title | 20 | acento 6, forma 10, mayuscula 2, voseo 2 |
| 62750 | Aprender a fluir con la Vida | content | 23 | acento 2, forma 17, tipeo 2, voseo 2 |
| 62726 | La educación y la dignidad humana | content | 2 | forma 2 |
| 62584 | El poder de los rituales | content | 3 | forma 2, mayuscula 1 |
| 62565 | Somática, interocepción y sistema nervioso: el cuerpo como clave del bienestar con Gabriela Di Grazia | content | 1 | tipeo 1 |
| 39158 | &#8220;¡Yo tengo un sueño!&#8221; | content+title | 4 | forma 4 |
| 62536 | Recuperar la escucha | content | 9 | forma 7, puntuacion 1, tipeo 1 |
| 62500 | Esperanza y sentido: abrirse al misterio y a lo sagrado en lo cotidiano, Mario Quintana | - | 0 |  |
| 62493 | Nuestro verdadero poder | content | 2 | forma 2 |
| 8614 | Para comprometernos a vivir agradecidos | - | 0 |  |
| 62377 | ¿Cómo vivir con el corazón abierto? Reflexiones sobre gratitud, identidad y humanidad, con Boy Olmi | content | 4 | forma 2, mayuscula 1, puntuacion 1 |
| 62352 | Carta de Navidad de Br. David | content | 7 | acento 1, forma 4, mayuscula 1, tipeo 1 |
| 31129 | Empieza de cerca | content | 10 | forma 5, mayuscula 4, voseo 1 |
| 62333 | La compasión como alivio del malestar y la ansiedad: claves para cuidarte mejor, con Natalí Gumiy | content | 2 | forma 2 |
| 62318 | Bendiciones de Adviento | content | 1 | mayuscula 1 |
| 19786 | Bendecir la mesa, bendecir la vida | content | 2 | forma 2 |
| 62310 | Claves para fortalecer tu vínculo de pareja y construir un amor libre y auténtico, con Matias Muñoz | content+title | 3 | acento 1, puntuacion 2 |
| 62305 | La fe que nos une | content | 1 | mayuscula 1 |
| 62273 | Constructores de paz | content | 1 | mayuscula 1 |
| 62294 | Cómo la escritura puede transformarte: presencia, compasión y verdad con Florencia Cermesoni | - | 0 |  |
| 32909 | Conocer para amar | content | 3 | acento 1, forma 2 |
| 62228 | Un nuevo reconocimiento a Br. David | content | 5 | forma 4, mayuscula 1 |
| 62223 | ¿Qué ocurre cuando morimos? | - | 0 |  |
| 62219 | ¿Cómo encontrar paz y claridad mental con el Ayurveda? con María Ezcurra | content | 1 | puntuacion 1 |
| 62215 | El Tarot como herramienta de autoconocimiento y conexión espiritual, con Jimena Outeiro | - | 0 |  |
| 62161 | ¡Gracias, Jane Goodall! | content | 8 | acento 1, forma 6, voseo 1 |
| 62157 | Cáncer de mama: acompañamiento, comunidad y transformación, con Cynthia Casemajor de Enlazadas | - | 0 |  |
| 33345 | Esperanza: apertura a la sorpresa | content | 6 | acento 2, forma 2, mayuscula 2 |
| 62127 | ¿Qué huella dejamos en el mundo y cómo podemos vivir en coherencia con quienes somos? con Dani Dini | - | 0 |  |
| 62122 | Cuando la Tierra duele: espiritualidad y crisis ecológica, con Juan Pablo Restrepo Tafur | content | 1 | tipeo 1 |
| 62118 | Dios: Esencia, experiencia, consecuencias (cuarta parte) | title | 1 | mayuscula 1 |
| 62111 | Dios: Esencia, experiencia, consecuencias (tercera parte) | title | 1 | mayuscula 1 |
| 62092 | Propósito: qué significa realmente y cómo vivir conectados con él, con Maite Moreno U. | - | 0 |  |
| 62034 | Dios: Esencia, experiencia, consecuencias (segunda parte) | title | 1 | mayuscula 1 |
| 62088 | Romper el tabú del suicidio: mitos, silencios y lo que necesitamos conversar, con Tomás Olivieri | - | 0 |  |
| 62019 | Dios: Esencia, experiencia, consecuencias (primera parte) | title | 1 | mayuscula 1 |
| 62082 | Cómo entrenar tu atención para volver a enamorarte de la vida, con Marina Lisenberg | content | 1 | acento 1 |
| 61979 | Una peregrinación de amor y perdón | content | 1 | mayuscula 1 |
| 61971 | Cómo aliviar el dolor según la ciencia: claves y estrategias accesibles con Lucía Macchia | content | 2 | acento 1, tipeo 1 |
| 43702 | Levantar la mirada, ordenar la vida | content | 24 | acento 9, forma 12, mayuscula 3 |
| 61954 | El legado de Melina Furman: cómo aprender a aprender nos cambia la vida | content | 1 | tipeo 1 |
| 58975 | Momentos de meditación | content | 4 | forma 2, puntuacion 2 |
| 61865 | Orientación sexual e identidad: respeto, diálogo y amor, con Santiago Miguens | content | 1 | puntuacion 1 |
| 61805 | Cómo acompañar la infancia vulnerada con cuidado y comunidad en hogares de niños, con Sofía Paz | - | 0 |  |
| 1045 | Un Buen Día | content+title | 9 | acento 8, mayuscula 1 |
| 61745 | Joanna Macy, la profeta del Gran Giro | content | 18 | forma 16, mayuscula 1, voseo 1 |
| 61801 | 4 claves para la felicidad: Amor propio, excelencia y propósito de vida con Roberto Pérez (parte 2) | title | 1 | mayuscula 1 |
| 61797 | 4 claves para la felicidad: Amor propio, excelencia y propósito de vida con Roberto Pérez (parte 1) | title | 1 | mayuscula 1 |
| 61792 | ¿Cómo crear salud desde adentro con un enfoque integral? con Stella Maris Maruso | content | 2 | puntuacion 1, tipeo 1 |
| 61789 | Habitar el Cuerpo: claves del Focusing para conectar con la Sabiduría Interna con Fernanda Acuña | title | 2 | mayuscula 2 |
| 60963 | Sabiduría, conciencia y compasión | content | 3 | acento 1, forma 2 |
| 60997 | Cómo el mindfulness transforma tus relaciones: aceptación, silencio y conexión con Delfina Achaval | - | 0 |  |
| 30557 | Despertar a la vida | content | 11 | acento 1, forma 4, mayuscula 2, tipeo 1, voseo 3 |
| 61043 | Discapacidad, inclusión y ternura: cómo el amor y la comunidad transforman vidas con Lucre Wicht | content | 1 | forma 1 |
| 61061 | Herramientas emocionales para criar con conciencia, empatía y firmeza con Maritchu Seitún | content | 1 | acento 1 |
| 19448 | El precio de la paz | content | 5 | acento 2, forma 1, mayuscula 1, tipeo 1 |
| 22016 | El precio de la paz (continuación) | content | 9 | forma 1, link 1, mayuscula 4, tipeo 3 |
| 61066 | Habitar el Ser: una conversación sobre el cuidado, el silencio y la comunidad con Gustavo Rodio | - | 0 |  |
| 60558 | ¡Socorro! ¡Socorro! | content | 1 | acento 1 |
| 60512 | Las “armas” de la paz | content+title | 3 | acento 1, forma 2 |
| 61070 | ¿Cómo pasar del auto odio al autoamor? con Virginia Gawel | content+title | 2 | tipeo 2 |
| 61073 | Comunicación no violenta: conectar mejor, expresar lo que sentimos y hacer pedidos efectivos con Juan Catalano | - | 0 |  |
| 61078 | Amar al mundo, espiritualidad en acción y el poder de las emociones esenciales, con Fabiana Fondevila | - | 0 |  |
| 60368 | ¡Adiós, Papa Francisco! | - | 0 |  |
| 61082 | Decir sí a la vida: el arte de sufrir con sentido, con Joan Garriga | - | 0 |  |
| 60423 | La gratitud, camino a la Presencia – Cuarta parte | content | 8 | acento 2, forma 5, tipeo 1 |
| 60306 | Saludos de Pascuas de Br. David | content | 6 | acento 2, forma 4 |
| 61085 | ¿Por qué la gratitud es clave para manejar el estrés y vivir mejor? con Joaquin Grehan | title | 1 | acento 1 |
| 60195 | La gratitud, camino a la Presencia – Tercera parte | content | 3 | forma 3 |
| 60456 | Espiritualidad y vínculos | content | 10 | acento 1, forma 6, mayuscula 3 |
| 60110 | La gratitud, camino a la Presencia – Segunda parte | content | 22 | acento 1, forma 19, tipeo 2 |
| 61088 | Más allá del rol: liderazgo, inclusión y transformación, con Mercé Brey | - | 0 |  |
| 60073 | La gratitud, camino a la Presencia – Primera parte | content | 7 | acento 6, forma 1 |
| 61091 | Potenciar los vínculos familiares: el arte de aceptar, pertenecer y ser uno mismo, con Matías Muñoz | - | 0 |  |
| 61094 | Danzar la vida, con Claudia Dipaq Manani | title | 1 | tipeo 1 |
| 59987 | Oir y escuchar | content+title | 10 | acento 2, forma 7, mayuscula 1 |
| 61097 | Honrar la vida: del dolor a la gratitud, con Mónica Boysen | - | 0 |  |
| 61100 | Más humanidad: repensar el tiempo, el éxito y la vejez, con Carl Honoré | - | 0 |  |
| 59791 | El silencio&#8230; ¿será? | content | 10 | forma 8, mayuscula 1, voseo 1 |
| 61103 | Rituales, fraternidad y un nuevo contrato social, con Patricio Grehan | - | 0 |  |
| 3009 | ¿Qué es el corazón? | content | 8 | acento 2, forma 3, mayuscula 1, puntuacion 2 |
| 61106 | Autoconocimiento, Práctica y Crianza: Claves para Potenciar el Desarrollo Humano con Cristian Plebst (Parte 2) | title | 1 | mayuscula 1 |
| 61109 | Un nuevo paradigma: neurociencia y espiritualidad, con Christian Plebst (Parte 1) | content+title | 2 | mayuscula 1, puntuacion 1 |
| 46371 | El sentido del tiempo | content | 11 | forma 9, mayuscula 1, voseo 1 |
| 61113 | Incertidumbre, Creatividad y Presencia, con Diego Arrascaeta | content+title | 2 | mayuscula 1, tipeo 1 |
| 59443 | Lo posible siempre está presente | content | 3 | mayuscula 1, puntuacion 1, tipeo 1 |
| 61116 | ¿Cómo Cultivar la Inteligencia Espiritual? con Andy Saporiti | content+title | 5 | acento 3, mayuscula 1, tipeo 1 |
| 61119 | Paradigmas emergentes, activismo delicado y aprendizaje integral, con Delfina Terrado | - | 0 |  |
| 61122 | Sabiduría del Ermitaño: Espiritualidad y Símbolos con Ana María Llamazares | title | 1 | mayuscula 1 |

## Dudas (no se cambió nada, a decidir)

- **65714** (Alimentar la Gran Canción): Título «Alimentar la Gran Canción»: Gran Canción es concepto del Hermano David, no se cambia.
- **65714** (Alimentar la Gran Canción): En una cita de participante: «hasta me habiliten a volver a visitarla» (falta «que»), no se cambió por ser texto citado.
- **65714** (Alimentar la Gran Canción): «¿Qué vasta red de manos, dones e intenciones invisibles hicieron posible...?»: concordancia sujeto singular/verbo plural, no se cambió.
- **60437** (Del «yo» al «nosotros»): Título del libro «El padrenuestro - Una oración para todos»: se bajó la mayúscula de «Padrenuestro», se dejó el guion y la mayúscula de «Una»; verificar el título oficial.
- **60437** (Del «yo» al «nosotros»): Comillas simples rectas anidadas ('yo', 'nosotros') en el h2 no se tocaron.
- **60437** (Del «yo» al «nosotros»): Tuteo en el diálogo traducido de Br. David y Brigitte (como tú dices, ¿Te tomas...) no se cambió por ser texto citado.
- **65463** (100 años de Brother David Steindl-Rast): Firma «lunes 14 de julio de 2026»: el 14/7/2026 es martes (el 10/7 fue viernes); confirmar la fecha.
- **65463** (100 años de Brother David Steindl-Rast): «Lizzie Testa» y «Lizzie Rizzo» aparecen como apellidos distintos de la misma persona; no se cambió.
- **65463** (100 años de Brother David Steindl-Rast): «en honor al cumpleaños del Brother» queda con «Brother» suelto; no se cambió.
- **65463** (100 años de Brother David Steindl-Rast): Hay etiquetas h4 sin cerrar en la sección «Un siglo que da frutos»; no se tocó.
- **65463** (100 años de Brother David Steindl-Rast): «una persona que se veía estaba atravesando» tiene una construcción dudosa; no se cambió.
- **29200** (Hermano David: una semblanza): En la cita «¿Es usted hermano David el lavacopas?» queda «hermano David» en minúscula por ser texto citado.
- **29200** (Hermano David: una semblanza): En citas quedan «iglesia» y «antiguo testamento» en minúscula por ser texto citado.
- **29200** (Hermano David: una semblanza): El h2 dice «está cercano a cumplir 100 años» y Br. David ya cumplió 100 en julio de 2026; texto desactualizado, no se cambió.
- **29200** (Hermano David: una semblanza): Los reemplazos con «todas» sobre «“» y «”» deben aplicarse al final (hay reemplazos específicos de comillas rectas que no los contienen, pero conviene el orden de la lista).
- **16423** (La comunicación no violenta): Aplicar el reemplazo específico de «El libro “Comunicación No Violenta” expresa» antes de los «todas» de comillas.
- **16423** (La comunicación no violenta): Tuteo dentro de citas de Rosenberg (Eres, tienes, dices, Te sientes) no se cambió por ser texto citado.
- **16423** (La comunicación no violenta): «elementos claves» podría ser «elementos clave»; no se cambió.
- **63434** (El poder de la Vida): Título «El poder de la Vida» (y «poder de la Vida» en el h2): «Vida» con mayúscula parece intencional como concepto; no se cambió. Alternativa: «El poder de la vida».
- **3607** (Estrecho es el camino): «traducción de David F. y Marvin Swenson (Harpers Brothers...)»: probablemente David F. Swenson y Harper & Brothers, no cambiado
- **3607** (Estrecho es el camino): «¿Cómo voy a transitar por ese camino?, ¿Cómo voy a vivir mi vida?»: segunda pregunta con mayúscula tras coma, texto de Br. David, no cambiado
- **63148** (El torrente vital del universo): El título del iframe de YouTube dice «La corriente vital del universo» y la entrada «El torrente vital del universo»: no cambiado
- **63017** (Una misteriosa Fuerza evolutiva): «Fuerza» con mayúscula en el título y en el extracto: podría ser concepto propio de Br. David, no cambiado
- **26460** (¿Le tenemos miedo al silencio?): Tuteo («puedes», «sientas», «tu cuerpo») en la traducción de Thich Nhat Hanh, no cambiado por ser texto de autor
- **62902** (Br. David habla del Yoga): «Yoga», «Budismo», «Hinduismo», «Judaísmo», «Cristianismo» con mayúscula en el texto de Br. David, no cambiados por ser texto de autor
- **62902** (Br. David habla del Yoga): «lo que se les está enseñado» parece error de redacción (¿«se les ha enseñado»?), no cambiado
- **62902** (Br. David habla del Yoga): Título de la entrada propuesto en minúscula: «Br. David habla del yoga»
- **62750** (Aprender a fluir con la Vida): Título «¿Confías en la Vida?» y «¿Cuál de estas dos actitudes básicas eliges?» y preguntas «¿Crees...?»: tuteo del texto traducido de Br. David, no cambiado
- **62750** (Aprender a fluir con la Vida): «Vida» con mayúscula en título y texto: concepto de Br. David, no cambiado
- **62726** (La educación y la dignidad humana): Nombre del encuentro «Educando a Nuestro Futuro»: ¿mayúsculas propias del nombre del evento? No cambiado
- **39158** (&#8220;¡Yo tengo un sueño!&#8221;): «Gracias a Dios todopoderoso, ¡Por fin somos libres!»: mayúscula tras coma en la traducción del discurso, no cambiada
- **62536** (Recuperar la escucha): Hay un </em> sobrante al final del párrafo «Cada capítulo revela...» sin <em> de apertura: no tocado por ser etiqueta
- **31129** (Empieza de cerca): «hermano David» en minúscula dentro del relato de David Whyte (texto de otro autor, no entre comillas): se pasó a «Hermano David» por la regla de nombres de la casa; revisar si se prefiere respetar el texto original. También «El hermano respondió» queda igual (uso genérico).
- **62333** (La compasión como alivio del malestar y la ansiedad: claves para cuidarte mejor, con Natalí Gumiy): El título dice «Natalí Gumiy» y el contenido «Natali Gumiy»: nombre de persona, no se cambió; confirmar cuál es la grafía correcta.
- **32909** (Conocer para amar): «recién durante la noche es que la hembra quien duerme en el nido»: construcción gramaticalmente rota (falta un verbo); no se reescribió.
- **62219** (¿Cómo encontrar paz y claridad mental con el Ayurveda? con María Ezcurra): «Qué es el Ayurveda y cómo aplicarla»: concordancia de género (el Ayurveda / aplicarla), no cambiado
- **62161** (¡Gracias, Jane Goodall!): «-decía-» usa guion corto en lugar de raya (—), no cambiado
- **33345** (Esperanza: apertura a la sorpresa): Comillas curvas “ ” en citas de Rilke, Coffin y Tolstoi dentro del texto (varias), no cambiadas por ser textos citados
- **62127** (¿Qué huella dejamos en el mundo y cómo podemos vivir en coherencia con quienes somos? con Dani Dini): La lista de temas está en una sola línea sin saltos ni puntuación; no se toca
- **62082** (Cómo entrenar tu atención para volver a enamorarte de la vida, con Marina Lisenberg): «Amalia Insua» aparece sin tilde; en otra entrada del lote figura «Amalia Insúa». No se cambió.
- **61954** (El legado de Melina Furman: cómo aprender a aprender nos cambia la vida): «Amalia Insúa» (con tilde) aquí y «Amalia Insua» (sin tilde) en otras entradas; no se cambió.
- **61865** (Orientación sexual e identidad: respeto, diálogo y amor, con Santiago Miguens): «Amalia Insua» sin tilde; no se cambió.
- **61805** (Cómo acompañar la infancia vulnerada con cuidado y comunidad en hogares de niños, con Sofía Paz): «Amalia Insua» sin tilde; no se cambió.
- **1045** (Un Buen Día): El texto del video usa tuteo («Crees», «tienes»); es texto de Br. David, no se cambió. «Buen Día» aparece en mayúsculas en el extracto y en el título del iframe; podría ser concepto propio.
- **1045** (Un Buen Día): Posible concepto propio; confirmar.
- **61745** (Joanna Macy, la profeta del Gran Giro): «Trabajo que Reconecta» y «El Gran Giro» son posibles conceptos propios; no se cambiaron.
- **61792** (¿Cómo crear salud desde adentro con un enfoque integral? con Stella Maris Maruso): «Amalia Insua» sin tilde; no se cambió.
- **60963** (Sabiduría, conciencia y compasión): En el texto de Br. David hay comillas rectas y curvas mezcladas, no se tocaron por ser texto citado
- **60963** (Sabiduría, conciencia y compasión): «Sören» (Søren Kierkegaard) no se cambió por ser nombre propio
- **60997** (Cómo el mindfulness transforma tus relaciones: aceptación, silencio y conexión con Delfina Achaval): Salto de línea suelto en «vínculo
consciente», no se cambió
- **30557** (Despertar a la vida): Comillas curvas dentro de las citas de Br. David no se cambiaron
- **19448** (El precio de la paz): «deberíamos suponer que un bien altamente deseable implica pagar un precio excesivamente alto»: posible falta de «no» en la traducción, no se cambió
- **19448** (El precio de la paz): «se abrirá para acoger todos»: quizá falte «a», no se cambió
- **19448** (El precio de la paz): «con la intención que dejara de cantar»: falta «de», no se cambió por ser texto traducido
- **22016** (El precio de la paz (continuación)): «dentro nuestro» no se cambió (texto traducido)
- **61066** (Habitar el Ser: una conversación sobre el cuidado, el silencio y la comunidad con Gustavo Rodio): Título «Habitar el Ser»: si «Ser» es concepto propio no cambiar, si no sería «Habitar el ser»
- **60558** (¡Socorro! ¡Socorro!): Firma «Tu hermano David» es texto de Br. David, no se cambió
- **60558** (¡Socorro! ¡Socorro!): El primer <p style> del recuadro no tiene cierre </p>, no se tocó
- **60423** (La gratitud, camino a la Presencia – Cuarta parte): «¿por qué existe el tiempo? ¿por qué existe el tiempo?» aparece repetida en el texto citado, no se cambió
- **60306** (Saludos de Pascuas de Br. David): Firma «Tu hermano David»: es la despedida de la carta de Br. David, no se cambió a «Hermano David»
- **60110** (La gratitud, camino a la Presencia – Segunda parte): El atributo title del iframe dice «Primera parte» en una entrada que es la Segunda parte (está dentro de una etiqueta, no se tocó)
- **60110** (La gratitud, camino a la Presencia – Segunda parte): «estos show de marionetas» (¿shows?) no se cambió
- **60073** (La gratitud, camino a la Presencia – Primera parte): «significa que nos hace nada» parece faltar un «no», no se cambió
- **60073** (La gratitud, camino a la Presencia – Primera parte): «una actualidad con el que» concordancia dudosa en texto citado, no se cambió
- **61091** (Potenciar los vínculos familiares: el arte de aceptar, pertenecer y ser uno mismo, con Matías Muñoz): «la culpa posible indicador de crecimiento» parece faltar «como» o similar, no se cambió
- **61094** (Danzar la vida, con Claudia Dipaq Manani): El título dice «Manani» y el texto dos veces «Mamani»; se propone alinear al texto, confirmar el apellido
- **59987** (Oir y escuchar): «El Silencio es ese espacio sagrado» con mayúscula, parece concepto propio, no se cambió
- **3009** (¿Qué es el corazón?): Tuteo («tú me haces», «te doy mi corazón») queda: es texto de Br. David y de la carta citada.
- **3009** (¿Qué es el corazón?): «Hassidic» (probable «jasídicos») y «occidente» (¿Occidente?) no se cambian: texto traducido de Br. David.
- **61106** (Autoconocimiento, Práctica y Crianza: Claves para Potenciar el Desarrollo Humano con Cristian Plebst (Parte 2)): «Cristian» en el título vs «Christian» en el contenido y en la Parte 1: se unificó a «Christian».
- **59443** (Lo posible siempre está presente): Artículo traducido de Joe Primo en tuteo («Detente», «te detienes», «Eres», «puedes»): no es texto citado ni de Br. David, pero se dejó sin tocar por ser texto de otro autor; decidir si se pasa a voseo.
- **59443** (Lo posible siempre está presente): «para darnos cuenta que» (falta «de que»): no se cambió.
- **61122** (Sabiduría del Ermitaño: Espiritualidad y Símbolos con Ana María Llamazares): Título del libro «La sabiduría de los ermitaños, diálogos para la convergencia espiritual»: puede faltar dos puntos y comillas/cursiva; no se cambió sin verificar el título real.
- **61122** (Sabiduría del Ermitaño: Espiritualidad y Símbolos con Ana María Llamazares): «Arcano IX del Tarot»: ¿«tarot» en minúscula? no se cambió.
