# Sitio viviragradecidos.org · correcciones de ortografía, tanda 3 del blog (entradas de 2020 a 2022)

*Preparado el 12/11/2026 en solo lectura. Fuente: el contenido crudo de cada entrada leído con el conector WordPress.com (`wpcom-mcp-posts-get`, `context=edit`, sitio 235490878). No se cambió nada en el sitio. Los reemplazos están en `analisis/sitio-ortografia-blog-3-2026-11.json`, con el mismo formato que el de las tandas 1 y 2.*

> **Aplicado el 13/11/2026 (06:30)** por REST desde el wp-admin de producción, en una sola pasada de 510 entradas (el JSON entró al navegador como archivo, no pegado), con conteo de ocurrencias antes de cada reemplazo y un fallback para los títulos que el crudo guarda con comillas rectas. Las 510 con respuesta 200. Saltados y resueltos a mano: 30550 (punto antes del cierre), 38180 (dos espacios duros), 12692 (espacio raro antes de «hermano David»), 44425 (sin `<em>` en el crudo). Las dudas de criterio (voseo en 32755 y 41432 no aplicado por ser traducción y práctica guiada; «click» → «clic»; cierres de cita agregados; mayúscula tras dos puntos) quedaron como las propuso la sesión, según las reglas de Franco. **Spam sacado:** siete entradas tenían un párrafo final de casinos o un link ajeno (33559, 26628, 29733, 15785, 16699, 8288 y 46157); se encontraron buscando «casino», «slots», «bonus» y «kmsauto» en el sitio y se quitó solo ese párrafo o link. Chequeo posterior de comillas en las 510: dos entradas con una cita sin cerrar que ya venía así (34076 y 41826), cerradas a mano; el resto emparejado y sin “ ” sueltas.

## Hoy

- **563 entradas** publicadas entre 2020-01-01 y 2022-12-31 (lista completa con `wpcom-mcp-posts-list`, 6 páginas de 100), **2210 reemplazos** en 510 entradas. Sin reemplazos: 53.
- Por motivo: forma 743, voseo 728, mayuscula 317, tipeo 161, puntuacion 136, acento 125.
- El JSON tiene 594 objetos: uno de `content` por entrada (con lista vacía si no hay cambios) y objetos extra de `title` donde corresponde. No hay cambios de `excerpt` (todos vacíos).
- Las comillas curvas se convierten con reemplazos `"todas": true` sobre “ y ” (al final de cada lista). Donde hay comillas anidadas, simples o sin cierre se usaron reemplazos uno por uno, o el reemplazo ‘ ’ → “ ” va después de los `todas` (ver las notas por entrada).

## Cómo aplicarlo

- Cada objeto: `id`, `titulo`, `campo`, `modified`, `reemplazos` (`antes`, `despues`, `motivo`, `todas`). Antes de aplicar, comparar `modified` con la actual: varias entradas se modificaron el 12/11/2026 (por ejemplo 38811, 38358, 38884, 44580, 45551, 46123, y las de Programa Brújula y Yuimaaru) y conviene releerlas.
- Respetar el orden de cada lista. En las entradas donde un `despues` ya contiene « » o “ ” (comillas anidadas, citas sin cierre), el orden importa.
- Los cambios de `title` se aplican con el campo `title` sobre el título crudo (algunos vienen con entidades, como `&#8220;`); para `content`, sobre el crudo tal cual (HTML, saltos de línea y entidades).

## Qué no se pudo verificar

- **Unicidad por script: ninguna.** El crudo vuelve del conector solo como respuesta de la herramienta y no se guarda en disco. Cada `antes` lo contó a ojo el subagente que leyó esa entrada. La sesión que aplica tiene que contar ocurrencias contra el contenido actual y saltar (y avisar) cualquier `antes` que no aparezca exactamente una vez.
- Los `todas` de comillas suponen que todas las comillas “ ” restantes de la entrada son de citas o términos y van emparejadas.
- Los títulos que el listado muestra con « » pero cuyo crudo trae comillas rectas (33331, 33787, 39763, 39864) se propusieron sobre el crudo; si el sitio los guarda distinto, el `antes` no va a coincidir.
- Contenido dinámico (listados, formularios, bloques de plugins) no está en el crudo y no se revisó. Ninguna URL se probó.

## Hallazgos para revisar a mano (no se cambió nada)

- **Spam inyectado:** 33559 (Digitalito) y 26628 (Naturaleza) tienen un párrafo de casinos online al final. 46157 (Sanar la mirada hacia el otro) tiene un link ajeno en el h4 final (`descargar kmsauto`, kmsauto.tech). Conviene sacarlos y revisar si hay más entradas con lo mismo.
- **Links raros (ver notas):** 32278 (texto del link de Zoom no coincide con el href), 34401 y 34249 (Zoom/YouTube), 35892 (botón que apunta a la misma entrada), 44327 (primer link de «También te puede interesar» apunta a otra entrada), 40840 (ID de YouTube de 12 caracteres). 34420 repite en el cuerpo el texto de otra charla.

## Por entrada

| id | Título | Campo | Reemplazos | Por motivo |
|---|---|---|---|---|
| 30575 | Curso online: Descubre la gratitud | content | 5 | forma 2, mayuscula 2, voseo 1 |
| 30565 | El año de tu vida | content | 4 | puntuacion 2, voseo 2 |
| 30550 | Ser testigos | content | 8 | acento 1, forma 6, tipeo 1 |
| 30524 | Día Internacional de la Educación | content | 2 | forma 1, tipeo 1 |
| 30512 | Para tener un Buen Día | title+content | 14 | acento 2, forma 6, mayuscula 3, puntuacion 2, voseo 1 |
| 30856 | Ser el cambio: Prácticas para darte a luz | title+content | 5 | forma 2, mayuscula 1, tipeo 2 |
| 30960 | Ampliar la mirada | content | 3 | forma 2, mayuscula 1 |
| 31384 | La paz de las cosas salvajes | content | 2 | forma 2 |
| 31225 | Entre el miedo y la negación… la acción correcta | content | 3 | acento 1, forma 2 |
| 31434 | Tiempos de Covid-19 | content | 7 | acento 3, forma 1, mayuscula 3 |
| 7105 | ¿Qué hacer en una crisis? | content | 5 | forma 3, mayuscula 1, tipeo 1 |
| 31619 | El árbol de las prácticas contemplativas | content | 4 | acento 2, forma 2 |
| 31652 | ¿Qué nos hace humanos? | content | 3 | mayuscula 3 |
| 31690 | Enfocarnos en el bien común | content | 3 | forma 2, tipeo 1 |
| 16282 | Pesimismo, optimismo y esperanza | content | 7 | acento 4, forma 3 |
| 31720 | Un silencio nuevo | - | 0 |  |
| 31732 | Coronavirus: autodefensa de la propia Tierra | content | 3 | forma 2, tipeo 1 |
| 31743 | Cómo llevar nuestros vínculos en la cuarentena | content | 2 | puntuacion 1, voseo 1 |
| 31818 | Práctica de centramiento | - | 0 |  |
| 31815 | Respiración: cielo y tierra | - | 0 |  |
| 31810 | Buscar la oportunidad | - | 0 |  |
| 31805 | Cómo vincularnos con el miedo | - | 0 |  |
| 31797 | Prácticas sencillas de respiración | - | 0 |  |
| 31799 | Reforzar el sistema inmune | - | 0 |  |
| 31793 | Cultivar la paz | - | 0 |  |
| 31844 | Cuarentena en Cuaresma | content | 6 | forma 2, mayuscula 3, puntuacion 1 |
| 16158 | Cómo vencer nuestros miedos | content | 6 | acento 1, forma 4, mayuscula 1 |
| 31854 | En tiempos de pandemia | content | 3 | forma 2, tipeo 1 |
| 31892 | Práctica de autocentramiento | - | 0 |  |
| 31895 | Juventud: construir relaciones | content | 3 | forma 1, puntuacion 2 |
| 31957 | Auto-compasión | title+content | 2 | puntuacion 2 |
| 31961 | Auto-inducción | title+content | 2 | puntuacion 2 |
| 31966 | Las tres formas de soledad | content | 7 | acento 4, forma 2, puntuacion 1 |
| 31983 | La pregunta permanece | content | 2 | forma 2 |
| 31994 | Gracias, coronavirus | content | 2 | forma 2 |
| 32034 | Danza rítmica e intuitiva | content | 2 | mayuscula 2 |
| 32097 | Rezar el Padre Nuestro en tiempos del coronavirus | title+content | 5 | forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 32134 | Creatividad en tiempos de crisis | content | 4 | puntuacion 1, voseo 3 |
| 32133 | Las fortalezas de nuestros ancestros | content | 3 | voseo 3 |
| 32216 | Lavado de manos con atención plena | content | 2 | voseo 2 |
| 32098 | Mensaje del Dalai Lama | content | 1 | voseo 1 |
| 32001 | Yoga de Luz | content | 2 | voseo 2 |
| 32192 | La casa de huéspedes | content | 1 | acento 1 |
| 32219 | Disponible al presente | content | 2 | voseo 2 |
| 32072 | Actuar desde el silencio | content | 5 | acento 1, forma 3, mayuscula 1 |
| 32287 | Un otoño diferente | content | 3 | forma 2, puntuacion 1 |
| 32295 | Yoga energizante | content | 4 | mayuscula 2, voseo 2 |
| 32299 | Danza rítmica e intuitiva, segunda parte | content | 2 | mayuscula 2 |
| 32316 | Bendiciones | content | 10 | forma 8, mayuscula 1, voseo 1 |
| 32278 | Los vínculos en tiempos de coronavirus | content | 4 | voseo 4 |
| 32342 | Acostumbrados a esperar | content | 21 | acento 1, forma 8, mayuscula 1, tipeo 1, voseo 10 |
| 32425 | Inmunidad natural en tiempos de coronavirus | content | 3 | voseo 3 |
| 32497 | Un cambio de conciencia | content | 4 | mayuscula 3, voseo 1 |
| 32535 | Práctica de tapping | content | 3 | acento 1, voseo 2 |
| 32433 | Psicología y espiritualidad | content | 4 | puntuacion 1, voseo 3 |
| 32634 | Yoga energizante, segunda parte | content | 4 | mayuscula 2, voseo 2 |
| 32442 | Ritos cotidianos que transforman | content | 3 | voseo 3 |
| 32739 | Nuestro verdadero Ser | content | 7 | forma 6, tipeo 1 |
| 32452 | Acompañar a los chicos | content | 3 | puntuacion 1, voseo 2 |
| 32769 | Avivar el fuego | content | 4 | forma 2, puntuacion 2 |
| 32755 | Día de la Tierra, hoy más que nunca | content | 7 | forma 7 |
| 32786 | Seres humanos plenos | content | 2 | voseo 2 |
| 32690 | El impacto social de la pandemia | content | 2 | voseo 2 |
| 32794 | Transitando los duelos | content | 4 | mayuscula 2, voseo 2 |
| 32806 | Crecer en la vulnerabilidad | content | 3 | voseo 3 |
| 32951 | Danza rítmica e intuitiva &#8211; Libertad y alegría | content | 1 | puntuacion 1 |
| 32968 | Cuando se corren los velos | content | 3 | forma 2, puntuacion 1 |
| 32963 | La neurobiología del miedo | content | 3 | tipeo 1, voseo 2 |
| 33030 | Las fortalezas de nuestros ancestros | content | 2 | voseo 2 |
| 32986 | Creatividad en tiempos de crisis | content | 2 | voseo 2 |
| 32987 | Inmunidad natural en tiempos de coronavirus | content | 2 | voseo 2 |
| 32988 | Psicología y espiritualidad | content | 3 | tipeo 1, voseo 2 |
| 32998 | Ritos cotidianos que transforman | content | 2 | voseo 2 |
| 33001 | Acompañar a los chicos | content | 2 | voseo 2 |
| 33003 | El estrés en cuarentena | content | 2 | voseo 2 |
| 32945 | Tras las huellas de San Francisco de Asís | content | 2 | voseo 2 |
| 33007 | Seres humanos plenos | content | 2 | voseo 2 |
| 33010 | La neurobiología del miedo | content | 2 | voseo 2 |
| 33012 | El impacto social de la pandemia | content | 2 | voseo 2 |
| 33038 | A las cosas por su nombre | content | 3 | forma 3 |
| 32974 | Reencantar el mundo | content | 3 | voseo 3 |
| 10239 | Lavar los platos con reverencia | content | 6 | acento 1, forma 2, mayuscula 3 |
| 33076 | ¡Un virus con corona salió a pasear! | content | 2 | voseo 2 |
| 33157 | El secreto en la oscuridad | content | 2 | voseo 2 |
| 33170 | El monstruo de mis sueños | content | 4 | puntuacion 2, voseo 2 |
| 33173 | Malena y punto | content | 4 | forma 2, voseo 2 |
| 33175 | Ensalada de princesas | content | 4 | forma 2, voseo 2 |
| 33193 | El cansancio emocional | content | 3 | voseo 3 |
| 33232 | Hugo Mujica - Reflexiones sobre la pandemia | content | 2 | puntuacion 1, tipeo 1 |
| 33194 | El viaje del héroe | content | 3 | voseo 3 |
| 33247 | Saludo al sol para niños | content | 4 | forma 2, voseo 2 |
| 33261 | Tras las huellas de San Francisco de Asís | content | 2 | voseo 2 |
| 33257 | Reencantar el mundo | content | 2 | voseo 2 |
| 33287 | El chivo expiatorio | content | 3 | acento 1, forma 2 |
| 33215 | Las múltiples dimensiones de la salud | content | 4 | forma 1, voseo 3 |
| 33327 | ¡Ubuntu! | content | 3 | forma 1, voseo 2 |
| 33216 | Abrazar los miedos | content | 3 | voseo 3 |
| 33413 | Danza rítmica e intuitiva &#8211; De la voluntad al sentir | content | 5 | forma 2, puntuacion 2, voseo 1 |
| 33331 | Reviviendo "Celebration" | content+title | 7 | forma 3, voseo 4 |
| 33374 | El arquetipo del buscador | content | 3 | voseo 3 |
| 33488 | La tarea imposible | content | 5 | forma 3, puntuacion 2 |
| 33419 | Espacio de calma para la comunidad | content | 4 | voseo 4 |
| 33435 | Resiliencia en tiempos de crisis | content | 4 | voseo 4 |
| 33559 | Digitalito | content | 2 | voseo 2 |
| 33563 | La niña que iluminó la noche | content | 3 | forma 1, voseo 2 |
| 33568 | Encender la vida | content | 4 | voseo 4 |
| 33578 | Cuando la tormenta pase | content | 2 | forma 2 |
| 33595 | El cansancio emocional | content | 3 | tipeo 1, voseo 2 |
| 33601 | No hay tiempo para apurarse | content | 4 | acento 1, forma 2, tipeo 1 |
| 33637 | Reencontrar el sentido | content | 4 | tipeo 1, voseo 3 |
| 33651 | Aprender a ser humanos | content | 6 | mayuscula 1, puntuacion 1, tipeo 1, voseo 3 |
| 33671 | Profundizando sobre el cansancio emocional | content | 4 | voseo 4 |
| 33668 | La noche oscura del alma | content | 3 | acento 1, forma 2 |
| 33692 | Invitación al asombro | content | 3 | voseo 3 |
| 33709 | El secreto de Milton | content | 3 | mayuscula 1, voseo 2 |
| 33662 | La trama invisible del conversar | content | 4 | tipeo 1, voseo 3 |
| 33716 | ¡Nuevos libros! | content | 6 | forma 3, voseo 3 |
| 33679 | Reflexiones sobre educación | content | 5 | puntuacion 1, tipeo 1, voseo 3 |
| 33739 | Ashtanga Yoga | content | 3 | forma 1, voseo 2 |
| 33737 | Saludo al sol &#8211; Primera parte | content | 2 | voseo 2 |
| 33738 | Saludo al sol &#8211; Segunda parte | - | 0 |  |
| 33774 | Fortalecer el sistema inmune | content | 5 | acento 1, forma 3, mayuscula 1 |
| 33784 | Abrazar los miedos | content | 2 | voseo 2 |
| 33787 | Reviviendo «Celebration» | content+title | 6 | forma 4, voseo 2 |
| 33789 | Resiliencia en tiempos de crisis | content | 2 | voseo 2 |
| 33791 | Espacio de calma para la comunidad | content | 2 | voseo 2 |
| 33793 | Encender la vida | content | 2 | voseo 2 |
| 33795 | Reencontrar el sentido | content | 2 | voseo 2 |
| 33799 | Aprender a ser humanos | content | 2 | voseo 2 |
| 33801 | Profundizando sobre el cansancio emocional | content | 3 | voseo 3 |
| 33760 | La esperanza como faro | content | 5 | forma 1, tipeo 1, voseo 3 |
| 33821 | A golpes | - | 0 |  |
| 33817 | El sentido amoroso de las emociones aflictivas | content | 4 | acento 1, voseo 3 |
| 33862 | La tibieza que abriga lo pequeño | content | 2 | tipeo 2 |
| 33762 | La cuarentena con ojos adolescentes | content | 4 | tipeo 1, voseo 3 |
| 33912 | Prácticas de sintonía | content | 10 | acento 1, forma 4, puntuacion 5 |
| 33899 | Creer para ver | content | 10 | forma 2, mayuscula 4, tipeo 1, voseo 3 |
| 33937 | Por un mundo libre de racismo | content | 8 | acento 1, forma 6, voseo 1 |
| 33872 | La espiritualidad como vivencia | content | 4 | tipeo 1, voseo 3 |
| 34000 | Fuimos peces | - | 0 |  |
| 34014 | Vivir en la abundancia | content | 4 | tipeo 1, voseo 3 |
| 34063 | Colaborar con lo inevitable | content | 3 | forma 2, tipeo 1 |
| 34076 | ¡Detente, mira, avanza! | content | 6 | acento 1, forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 34092 | La segunda mitad de la vida | content | 4 | tipeo 1, voseo 3 |
| 34117 | La alegría como práctica | content | 3 | voseo 3 |
| 34148 | El ermitaño del tarot | content | 6 | forma 2, tipeo 1, voseo 3 |
| 34165 | La alegría como práctica | content | 2 | voseo 2 |
| 34168 | Defensa de la alegría | content | 1 | forma 1 |
| 34176 | Una familia fuera de serie | content | 4 | acento 1, voseo 3 |
| 34213 | Apego y desapego | content | 5 | forma 2, voseo 3 |
| 34249 | Soltar para recibir | content | 5 | voseo 5 |
| 34465 | Solsticio | - | 0 |  |
| 34401 | La biología de la abundancia | content | 3 | voseo 3 |
| 34414 | Reflexiones sobre educación | content | 3 | puntuacion 1, voseo 2 |
| 34416 | La esperanza como faro | content | 2 | voseo 2 |
| 34418 | El sentido amoroso de las emociones aflictivas | content | 3 | acento 1, voseo 2 |
| 34420 | La cuarentena con ojos adolescentes | content | 3 | acento 1, voseo 2 |
| 34422 | La espiritualidad como vivencia | content | 2 | voseo 2 |
| 34424 | Vivir en la abundancia | content | 2 | voseo 2 |
| 34445 | El viaje del héroe | content | 3 | mayuscula 1, voseo 2 |
| 34443 | Las múltiples dimensiones de la salud | content | 3 | mayuscula 1, voseo 2 |
| 34432 | La trama invisible del conversar | content | 2 | voseo 2 |
| 34426 | Invitación al asombro | content | 2 | voseo 2 |
| 34434 | La segunda mitad de la vida | content | 2 | voseo 2 |
| 34436 | El ermitaño del tarot | content | 6 | forma 2, puntuacion 2, voseo 2 |
| 34438 | Creer para ver | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 34447 | Apego y desapego | content | 4 | forma 2, voseo 2 |
| 34441 | Una familia fuera de serie | content | 4 | acento 2, voseo 2 |
| 34454 | Soltar para recibir | content | 2 | voseo 2 |
| 34495 | Cuando Camila salió de viaje | content | 4 | voseo 4 |
| 34499 | ¡Adiós, timidez! | content | 3 | voseo 3 |
| 34460 | Plantas para la calma | content | 3 | voseo 3 |
| 34676 | Tai Chi, calma en movimiento | content | 3 | voseo 3 |
| 34632 | ¡Nuevo libro! Mirar | content | 6 | forma 2, mayuscula 2, voseo 2 |
| 34695 | La vida como práctica | content | 3 | voseo 3 |
| 34739 | La vida como práctica | content | 2 | voseo 2 |
| 34737 | La biología de la abundancia | content | 2 | voseo 2 |
| 34735 | Plantas para la calma | content | 2 | voseo 2 |
| 35005 | Rituales de gratitud | content | 3 | puntuacion 1, voseo 2 |
| 34745 | Creer para ver: David Steindl-Rast | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 34807 | Mindfulness: calma y autocuidado | content | 4 | mayuscula 1, voseo 3 |
| 34762 | Presentación del Programa Presencia en Educación | content | 7 | mayuscula 6, voseo 1 |
| 34965 | Constelaciones familiares | content | 9 | forma 3, tipeo 2, voseo 4 |
| 35011 | Constelaciones familiares | content | 4 | forma 2, voseo 2 |
| 35014 | Pasión por ser | content | 2 | forma 2 |
| 35029 | Cuando no encajamos en el mundo | content | 8 | forma 3, tipeo 1, voseo 4 |
| 35040 | Mirar mejor | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35092 | Ecosistema de Aprendizaje Evolutivo Aletea | content | 7 | acento 1, forma 2, mayuscula 2, voseo 2 |
| 35105 | La magia del haiku | content | 6 | forma 2, mayuscula 1, voseo 3 |
| 35166 | ¡Nuevos libros! | content | 5 | mayuscula 2, voseo 3 |
| 35221 | Magia mayor | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35238 | Hacia un cuerpo de agua | content | 2 | tipeo 1, voseo 1 |
| 35256 | Cuando no encajamos en el mundo | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 35258 | Mirar mejor | content | 2 | voseo 2 |
| 35260 | Cantos que encantan | content | 4 | forma 2, voseo 2 |
| 35263 | Magia mayor | content | 2 | voseo 2 |
| 35271 | Atención plena en la vida cotidiana | content | 8 | forma 1, mayuscula 1, tipeo 2, voseo 4 |
| 35285 | El hijo del oso polar | content | 2 | voseo 2 |
| 35302 | Viaje de emociones | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35327 | Nuevos acuerdos | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35338 | Células imaginativas | content | 3 | forma 3 |
| 35458 | La pasión como motor | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35467 | Robin Hood y la flecha de plata | content | 2 | voseo 2 |
| 35531 | Las cataratas del paraíso | content | 2 | voseo 2 |
| 35631 | Atención plena en la vida cotidiana | content | 2 | voseo 2 |
| 35635 | Viaje de emociones | content | 2 | voseo 2 |
| 35702 | Forjando la armadura | content | 3 | acento 1, forma 2 |
| 35482 | Un encuentro con Br. David | content | 9 | forma 1, mayuscula 2, tipeo 2, voseo 4 |
| 35717 | La pasión como motor | content | 2 | voseo 2 |
| 35719 | Nuevos acuerdos | content | 2 | voseo 2 |
| 35807 | Autonomía emocional | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35834 | Los latidos de Yago | content | 2 | voseo 2 |
| 35962 | La mirada poética | content | 2 | voseo 2 |
| 35965 | Autonomía emocional | content | 3 | mayuscula 1, voseo 2 |
| 35969 | Alimentos para estar fuertes y sanos | content | 2 | voseo 2 |
| 35873 | La mirada poética | content | 7 | forma 1, tipeo 2, voseo 4 |
| 35892 | Caminos hacia el BienEstar | title+content | 4 | mayuscula 1, puntuacion 1, voseo 2 |
| 35920 | En cada rostro | content | 1 | acento 1 |
| 35929 | Un encuentro con Br. David | content | 8 | forma 6, mayuscula 1, tipeo 1 |
| 35950 | Coraje | content | 5 | forma 3, mayuscula 1, voseo 1 |
| 35940 | Conversaciones sobre educación | content | 6 | forma 1, mayuscula 1, voseo 4 |
| 35978 | El gallito que hacía salir el sol | content | 2 | voseo 2 |
| 36023 | Juntos pero no enredados | content | 3 | voseo 3 |
| 36051 | Meditación para médicos | content | 3 | mayuscula 1, voseo 2 |
| 36058 | Autorizarnos la felicidad | content | 7 | forma 2, puntuacion 1, voseo 4 |
| 36074 | Del duelo a la alabanza | content | 4 | voseo 4 |
| 36122 | Aprender a ser sencillos | content | 3 | forma 3 |
| 36116 | Conversaciones sobre educación | content | 8 | acento 1, forma 1, mayuscula 1, puntuacion 1, voseo 4 |
| 36141 | Conversaciones sobre Educación 1 | title+content | 4 | mayuscula 2, voseo 2 |
| 36143 | Juntos pero no enredados | content | 2 | voseo 2 |
| 36146 | Autorizarnos la felicidad | content | 5 | forma 2, puntuacion 1, voseo 2 |
| 36145 | Del duelo a la alabanza | content | 2 | voseo 2 |
| 36157 | Ciencia y Espiritualidad | title+content | 8 | mayuscula 6, voseo 2 |
| 36179 | El misterio de la vida | content | 7 | acento 1, forma 2, mayuscula 2, tipeo 2 |
| 36215 | Conversaciones sobre Educación 2 | title+content | 5 | acento 1, mayuscula 2, voseo 2 |
| 36217 | Ciencia y Espiritualidad | title+content | 7 | mayuscula 5, voseo 2 |
| 36289 | Honrar a la Pacha | content | 2 | forma 2 |
| 36258 | Intimar con las emociones | content | 4 | voseo 4 |
| 36316 | Conversaciones sobre educación | content | 6 | mayuscula 2, voseo 4 |
| 36437 | La vulnerabilidad reconocida | content | 4 | voseo 4 |
| 36465 | Todo cabe en un jarrito | content | 5 | forma 3, voseo 2 |
| 36468 | El contacto necesario | content | 5 | acento 3, forma 2 |
| 36488 | Intimar con las emociones | content | 2 | voseo 2 |
| 36490 | Conversaciones sobre Educación 3 | title+content | 5 | mayuscula 3, voseo 2 |
| 36499 | Los animales nos enseñan | content | 5 | puntuacion 1, voseo 4 |
| 36493 | La vulnerabilidad reconocida | content | 2 | voseo 2 |
| 36526 | Superar las creencias limitantes | content | 4 | voseo 4 |
| 36582 | Conversaciones sobre educación | content | 6 | mayuscula 2, voseo 4 |
| 36598 | Diálogos para la convergencia espiritual | content | 9 | forma 2, mayuscula 2, puntuacion 1, voseo 4 |
| 36637 | Religión y religiones | content | 4 | forma 2, mayuscula 2 |
| 36676 | Activando la calma | content | 7 | mayuscula 1, voseo 6 |
| 11178 | Sentir el Ahora eterno | content | 16 | forma 13, mayuscula 3 |
| 36922 | Los animales nos enseñan | content | 3 | puntuacion 1, voseo 2 |
| 36948 | Cine para el alma, cine por el planeta | content | 7 | forma 2, mayuscula 2, tipeo 2, voseo 1 |
| 37001 | El autocuidado del docente | content | 7 | forma 3, mayuscula 1, tipeo 2, voseo 1 |
| 25179 | Abraza tus charcos | content | 4 | acento 2, forma 2 |
| 37095 | ¡Nuevo libro! Plegarias para el despertar | content | 4 | forma 2, voseo 2 |
| 37103 | El mundo como espejo | content | 2 | voseo 2 |
| 37107 | Superar las creencias limitantes | content | 2 | voseo 2 |
| 37102 | Conversaciones sobre Educación 4 | content+title | 3 | mayuscula 1, voseo 2 |
| 37109 | Diálogos para la convergencia espiritual | content | 9 | forma 3, mayuscula 2, puntuacion 2, voseo 2 |
| 36801 | Ciclo Conversaciones sobre Educación | content+title | 4 | mayuscula 3, voseo 1 |
| 37141 | Conversaciones sobre educación 5 | content | 2 | voseo 2 |
| 37143 | Encontrar-te: Narrar para sanar | content+title | 5 | mayuscula 3, voseo 2 |
| 37160 | Los distintos modos de amar | content | 4 | puntuacion 2, voseo 2 |
| 37145 | Los paisajes del alma | content | 3 | tipeo 1, voseo 2 |
| 37142 | Conversaciones sobre educación 6 | content | 3 | mayuscula 1, voseo 2 |
| 37144 | Experiencias de gratitud | content | 4 | mayuscula 1, tipeo 1, voseo 2 |
| 37204 | Respiración de escucha profunda | content | 5 | mayuscula 1, voseo 4 |
| 37182 | La gratitud y la transformación de la sociedad | content | 2 | forma 2 |
| 37270 | ¡Nuevos cursos online! | content | 5 | forma 2, voseo 3 |
| 37659 | Lo que florece | content | 2 | voseo 2 |
| 37373 | Genérate momentos | content | 2 | forma 2 |
| 37452 | Retiro online: La gratitud como camino | content+title | 3 | mayuscula 2, voseo 1 |
| 37521 | El mejor regalo | content | 2 | forma 2 |
| 37597 | ¡Adiós, Quino! | content | 3 | forma 2, puntuacion 1 |
| 37620 | Día internacional de la no-violencia | content | 3 | forma 3 |
| 37648 | Conversaciones sobre educación 7 | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 37650 | La dimensión de la tristeza | content | 3 | tipeo 1, voseo 2 |
| 37656 | Refugio para el alma | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 37699 | Alegato a lo inútil | content | 3 | forma 2, mayuscula 1 |
| 37719 | Tiempo de florecer | content | 2 | forma 1, tipeo 1 |
| 37743 | Conversaciones sobre educación 8 | content | 6 | forma 2, mayuscula 2, voseo 2 |
| 37792 | Del reloj a la flor de loto | content | 4 | forma 2, voseo 2 |
| 37810 | Transitando los duelos | content | 6 | mayuscula 1, puntuacion 4, voseo 1 |
| 37823 | El perdón | content | 6 | forma 2, mayuscula 1, voseo 3 |
| 37826 | La salud mental de los adolescentes en cuarentena | content | 3 | mayuscula 1, voseo 2 |
| 1598 | Despiertos, atentos y alertas | content | 10 | acento 5, forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 37900 | Ciclo de cine ambiental: Voces de la Tierra | content | 4 | puntuacion 1, tipeo 1, voseo 2 |
| 37930 | Como un árbol | content | 2 | voseo 2 |
| 37933 | Comunicación positiva y eficaz | content | 2 | voseo 2 |
| 37936 | Encontrarte – Narrar para sanar | content | 4 | mayuscula 1, voseo 3 |
| 37939 | El arte de cambiar la mirada | content | 2 | voseo 2 |
| 37942 | Micro-momentos de conexión | content | 2 | voseo 2 |
| 24066 | Aceptarse y aceptar (continuación) | content | 7 | acento 2, forma 3, puntuacion 2 |
| 37968 | ¡Gracias! | content | 5 | forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 38003 | ¡Lanzamos el programa! | content | 1 | voseo 1 |
| 38156 | Los chiquitos y la cuarentena | content | 2 | voseo 2 |
| 38160 | Sembrando semillas de paz | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 38162 | Salud sistémica | content | 2 | voseo 2 |
| 38166 | Ser familia en tiempos de pandemia | content | 2 | voseo 2 |
| 38180 | Una gran oportunidad de cambio | content | 13 | acento 3, forma 2, mayuscula 2, puntuacion 4, tipeo 2 |
| 38263 | Campaña solidaria ¡Todos por los chicos! | content | 8 | forma 7, voseo 1 |
| 38604 | El humor inconsciente | content | 3 | forma 2, mayuscula 1 |
| 38811 | Ecos del Programa Presencia | content | 4 | puntuacion 1, tipeo 1, voseo 2 |
| 38832 | El arte y la ciencia de vivir agradecidos | content | 4 | forma 2, voseo 2 |
| 38843 | Cierre y cosecha de un ciclo transitado | - | 0 |  |
| 38358 | Cosechar nuestras fortalezas | content | 1 | voseo 1 |
| 38884 | ¿Nos vemos este sábado? | content | 1 | voseo 1 |
| 38910 | ¡Gracias! | content | 2 | mayuscula 2 |
| 38921 | ¡Nuevo libro! Confiar plenamente en la Vida | content | 5 | mayuscula 3, voseo 2 |
| 38931 | Una verdadera celebración del amor | content | 4 | forma 4 |
| 38944 | Video del evento Cosechar nuestras fortalezas | content | 2 | mayuscula 1, voseo 1 |
| 38964 | El regalo del silencio | content | 5 | forma 4, mayuscula 1 |
| 20170 | Balance del año | content | 4 | acento 2, forma 2 |
| 39081 | Libros de Br. David, ¡ahora en formato e-book! | content | 3 | forma 1, mayuscula 2 |
| 39189 | Angelito (María Elena Walsh) | content | 2 | voseo 2 |
| 39317 | ¡Nuevos libros! | content | 2 | voseo 2 |
| 26779 | Cómo darle sentido al sufrimiento | content | 7 | forma 5, mayuscula 1, puntuacion 1 |
| 54756 | Vientos de renovación | content | 5 | forma 1, mayuscula 1, puntuacion 1, voseo 2 |
| 39631 | Hambre de intimidad | content | 6 | acento 2, forma 4 |
| 39716 | Curso anual 2021: Ser faro | content | 6 | puntuacion 3, tipeo 2, voseo 1 |
| 39709 | "El arte y la ciencia de vivir agradecidos" en formato digital | title+content | 5 | forma 4, mayuscula 1 |
| 16088 | Transparencia y plenitud | content | 6 | forma 4, mayuscula 1, tipeo 1 |
| 39744 | Nuevo libro de Virginia Gawel | content | 3 | forma 3 |
| 39787 | Entrega desinteresada | content | 8 | forma 6, puntuacion 1, tipeo 1 |
| 39763 | "Todos deberíamos ser feministas" | title+content | 8 | acento 1, forma 5, puntuacion 1, tipeo 1 |
| 39796 | Arte y Gratitud | content | 2 | mayuscula 1, voseo 1 |
| 9072 | Luces y sombras | content | 6 | forma 2, tipeo 4 |
| 26628 | Naturaleza | content | 4 | acento 1, forma 2, mayuscula 1 |
| 39864 | "El fin del autoodio" - Presentación en vivo | title+content | 12 | forma 9, voseo 3 |
| 9170 | Ver más profundamente | content | 14 | acento 4, forma 7, puntuacion 1, tipeo 2 |
| 39877 | "Confiar plenamente en la Vida" en formato digital | title+content | 5 | forma 1, mayuscula 4 |
| 39887 | Curso de formación en la psicología sintético-simbólica de Carl Jung | content | 2 | mayuscula 1, voseo 1 |
| 25956 | La sombra, un conducto hacia la luz | content | 7 | forma 3, puntuacion 2, tipeo 2 |
| 9343 | Fidelidad | content | 12 | forma 10, mayuscula 2 |
| 24330 | Pascua, eterno renacer | content | 8 | acento 2, forma 2, tipeo 4 |
| 40145 | ¡Últimos días para inscribirte! | content | 2 | mayuscula 1, voseo 1 |
| 40178 | Nuevo combo de libros digitales | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 40263 | Practicando la gratitud | content | 5 | acento 1, mayuscula 1, tipeo 1, voseo 2 |
| 40278 | Respiración consciente | content | 1 | forma 1 |
| 40309 | ¡Nuevos libros! | content | 4 | acento 1, mayuscula 1, voseo 2 |
| 40315 | En palabras de Br. David... | content | 8 | forma 3, mayuscula 3, voseo 2 |
| 40329 | Día Internacional de la Madre Tierra | content | 4 | acento 1, mayuscula 1, tipeo 2 |
| 40409 | Incertidumbre y gratitud | - | 0 |  |
| 7584 | Echar raíces | content | 7 | acento 1, forma 2, mayuscula 2, puntuacion 1, tipeo 1 |
| 40427 | Occidente: amor propio y… ¿odio propio? | content | 14 | forma 13, mayuscula 1 |
| 40444 | Abrazando el misterio | - | 0 |  |
| 40508 | ¿Conoces el Programa Presencia? | title+content | 6 | mayuscula 1, tipeo 1, voseo 4 |
| 40568 | Confianza plena en la vida | - | 0 |  |
| 17881 | El valor de la experiencia | content | 6 | acento 1, forma 3, puntuacion 1, tipeo 1 |
| 40672 | Consciencia de vida | - | 0 |  |
| 19503 | Destrozada para bien | content | 3 | acento 1, forma 2 |
| 40730 | La persona, humanidad en miniatura | content | 5 | forma 3, mayuscula 1, puntuacion 1 |
| 40761 | ¡Novedad! Audiolibros | content | 3 | acento 1, forma 2 |
| 40806 | Calmando los pensamientos | - | 0 |  |
| 40542 | Serenidad | content | 3 | forma 1, mayuscula 1, voseo 1 |
| 40815 | Misterio | content | 6 | forma 1, mayuscula 3, voseo 2 |
| 40840 | Aliviando el estrés | - | 0 |  |
| 40878 | ¿Es la gratitud el camino hacia un mundo mejor? | content | 10 | forma 2, mayuscula 8 |
| 40922 | Luz de otoño | content | 1 | forma 1 |
| 40941 | Aliados por una nueva educación | content | 3 | mayuscula 1, voseo 2 |
| 40968 | Trascendiendo la mente | - | 0 |  |
| 41028 | Cuidado del alma | content | 5 | forma 1, mayuscula 1, voseo 3 |
| 41045 | Gratitud profunda | - | 0 |  |
| 41052 | ¿Conoces el formato audiolibro? | content+title | 7 | forma 2, voseo 5 |
| 41099 | Lo que debes amar | content | 1 | forma 1 |
| 41150 | Valor que nace de la fe | content | 10 | forma 7, puntuacion 1, tipeo 2 |
| 41161 | Felicidad plena | - | 0 |  |
| 18029 | Nuestros maestros están en todas partes… | content | 5 | acento 2, forma 3 |
| 41258 | Un regalo muy especial | - | 0 |  |
| 18063 | Atrapado con las manos en la masa | content | 9 | acento 1, forma 2, mayuscula 3, puntuacion 1, tipeo 2 |
| 37644 | Atención plena en la respiración | content | 5 | mayuscula 1, puntuacion 1, voseo 3 |
| 41347 | Acoger la debilidad | content | 6 | forma 4, puntuacion 1, tipeo 1 |
| 41354 | Aceptar, fluir y transformar | - | 0 |  |
| 41362 | ¡En vivo! Conversaciones de gratitud | content | 3 | mayuscula 1, puntuacion 1, voseo 1 |
| 41425 | Del sufrimiento al propósito | - | 0 |  |
| 41432 | Cumpleaños de Br. David: ¡Despierta a la vida! | content | 14 | forma 9, mayuscula 4, puntuacion 1 |
| 17021 | La empatía | content | 8 | acento 1, forma 3, mayuscula 1, puntuacion 2, tipeo 1 |
| 41506 | ¡En vivo! Momento de gratitud | content | 3 | mayuscula 1, voseo 2 |
| 41516 | Momento de gratitud | content | 1 | voseo 1 |
| 41525 | Amistad universal | content | 7 | forma 4, mayuscula 3 |
| 41548 | La edad del sentido | content | 4 | mayuscula 1, voseo 3 |
| 41557 | La transformación del aula | content | 2 | forma 2 |
| 41572 | Encontrando la paz | content | 1 | voseo 1 |
| 10940 | Acallar la mente | content | 7 | acento 2, forma 2, mayuscula 2, puntuacion 1 |
| 11972 | Somos tierra que anda | content | 4 | acento 1, forma 3 |
| 41662 | Consciencia del presente | - | 0 |  |
| 17645 | La naturaleza nos restaura | content | 5 | forma 3, mayuscula 1, voseo 1 |
| 18458 | Caligrafía y meditación | content | 8 | forma 5, voseo 3 |
| 41746 | Fluir con la vida | - | 0 |  |
| 41748 | ¡Hoy! Charla abierta y gratuita | content | 3 | mayuscula 1, voseo 2 |
| 10794 | Soltar amarras | content | 1 | acento 1 |
| 41826 | Código rojo | content | 19 | acento 2, forma 11, mayuscula 2, tipeo 4 |
| 41777 | Gratitud y asombro | content | 10 | forma 5, mayuscula 1, puntuacion 3, voseo 1 |
| 41719 | Curso de Formación en Arteterapia y Counseling | content+title | 4 | mayuscula 2, voseo 2 |
| 41844 | Del asombro a la abundancia | - | 0 |  |
| 41863 | ¡Promo! Confiar plenamente en la Vida | content | 10 | forma 1, mayuscula 4, puntuacion 1, voseo 4 |
| 12626 | Palabra y escucha | content | 4 | forma 2, tipeo 2 |
| 41910 | Auto-liberación interior | title+content | 3 | puntuacion 2, tipeo 1 |
| 41891 | De lo invisible a lo visible | content | 4 | mayuscula 2, voseo 2 |
| 41920 | ¡Atención docentes! Promoción especial | content | 9 | forma 5, mayuscula 3, voseo 1 |
| 35645 | El sonido como conducto al silencio | content | 3 | voseo 3 |
| 41986 | Aquietar la mente para combatir el estrés | content | 8 | acento 1, forma 4, mayuscula 2, tipeo 1 |
| 42021 | Encontrando la unidad | - | 0 |  |
| 12692 | Meditación y acción social | content | 7 | acento 1, forma 2, mayuscula 1, puntuacion 2, tipeo 1 |
| 42072 | ¡Próximamente! Conversaciones de gratitud | content | 4 | acento 2, mayuscula 1, voseo 1 |
| 33111 | Práctica para trabajar con plantas medicinales | content | 4 | forma 1, puntuacion 1, voseo 2 |
| 42116 | El camino hacia la integración y armonía | - | 0 |  |
| 42198 | Bailar las emociones | content | 2 | mayuscula 2 |
| 42257 | La gratitud y el sistema inmune | content | 9 | forma 2, mayuscula 3, puntuacion 2, tipeo 1, voseo 1 |
| 42315 | La gratitud hacia uno mismo | - | 0 |  |
| 42349 | Elección | content | 2 | mayuscula 2 |
| 13407 | Nuestro lugar | content | 4 | forma 2, tipeo 2 |
| 42416 | Para encontrar nuestro centro | - | 0 |  |
| 42436 | La gratitud en la familia | content | 2 | voseo 2 |
| 42335 | Trilogía Detenernos-Mirar-Responder en formato digital | content | 4 | forma 2, mayuscula 2 |
| 6122 | El asombro nuestro de cada día | content | 10 | acento 1, forma 5, mayuscula 1, puntuacion 3 |
| 42480 | Acoger lo diferente | content | 9 | forma 6, puntuacion 1, tipeo 2 |
| 42284 | ¡Nuevo libro! Responder | content | 5 | forma 2, mayuscula 2, voseo 1 |
| 42485 | Trascender el miedo | - | 0 |  |
| 42527 | La gratitud hacia uno mismo (con Virginia Gawel) | content | 5 | mayuscula 4, voseo 1 |
| 42554 | Cuatro encuentros, cuatro emociones | content | 2 | mayuscula 1, puntuacion 1 |
| 42611 | La llama de la singularidad | - | 0 |  |
| 14194 | Espacio interior | content | 5 | forma 4, mayuscula 1 |
| 42585 | Para revivir nuestras &#8220;Conversaciones de gratitud&#8221; | title+content | 11 | forma 5, mayuscula 1, puntuacion 3, voseo 2 |
| 42641 | Plena gratitud | content | 8 | forma 2, mayuscula 3, voseo 3 |
| 13978 | Una mirada, un llamado | content | 6 | acento 1, forma 3, puntuacion 1, tipeo 1 |
| 42666 | Encontrando la plenitud | - | 0 |  |
| 19613 | Aferrarse a los duraznos | content | 3 | forma 3 |
| 42708 | Ahora en formato digital | content | 6 | forma 2, mayuscula 3, voseo 1 |
| 42721 | El obstáculo del ego | - | 0 |  |
| 42725 | La educación como un proceso de sanación | content | 13 | acento 2, forma 6, puntuacion 1, tipeo 2, voseo 2 |
| 8497 | Una verdad, muchos caminos | content | 4 | forma 2, mayuscula 2 |
| 14147 | Al borde del camino | content | 5 | forma 4, tipeo 1 |
| 42791 | Esperanza, pasión por lo posible | - | 0 |  |
| 11050 | Autoternura: ¡con autoestima no basta! | content | 3 | forma 2, puntuacion 1 |
| 42800 | Detenernos: el valor de la pausa | content | 1 | voseo 1 |
| 27572 | La perennidad del amor | content | 10 | acento 1, forma 8, tipeo 1 |
| 42852 | Soltar, confiar y avanzar | content | 4 | forma 4 |
| 42891 | Es hora de decir ¡basta! | content | 3 | acento 1, mayuscula 1, voseo 1 |
| 42948 | El baúl de los tesoros de la vida | content | 15 | forma 2, mayuscula 1, tipeo 3, voseo 9 |
| 42969 | Integrando la sombra | content | 1 | forma 1 |
| 42973 | Cuando las emociones nos enferman | content | 7 | forma 2, mayuscula 2, puntuacion 1, voseo 2 |
| 19654 | Lo impermanente y lo eterno | content | 15 | forma 12, tipeo 3 |
| 43015 | El camino del místico | - | 0 |  |
| 43003 | ¡Hoy! Miradas de bienestar | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 43155 | El poder de la mente | content | 1 | mayuscula 1 |
| 14815 | Día de Acción de Gracias | content | 5 | forma 2, mayuscula 1, voseo 2 |
| 43203 | Stop, Look, Go | content | 1 | mayuscula 1 |
| 9151 | El perdón | content | 3 | forma 2, mayuscula 1 |
| 43309 | Para estas Fiestas... ¡elige tu propio combo! | title+content | 8 | puntuacion 1, voseo 7 |
| 43328 | La libertad del Ser | - | 0 |  |
| 43341 | Un año de muchos frutos | content | 3 | voseo 3 |
| 43364 | Cerramos un ciclo... | content | 7 | forma 4, mayuscula 1, voseo 2 |
| 43390 | La acción consciente | content | 2 | acento 1, voseo 1 |
| 43410 | Para regalar en estas Fiestas | content | 7 | mayuscula 4, voseo 3 |
| 43419 | Bendiciones navideñas | content | 3 | forma 2, voseo 1 |
| 43473 | ¡Elevemos los ojos! | content | 3 | forma 1, mayuscula 1, voseo 1 |
| 15356 | &#8220;Felicidades&#8221;, en plural | title+content | 4 | forma 4 |
| 15321 | Despedir para acoger | content | 12 | acento 2, forma 5, mayuscula 3, puntuacion 2 |
| 15474 | Más que propósitos, revelaciones | content | 9 | acento 5, forma 4 |
| 31679 | Profundizar nuestra convivencia con la incertidumbre | content | 5 | forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 43915 | Adiós a Thich Nhat Hanh | content | 6 | acento 1, forma 3, mayuscula 2 |
| 43980 | Flor de loto en un mar de fuego | content | 9 | forma 5, mayuscula 1, puntuacion 1, tipeo 2 |
| 17092 | Al dibujar una sonrisa | content | 8 | acento 1, forma 7 |
| 41284 | ¡Visítanos en Youtube! | title+content | 10 | mayuscula 5, puntuacion 1, voseo 4 |
| 44145 | ¡Bienvenidos a nuestro espacio de práctica! | content | 1 | voseo 1 |
| 44190 | Curso anual: Ser deseo | content | 3 | forma 2, voseo 1 |
| 44201 | Una vela por la paz | content | 3 | puntuacion 1, voseo 2 |
| 44210 | Práctica de Hatha Yoga | content | 7 | acento 2, forma 2, mayuscula 2, voseo 1 |
| 44253 | Hatha Yoga – Segunda parte | content | 8 | acento 1, forma 1, mayuscula 2, tipeo 1, voseo 3 |
| 44261 | El adulto huérfano | content | 3 | forma 3 |
| 44266 | Practicando la gratitud 2022 | content | 3 | forma 2, voseo 1 |
| 44276 | Adiós, verano, adiós | content | 5 | acento 1, forma 4 |
| 44290 | Detenerse. El valor de la pausa | content | 1 | mayuscula 1 |
| 10431 | Meditación en las Naciones Unidas | content | 10 | acento 1, forma 5, mayuscula 3, tipeo 1 |
| 44319 | Hatha Yoga – Tercera parte | content | 5 | forma 2, tipeo 2, voseo 1 |
| 44327 | Mirar. El observador desafectado | - | 0 |  |
| 44361 | Cómo crear nuevas emociones | content | 1 | forma 1 |
| 44365 | Responder. El espacio entre estímulo y respuesta | - | 0 |  |
| 44372 | Hatha Yoga – Cuarta parte | content | 2 | voseo 2 |
| 44397 | El poder del ahora | content | 1 | forma 1 |
| 44408 | El otoño huele a nostalgia | content | 6 | forma 6 |
| 44429 | Albergar al mundo en nuestros corazones | content | 3 | forma 2, voseo 1 |
| 44425 | Bailar con la vida | content | 3 | forma 3 |
| 44453 | Cuando sea humus | content | 1 | forma 1 |
| 44471 | El propósito de vida | - | 0 |  |
| 44478 | La pausa de los viernes | content | 6 | forma 4, tipeo 1, voseo 1 |
| 44506 | Soltando el control | content | 2 | forma 2 |
| 44540 | Para bajar la ansiedad | - | 0 |  |
| 44574 | La fuerza de la calma | - | 0 |  |
| 44618 | El secreto de la felicidad | - | 0 |  |
| 17289 | Nying-Je, el sentimiento esencial | content | 8 | acento 1, forma 2, mayuscula 2, puntuacion 1, tipeo 2 |
| 44649 | El amor a uno mismo | - | 0 |  |
| 44687 | ¿Cuál será tu destino? | content | 1 | forma 1 |
| 44580 | Presencia en la vida cotidiana | content | 6 | puntuacion 2, voseo 4 |
| 44703 | El valor de la empatía | - | 0 |  |
| 44707 | Una sola Tierra | content | 8 | acento 1, forma 5, puntuacion 1, tipeo 1 |
| 44739 | ¡Cupos agotados! Yuimaaru | content | 1 | voseo 1 |
| 44793 | Liberarte de la culpa | content | 1 | voseo 1 |
| 44821 | Confiar y fluir con la vida | content | 3 | forma 2, mayuscula 1 |
| 44863 | Conectar con la abundancia | content | 3 | forma 2, mayuscula 1 |
| 13341 | El cuarto portal | content | 7 | acento 1, forma 4, mayuscula 1, tipeo 1 |
| 44889 | ¡Cupos agotados! | content | 1 | mayuscula 1 |
| 44906 | Ecos del taller Yuimaaru | content | 7 | forma 2, puntuacion 1, tipeo 2, voseo 2 |
| 44808 | ¡Nueva edición! Presencia en la vida cotidiana | content | 4 | mayuscula 1, voseo 3 |
| 44943 | Volver al Ser | content | 3 | forma 1, mayuscula 1, tipeo 1 |
| 44954 | Tu brújula interna | content | 2 | mayuscula 1, voseo 1 |
| 44991 | ¿Qué hace Br. David a sus 96 años? | content | 14 | acento 3, forma 8, mayuscula 2, tipeo 1 |
| 45009 | El amor incondicional | content | 3 | tipeo 1, voseo 2 |
| 45107 | Salir del piloto automático | content | 1 | tipeo 1 |
| 45121 | Pensamientos sobre la amistad | - | 0 |  |
| 45013 | Programa online: Brújula | content | 1 | voseo 1 |
| 45139 | ¡Nuevo taller gratuito! Tu brújula interna | content | 2 | mayuscula 1, voseo 1 |
| 44829 | Programa online: Yuimaaru | - | 0 |  |
| 45325 | El místico y el alquimista | content | 2 | mayuscula 1, voseo 1 |
| 25160 | Oda a la Tierra | content | 2 | forma 2 |
| 45273 | Les proponemos un viaje&#8230; | content | 6 | forma 5, voseo 1 |
| 45248 | Programa Presencia en la vida cotidiana | content | 3 | voseo 3 |
| 45371 | Las puertas del cielo | content | 1 | tipeo 1 |
| 45425 | Intensamente: integrar nuestras partes con amor | content | 4 | forma 3, voseo 1 |
| 45383 | Saludos de Br. David | content | 5 | forma 2, mayuscula 2, voseo 1 |
| 45405 | Gratitud al cuerpo | content | 2 | tipeo 2 |
| 45464 | El valor de uno mismo | content | 1 | tipeo 1 |
| 45468 | ¿Qué hacer con el dolor? | content | 2 | forma 2 |
| 45625 | La mejor versión de ti mismo | content | 1 | tipeo 1 |
| 17995 | Reciprocidad y bondad | content | 11 | acento 2, forma 5, puntuacion 3, voseo 1 |
| 45659 | El corazón como puente | content | 1 | puntuacion 1 |
| 45551 | Ver al otro tal como es | content | 4 | forma 1, mayuscula 1, puntuacion 1, voseo 1 |
| 45690 | El poder de la atención | content | 1 | tipeo 1 |
| 45741 | Transformar lo negativo | content | 1 | tipeo 1 |
| 45761 | Re-crear nuestros vínculos: el amor voluntario | content | 2 | forma 2 |
| 45800 | Retiro presencial - ¡Cupos agotados! | content | 1 | forma 1 |
| 45767 | Primicias | - | 0 |  |
| 45776 | Conectar y soltar | content | 1 | tipeo 1 |
| 45790 | Mis ancestros en mí, yo en mis ancestros | content | 1 | voseo 1 |
| 45866 | Programa Brújula - ¡Nueva edición! | content | 6 | forma 2, tipeo 1, voseo 3 |
| 45860 | Comprender los ciclos de la vida | content | 1 | tipeo 1 |
| 45937 | Y… ¿qué hago con mis reacciones? | - | 0 |  |
| 45907 | Resignificar mi historia | content | 1 | tipeo 1 |
| 45917 | Saludos de Br. David por el Día de la Madre | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 45955 | Libertad interior | content | 1 | tipeo 1 |
| 45927 | La Maga Fiesta | content+title | 7 | forma 2, mayuscula 2, puntuacion 1, voseo 2 |
| 45977 | Práctica de autocompasión | content | 1 | tipeo 1 |
| 46009 | Cambiando los pensamientos negativos | content | 1 | tipeo 1 |
| 46019 | Talento para amar | - | 0 |  |
| 46026 | La ciencia para descubrir tu esencia | content | 2 | forma 2 |
| 45942 | Diálogo sagrado del cuerpo y las emociones | content | 5 | acento 1, forma 1, voseo 3 |
| 46039 | ¡Gracias a la vida! | content | 2 | mayuscula 1, tipeo 1 |
| 46046 | Desplegar la fe y el optimismo | content | 1 | tipeo 1 |
| 45596 | Retiro presencial 2022: Abrirnos al encuentro | content | 9 | forma 2, mayuscula 3, puntuacion 4 |
| 46091 | De la creencia a la experiencia | content | 1 | tipeo 1 |
| 46079 | Para regalar en estas Fiestas | content+title | 7 | forma 2, mayuscula 4, voseo 1 |
| 46111 | Día de Acción de Gracias | content | 4 | forma 4 |
| 46123 | El valor de un regalo | content | 9 | acento 3, forma 2, mayuscula 2, voseo 2 |
| 46157 | Sanar la mirada hacia el otro | content | 3 | forma 2, tipeo 1 |
| 46168 | Gracias para ser esparcidas | content | 7 | acento 1, forma 2, mayuscula 1, puntuacion 2, voseo 1 |
| 46211 | La fuerza del espíritu | content | 1 | tipeo 1 |
| 46218 | La miel de los días | content | 2 | forma 2 |
| 46264 | Celebración de solsticio | content | 5 | forma 2, voseo 3 |
| 46278 | Mensaje de Navidad de Br. David | content | 5 | acento 1, forma 4 |
| 46292 | Calendario 2023 | content | 3 | voseo 3 |

## Dudas de criterio, links rotos y HTML raro (por parte de la lectura, tal como las dejó cada lector)

### Parte 01

# Parte 01 - notas

Orden de aplicación: en 30512 el reemplazo de ‘Un Buen Día’ (comillas simples anidadas) va DESPUÉS de los `todas` y no se pisa con ellos (usa ‘ ’, no “ ”). En 31434 solo hay `todas` para “ (el cierre es una comilla recta, reemplazada explícitamente). Algunos antes llevan el cierre `</em>`/`</h4>` pegado para ser únicos.

## Dudas de criterio (no cambiado)
- 30575 Curso online: Descubre la gratitud: título del curso entre comillas, se pasó "Conversaciones" a minúscula tras los dos puntos (norma). Título de la entrada no se tocó (prefijo "Curso online:").
- 30550 Ser testigos: texto de Hugo Mujica, no se tocó "Juan el bautista" (¿"Bautista"?) ni "al padre" en minúscula.
- 30512 Para tener un Buen Día: se pasó título a "buen día"; el video "Un Buen Día" se dejó con mayúsculas (nombre del video, no hay regla clara). Drop cap: "¿Q" dentro del span de la letra grande (visualmente puede verse raro, alternativa: dejar la Q y revisar a mano). Texto de Br. David: se dejó "Quieres", "Tú" (tuteo de autor). Estructura rara `<h4><blockquote>`.
- 30856 Ser el cambio: se agregó "ser" en "pueden ser las justas" (omisión evidente, confirmar). Título pasado a "prácticas" minúscula.
- 30960 Ampliar la mirada: autor "Jose Chamorro" sin tilde, no se cambió (puede ser su grafía).
- 31652 ¿Qué nos hace humanos?: "Educando a Nuestro Futuro" (evento) y "Homo Empathicus" (título de otra entrada) pasados a norma; confirmar. "Escuela de Postgrado" (nombre propio) y "Nying-Je" no se tocaron.
- 31690 Enfocarnos en el bien común: no se cambió "semanas que avecinan" (¿"se avecinan"?) ni "A pesar que" (¿"a pesar de que"?); traducción de Jill Suttie.
- 16282 Pesimismo, optimismo y esperanza: no se cambió "darlos por perdido" (¿"perdidos"?) ni el tuteo "sorpréndeme" (cita).
- 16158 Cómo vencer nuestros miedos: texto de Br. David con tuteo ("encuentra", "haz", "fíjate") se dejó; "confiar que" no se tocó.
- 31844 Cuarentena en Cuaresma: se bajaron "Cuarentena", "Pandemia", "Cristiana"; no se cambió "como Jesús mezclando" (¿"cómo"?) ni "Sentido" capitalizado (estilo del autor).
- 31895 Juventud: construir relaciones: traducción de Search Institute con tuteo ("márcalo", "pídeles") se dejó. Encabezados "Atención Expresa", "Brindar Apoyo" etc. se dejaron con mayúsculas (marco conceptual del Search Institute).
- 31966 Las tres formas de soledad: "Lic. Virginia Gawel" no se tocó (tratamiento abreviado). Citas de tango y Borges: tuteo y mayúsculas del poema intactos.
- 31892: "Lic." idem.
- 31854 En tiempos de pandemia: poema de Kitty O'Meara, solo se corrigió el apóstrofo.
- 31732 Coronavirus: autodefensa...: no se cambió "sars" (¿SARS?) en minúscula, por ser texto de Leonardo Boff.
- 32034 Danza rítmica e intuitiva: no se tocó el usuario de redes "Clau Dipaq Mamani".

## Sin cambios (reemplazos vacíos)
31720, 31818, 31815, 31810, 31805, 31797, 31799, 31793, 31892.

## Links rotos evidentes
Ninguno detectado (no se verificaron URLs en línea).

## HTML raro
- 30512: `<h4><blockquote>` anidado.
- 31225: `</strong>` suelto dentro del `<blockquote>` (cierra sin abrir).
- 31732 y 31895 y 16158 y 31983 y 31994: `<!--more-->` dentro de párrafos/h5/h2 (no se tocó).
- 31732: `\n` suelto sin `\r` en un párrafo vacío.
- 30575: `[youtuber]` dentro de `<h4>`.

## Verificación
Las unicidades de cada `antes` se verificaron leyendo el crudo a ojo (no hay script contra el contenido). Todos los textos del dueño que usan "haz click" se pasaron a "hacé clic".

### Parte 02

# Notas parte 2 (36 entradas)

## Dudas de criterio (no cambiado)
- 32097 Rezar el Padre Nuestro: título cambiado a «padrenuestro» (RAE). Oración de Pagola con tuteo a Dios se dejó. «“gratis”, es decir» arranca con minúscula tras punto (cita de Apocalipsis): se dejó.
- 32287 Un otoño diferente: «–excursión … desierto-» solo se unificó el guion a raya corta (–) como el resto del texto; no se pasó a raya larga.
- 32295 / 32634: «Tradición Krishnamacharya» (¿tradición?) no se cambió. Email y @yogauno sin tocar.
- 32497: «Camino Evolutivo» (nombre del método) se dejó con mayúsculas.
- 32316: «Simposio de Espiritualidad y Cambio Social» (evento) se dejó. «Fuente» capitalizada se dejó.
- 32342: «muy dentro nuestro» (RAE prefiere «dentro de nosotros») se dejó. En la sección Práctica se aplicó voseo (texto de la Fundación); lo de Tolle (tuteo de autor: «Discúlpame…») se dejó. «El poder del Ahora» → «El poder del ahora» (título de libro).
- 32739: «Nuestro verdadero Ser» y «Ser» en mayúscula (concepto) se dejaron. Traducción de Campbell con tuteo (¿Comprendes…, puedes arriesgar…) se dejó.
- 32755 Día de la Tierra: texto del PNUMA traducido; no se aplicó voseo en «Únete», «Explora», «¿Qué puedes hacer?», «puedes medir» por no ser texto propio de la Fundación (decidir si igual se voseaba). «garantizar de que» (dequeísmo) no se cambió.
- 32786: «infanto-juvenil» (RAE: infantojuvenil) no se cambió por ser compuesto, no prefijo.
- 32963: «Mindfulness» (instructora matriculada de Mindfulness) se dejó.
- 32769: «buscaré tu mirada» (columnista, firma Fabiana Fondevila) se dejó.
- Todas las entradas con footer: «Youtube» (marca, sería YouTube) se dejó; solo se arregló voseo, «clic» y doble espacio.
- 32299: «Instructora de Danza Folclórica y Nativa / de Yoga» pasados a minúscula (disciplinas). Email «dipaoloclaudia@…» difiere del nombre Dipaq en 32951; no se tocó.
- 32535: «segur@», «bienvenid@s» (32433) se dejaron (lenguaje inclusivo).

## Links rotos / sospechosos
- 32278: el texto visible del link de Zoom dice zoom.us/j/617896076 pero el href es zoom.us/j/911019221 (no coinciden). No se cambió.
- 32134: el link de Zoom es el mismo 911019221.

## HTML raro
- 32134: `<h4>` sin cerrar (segundo `<h4>` abre en vez de cerrar `</h4>` tras el primer párrafo).
- 32278, 32425, 32452, 32786, 32690, 32794, 32806, 32442, 32963: `<h4></h4>` vacío.
- 32739: `<h2>` anidado dentro de un div con caption; `</h2><!--more-->` pegados.
- 32097, 32951: ok. 32951 título crudo usa entidad `&#8211;` (sin cambios).
- Sin entradas truncadas.

### Parte 03

# Notas parte 3 (36 entradas)

## Dudas de criterio
- 33173 Malena y punto: la cita «Te presento a la hermana menor...» no estaba cerrada en el original. Propuse cerrarla anidando “Saludá...” dentro y agregando » (único cambio que agrega un signo). Revisar.
- 33488 La tarea imposible: diálogo traducido (“¿qué pasa realmente cuando sueltas?”, “Rendirte”) no se voseó por ser texto de la autora (Lisa Bennett). Faltan comas en «“Siento el impulso de caer de rodillas” le contesté»: no se tocó.
- 33419 Espacio de calma: «Luego compartiremos daremos un espacio para compartir» parece error de redacción (sobra una palabra). No se cambió.
- 33413 Danza rítmica...: título «... &#8211; De la voluntad al sentir» (subtítulo con mayúscula tras guion) no se cambió. Fecha/hora «17:30hs», «11hs» sin espacio, no se tocó.
- 33194 El viaje del héroe: «Viaje del héroe» con mayúscula en el cuerpo, se dejó (concepto, no título citado).
- 33331: el título crudo es Reviviendo "Celebration" (comillas rectas), aunque la lista lo mostraba con « ». Propuesta de título con « ». «Celebration - Br. David in Patagonia» (título en inglés) no se tocó.
- 33038 y 33287 (Chamorro): «Planeta» con mayúscula, «Jose» sin tilde: se dejaron.
- 33193 y 33595: «aun más profundo» correcto sin tilde (= incluso); «sicologías» variante aceptada; «bienvenid@s» se dejó.
- 33247: «hij@/s», «padre/madre» se dejaron. El título del iframe no se tocó.
- Footer de YouTube: «Youtube» se dejó (marca), «click» → «clic» incluido en el voseo.

## Links rotos evidentes
- Ninguno detectado. 33419 y 33435 tienen URLs de YouTube con «&feature=» (en 33419 sin escapar), sin tocar.

## HTML raro / contenido ajeno
- 33559 Digitalito: al final hay un párrafo de SPAM de casinos en inglés («Deposit min £10 ... onlinecasinoslovenija.org»). No se tocó; conviene eliminarlo (decisión del dueño).
- 33194 El viaje del héroe: `<h4>` sin cerrar (`...vivimos?<h4>`).
- 33216 Abrazar los miedos: `<h4>` sin cerrar antes de `<h3>`.
- 33488 La tarea imposible: `<span>` y `<em>` abiertos sin cierre correcto alrededor de la nota (1).
- 33232: `<em>` anidado raro en la línea «Pauta».
- Excerpt vacío en las 36 entradas, no hay reemplazos de excerpt.

### Parte 04

# Notas parte 4 (36 entradas, 37 objetos: 33787 lleva uno extra de título)

## Criterios aplicados en bloque
- Todos los avisos de eventos: «Súmate» → «Sumate», «no encuentras… haz click» → «no encontrás… hacé clic», «Suscríbete… Haz click aquí» → «Suscribite… Hacé clic aquí». También «haciendo click» → «haciendo clic» (no está en las reglas, lo agregué como tipeo por coherencia con «hacé clic»; descartar si no se quiere).
- «Youtube» (Youtube Live, canal de Youtube) NO se cambió a «YouTube» (marca, regla 3).
- Doble espacio de «¡Suscríbete a nuestro canal de Youtube!  » corregido junto con el voseo.

## Dudas por entrada
- 33601 No hay tiempo para apurarse: cita de Richard Bach («Tú también…») y Rumi se dejaron en tuteo. Se corrigió «mi» → «mí» en Rumi (acento).
- 33668 La noche oscura del alma: «si estás procurando… tu mundo interno» es texto de la columnista Virginia Gawel, no se voseó.
- 33716 ¡Nuevos libros!: la cita con comillas anidadas se reemplazó con tres cambios explícitos (sin `todas`) porque el ‘ ’ interno debe pasar a “ ” y un `todas` de “→« lo habría convertido en «.
- 33739 Ashtanga Yoga: «Suarez» (¿Suárez?) no se tocó, es nombre propio. «Yoga» con mayúscula en el cuerpo, no se tocó.
- 33774 Fortalecer el sistema inmune: texto de Tolle en tuteo (no se tocó). «Ekhart» → «Eckhart» (tipeo).
- 33787 Reviviendo «Celebration»: el listado muestra el título con « », pero el crudo trae comillas rectas "Celebration". Se propone cambio de título (objeto aparte, campo title); si el antes no coincide al aplicar, ya estaba corregido. «hno. David» del cuerpo (en el h5) no se cambió a «Br. David» (abreviatura no prevista en la regla 5): decidir.
- 33821 A golpes: «Jose Chamorro» (¿José?) aparece en pie de foto y excerpt; no se cambió.
- 33862 La tibieza que abriga lo pequeño: «nuestra la luz interior» → «nuestra luz interior» (supuse tipeo de «la» sobrante). «vuelen» → «vuelven».
- 33912 Prácticas de sintonía: artículo de Laszlo, tuteo («cuentas», «tu») no se tocó. «Quizás hayas…» ok. Se agregó ¿ a la cita de David Price. Se agregó coma en «y sin embargo, fácilmente». «trans-especie»/«trans-generacional» sin guion. «ex esclavos» NO aplica aquí.
- 33899 Creer para ver: 4 «hermano David» → «Hermano David» (uno por uno). «Faith For Rights» se dejó (nombre propio).
- 33937 Por un mundo libre de racismo: se dejó el tuteo de las citas («Haz a los demás…»). «ex esclavos»/«ex propietarios» en la traducción de King no se tocaron (RAE: exesclavos, pero es traducción). «Gracias a Dios todopoderoso, ¡Por fin…» queda con mayúscula (traducción).
- 34076 ¡Detente, mira, avanza!: título y texto de Br. David en tuteo (imperativo «Detente», «tu acción», poemas), sin cambio. Ojo: es un título de autor; si se quisiera voseo habría que decidir aparte. Corregidos «aún así» → «aun así», «de el» → «de que el», doble espacio, «El hermano David» → «El Hermano David» (en el excerpt/h2).
- 34063 Colaborar con lo inevitable: «las se dan» → «las que se dan». «des-anestesia», «des-velan» (juego de palabras) no se tocaron. Subtítulo «Hacer un Génesis de nuestro Apocalipsis» no se tocó (Génesis/Apocalipsis).
- 33637/33651/33692…: sin otras dudas.

## Links rotos evidentes
- Ninguno evidente. 33637 y 33651 enlazan a reuniones de Zoom ya vencidas (no se tocaron).

## HTML raro (no tocado)
- 33899, 33872, 34092: `</span>` sueltos sin apertura tras los links de Facebook/YouTube.
- 33912: `<span style="color: #000000;"><span ...>` sin cierre en el ítem 3 de las esferas.
- 33937, 33821, otros: `<p>` dentro de `[caption]`, `<h4>` abiertos que cierran tarde (ej. 33601 cierra `</h4>` en el último párrafo). 33784 tiene `<h4>` sin cerrar.
- 33601: bloque duplicado de la cita (blockquote + párrafo idéntico) por diseño.

## Sin cambios
- 33738, 33821, 34000 (reemplazos vacíos).

### Parte 05

# Parte 05: notas

Dudas de criterio (no cambiado):
- Varias (34117, 34148, 34176, 34213, 34249, 34401, 34460, 34695): «haciendo click en este link» (Zoom/YouTube) no se tocó (la regla solo ejemplifica «haz clic»). Posible criterio: «haciendo clic en este enlace». «Youtube» se dejó (marca).
- 34213 y 34447 (Apego y desapego): «Sin embargo… no es tan fácil» lleva puntos suspensivos, no se puso coma. «psicologías de oriente» sin cambio (oriente/Oriente dudoso).
- 34420 (La cuarentena con ojos adolescentes): el cuerpo repite el texto de «El sentido amoroso de las emociones aflictivas» (no corresponde al tema adolescente), y «viviendo los adolescentes al confinamiento» se dejó (¿«el confinamiento»?).
- 34632 (¡Nuevo libro! Mirar): «Hno. David» se dejó (la regla 5 no lo cubre). «Mirar: El segundo paso» pasado a «el» (subtítulo tras dos puntos).
- 34745: «oriente y occidente» sin cambio; «dependiendo tu cable operador» sin cambio. El title del iframe («Creer Para Ver») es atributo, no se tocó.
- 34499: «¿Te has sentido…?» no se cambió.
- 34148/34436: guion corto en «–el ermitaño-» unificado a raya (–…–).
- 34438 y 34632: «hermano David» con `todas: true` (aparece 3 y 2 veces).

Links rotos o inconsistentes:
- 34401 (La biología de la abundancia): el texto del enlace de Zoom (…/85894420395) no coincide con su href (…/88982443620). El texto de YouTube (https://youtu.be/yXlYZfmeaMA) no coincide con su href (https://youtu.be/iF8amE3mJRU, el de «El ermitaño del tarot»). No se cambió.
- 34249 (Soltar para recibir): «ID 831 4980 5369» no corresponde al enlace de Zoom …/83350659628 (copiado de otro evento). No se cambió.

HTML raro (no tocado): `</span>` sobrantes en bloques de Zoom/YouTube; `<em></h5>` en 34168; h4 sin cerrar y saltos `\n` sueltos en 34401, 34418 y 34420.

### Parte 06

# Parte 06: notas

Criterio general: «click» pasó a «clic» junto con el voseo. «Youtube» (marca) no se tocó.

## Dudas de criterio
- 34762 Presentación del Programa Presencia en Educación: no se tocó el «</h4>» suelto sin apertura (HTML). «Embajadora de Paz» en 35092 queda con «Paz» en mayúscula por ser posible título institucional.
- 35014 Pasión por ser: texto de Virginia Gawel (columnista), sin voseo. «se pasa un corredor a otro» (¿«de un corredor a otro»?) y mayúsculas de «Humanidad», «Todo», «Fuego», «Vida» se dejaron (estilo de la autora).
- 35029, 35256 Cuando no encajamos en el mundo: texto de Virginia Gawel, sin cambios más allá de comillas, etc. En 35256 se pasó a minúscula «Conocer» tras los dos puntos del resumen.
- 35092 Ecosistema Aletea: «Lic.» y «Ph.D.» se dejaron. «Profesor» → «profesor» y «Magister» → «magíster».
- 35105 La magia del haiku: «en el sentido que para escribir» (¿«de que»?) está dentro de una cita de Tom Clausen, no se tocó. Poemas sin cambios (tuteo de autores). HTML raro: `<p style="text-align: center";>` anidado dentro de otro `<p>` en el pie de foto, y `</h4> ` con espacio. No se tocó.
- 35166 ¡Nuevos libros!: «postgrado» se dejó (RAE admite ambas). «Tienda online» queda en mayúscula (nombre de la sección).
- 35238 Hacia un cuerpo de agua: se quitó el «que» sobrante en «interno que nos vaya moldeando» (tipeo evidente, revisar si se prefiere dejar). Link de mail sin tocar.
- 35271 Atención plena en la vida cotidiana: «postgrado» se dejó.
- 35338 Células imaginativas: texto de María Pinar Merino Martín (no institucional), por lo que el tuteo («Imagina», «¿Eres una célula imaginativa? Pues conéctate… súmate») se dejó. «de acuerdo a esos valores» (¿«de acuerdo con»?) aparece dos veces, no se tocó.
- 35702 Forjando la armadura: poema traducido de Rudolf Steiner, sin voseo. «lo dejo de hacer» (¿«lo que dejo de hacer»?) se dejó por ser texto traducido. «austríaco» se dejó (válido).
- 35482 Un encuentro con Br. David: «hermano David» → «Hermano David» (4 apariciones, en dos oraciones). Contiene `<h4>` sin cerrar antes de otro bloque (HTML raro).
- 35965 Autonomía emocional: «Escritora, Consultora y Entrenadora de Talentos» pasado a minúscula.

## Entradas sin cambios propios además de lo anterior
- Todas las de tipo evento llevan los mismos cambios de voseo y «clic»; las de reemplazo `[]` no existen en esta parte (las 36 tienen al menos un cambio).

## Links rotos evidentes
- Ninguno detectado a simple vista (no se verificaron las URL).

## HTML raro
- 34762 (`</h4>` suelto), 34965 y varias de evento (`</span></h4>` sin apertura), 35482 (`<h4>` sin cierre), 35105 (`<p>` anidado con atributo mal cerrado). No se tocaron.

### Parte 07

# Parte 07 - notas

Dudas de criterio (no cambiado):
- Casi todas las entradas de eventos (ids 35940, 36023, 36058, 36074, 36116, 36157, 36258, 36316, 36437, 36499, 36526, 36582, 36598): «haciendo click en este link» y «Youtube» se dejaron (click/Youtube no están en las reglas; si el dueño quiere «clic» y «YouTube», se agrega). Solo se cambió «haz click» por «hacé clic».
- 35892 Caminos hacia el BienEstar: título cambiado a «bienestar» por norma de títulos; si BienEstar es marca del ciclo, no aplicar.
- 35920 y 36468: «Jose Chamorro» → «José» (nombre propio, supuesto de tilde faltante; el slug del autor es jose-chamorro, no tocado).
- 36179: citas de Br. David con tuteo («¿Tienes vida... o la vida te tiene a ti?») no se tocaron. «Estamos en inmersos» corregido a «inmersos».
- 36637: «Esto aplica a ti y a mí» (traducción de Br. David) sin voseo.
- 36122: traducción de Krishnamurti, sin voseo.
- 36215, 36116: «el contexto que habitamos no tiene incidencia» (debería ser «tenga»), no se cambió.
- 36316, 36490, 36582: «el autocuidado se considerara una prioridad» (gramática dudosa), no se cambió.
- 36468: «Directamente relacionados con éstos se encuentra la cuestión» (concordancia), solo se sacó la tilde.
- 36058, 36146: «No somos lo suficiente» (probable «lo suficientemente»), no se cambió.
- 36499: «Psicología Transpersonal», «Derechos de los Animales No-Humanos», «Neurociencias Contemplativas» se dejaron con mayúscula (duda de criterio). «bienvenid@s», «convocad@s» sin tocar.
- 36526: «aquella que no vemos» (¿aquellas?), no se cambió.
- 36157/36217: «Alfredo Indaco... dialoga con...» comas dudosas, no se cambió. Cargos «Doctor», «Presidente», «Director de Investigación» pasados a minúscula.
- 11178: «Sentir el Ahora eterno» y «El Ahora que nunca muere», «El ego y nuestro verdadero Ser» (título de otra entrada enlazada): Ahora/Ser como concepto, se dejaron. «los acordes del Duo Seraphim... no está solamente registrada» (concordancia), no se cambió.
- 36051: falta coma antes de «ofrece» tras el link, no se cambió.
- 36289: lista «- Pedir perdón» sin punto, no se cambió.

Links rotos evidentes: ninguno verificado (no se probaron URL). En 35892 el botón «haz click aquí» enlaza a la misma entrada (caminos-hacia-el-bienestar), posible link circular.

HTML raro:
- 35892: `<strong><a>` mal anidado en «haz click aquí.</a></strong>».
- 36023: contenido con `\n` sueltos y `<h4>` sin cerrar; entrada 36143 con `\n` suelto y contenido de excerpt vacío.
- 36058, 36074, 36258, 36499, 36598: `</span>` sobrante.
- Todas las entradas tienen excerpt vacío.

### Parte 08

# Parte 8: dudas y notas

Todas las entradas de CTA de YouTube llevan `antes` con doble espacio final ("Youtube!  "): si el crudo tuviera un NBSP en vez de espacio, no va a coincidir (el crudo mostró espacios comunes).

## Dudas de criterio
- 36948 Cine para el alma: "de forma a través de la plataforma" suena a texto faltante (¿"de forma virtual"?). No se cambió. Se corrigió "Steindl Rast" a "Steindl-Rast" junto con "Hermano David".
- 36801 Ciclo Conversaciones sobre Educación: se bajó "Educación" en título y en el excerpt (nombre del ciclo, norma de títulos). "Programa Presencia en Educación" se dejó (nombre propio). El contenido termina con un `<h4>` sin cerrar (HTML raro). "Podrás" no se tocó (vale para vos).
- 37001 El autocuidado del docente: el capitular dice "C" + "Cada vez" (duplicado); se propone quitar la "C" de "Cada" como en las demás entradas (patrón `L</span></strong>lega`). Texto de Jennings en tuteo ("te propongo", "escribe") se dejó. Solo "Puedes adquirir" (Fundación) pasó a voseo.
- 37109 Diálogos para la convergencia espiritual: "Primer Ciclo:" a "Primer ciclo:" (encabezado). Se corrigieron las rayas de cierre mal puestas ("Astrología-," y "Ermitaño-").
- 37143 Encontrar-te: título pasa a "Narrar" en minúscula tras los dos puntos. "Saca tu taza de té" se dejó (voz de la autora).
- 36922 "no-humanos" a "no humanos". Se dejó "no-rutina" en 37373 y "no-violencia" (título y cuerpo) en 37620, por ser uso de la autora (Gawel), duda.
- 37144: "Libros de referencia" no se tocó (títulos de Br. David ya en norma).
- 37204: "Consultora en Bienestar Consciente" a minúscula completa (cargo); duda si "Bienestar Consciente" es nombre de marca.
- 37373 Genérate momentos / 37620 / 25179 Abraza tus charcos: tuteo de autores (Gawel, Courchesne) y titular "Abraza tus charcos" (traducción) se dejaron.
- 37182 y 1598 (texto de Br. David traducido): sin voseo ("Detente, mira, continúa", "si encuentras"). Solo comillas y tildes.
- 37719 Tiempo de florecer: "Puedes dejarlos aquí" se dejó (voz de la autora, Clau Dipaq).
- 37743: "la forma de abordarlos se ponen en juego" (concordancia) y "Es imprescindible entonces, reconocernos" no se tocaron. "Co-crear la escuela - un desafío..." se dejó (guion).
- 37810: "nuestro próximo Retiro de Gratitud" se dejó (nombre de evento, duda). "Constelador familiar" al inicio de oración se dejó. "psico-oncología" a "psicooncología" (2 veces, la segunda en nombre de maestría).
- 37823: "sanarte a ti mismo" a "sanarte a vos mismo" (2 veces); duda por rareza de la forma.
- 37826: "Médico Máster en Psiconeuroendocrinoinmunología" a minúsculas; "Equipo Pioneros" se dejó.
- 37650: "porqué estamos así" a "por qué"; "aún sigue vigente" correcto.
- 37597: texto biográfico tiene "Quino,​ humorista" con un carácter invisible (U+200B) y frase sin verbo; no se cambió.
- 1598: "creatura" se dejó (admitido por la RAE). "no solo/solo" corregidos; "aun no" a "aún no" (sentido "todavía").

## Links rotos evidentes
Ninguno detectado.

## HTML raro
- 36801: `<h4>` final sin cerrar.
- 37792: soft hyphen (U+00AD) en "esperan­za".
- 37597: carácter U+200B tras "Quino,".
- 37204/37719: iframes sin cambios.
- Excerpt vacío en las 36 entradas (no se propone ninguno).

### Parte 09

# Parte 09: notas

37 objetos (36 entradas; 39709 lleva uno para title y otro para content). Excerpts: todos vacíos. Ninguna entrada truncada.

## Dudas de criterio (no cambiado)
- 37930, 37933, 37936, 37939, 37942, 38156, 38160, 38162, 38166, 39189, 54756: «Youtube» (marca) queda tal cual en el texto del botón. No es voseo ni tilde.
- 37933: «Comunicación positiva y eficaz – Herramientas para...»: «Herramientas» tras la raya queda con mayúscula (subtítulo). Igual en 37936 («Narrar»), 38156 («Cómo»), 38166 («¿Cómo»).
- 37942: guiones cortos como paréntesis («-el diálogo ... pedido-») no se tocaron (no están en las reglas).
- 24066, 38180, 26779, 16088, 20170, 38604, 39631, 38964, 39716: textos de autores/columnistas (Rogers, Clarín, Frankl, Mujica, Menapace, Gawel, Br. David, Fondevila). No se aplicó voseo («¿Y tú?» en 38604, «te sumes» en 39716). Sí se aplicó en el texto de la Fundación (botones, avisos).
- 38604: tras «lenta de pensamiento...)» falta punto final, y «¡yo también lo soy!) El humor» sin punto. No se tocó.
- 38811: «covid 19», «87.2%» (coma decimal) y «hs.» sin tocar. Testimonios de participantes dejados como están (excepto «por que son» → «porque son»): «maravillosaaaaaaaa!!!!!!! Graciasss», «reflexionar!» sin ¡ de apertura, «escuchándolas!!!».
- 38921: «Confiar plenamente en la Vida» (título del libro) conserva «Vida» con mayúscula por ser parte del sentido del texto. «este libro: De algo tan común» (mayúscula tras dos puntos) sin tocar.
- 38931: «Dice el p. Francisco» sin tocar. Título del iframe (MARATÓN ... BROTHER DAVID) es atributo, sin tocar.
- 38964: «Tu hermano David» (firma de la carta) sin tocar. «hermano David» en el copete sí pasó a «Hermano David».
- 38180: «Debemos darnos cuenta que» (dequeísmo/queísmo), «¿Hablaba que la pobreza...» y el guion de apertura de «–cuenta con una sonrisa,» sin cerrar. No se tocaron (no son tilde/puntuación mecánica).
- 39716: «Ser faro - alumbrar el mundo nuevo» (título del curso con guion), «$ 3500 / U$D 45», «compañer@s» sin tocar. «metáfora del yo»/«del Yo» inconsistente, sin tocar.
- 54756: en la tarjeta lateral «Magíster en Psicología Organizacional / Especialista en Ciencia del Bienestar» quedó con mayúsculas (rótulo bajo el nombre); en la biografía sí se pasó a minúscula.
- 16088: «la iglesia en el inicio de la cuaresma» (minúscula) y «través nuestro» sin tocar.
- 39317: se usó `todas: true` para «¿Quieres adquirir el libro?» y «Haz click aquí» (3 apariciones idénticas cada una).
- 24066: «tal como yo lo hago” Nos» se corrigió con punto: queda «hago». Nos» tras convertir la comilla.
- 38003, 38811: «Puedes ...» → «Podés ...». «También te puede interesar» no se cambia (ya es válido en voseo).

## Links rotos evidentes
- Ninguno detectado.

## HTML raro
- 38263: `</a>` suelto sin apertura dentro de `<strong>Cuenta corriente del Banco Macro ...</strong></a>`. No se tocó.
- 38811: bloque `fva-citas` con blockquotes anidados dentro de div, sin problema de lectura.
- 38358, 38884, 38944, 39081, 39709, 54756: columnas `fva-cols` con `<button><a>` (botones con enlace dentro de button). Sin tocar.
- 20170, 24066: `<blockquote>` dentro de `<h4>`. Sin tocar.
- 54756: primer span con `font-size: 2px` y color blanco (texto oculto con copy del taller). Sin tocar.
- 38843: el `<!--more-->` está dentro del `<em>` del h2.

### Parte 10

# Parte 10 - notas (36 entradas leídas completas, sin truncar)

Nota general: `posts-list` devolvió algunos títulos ya con « » (39763, 39864) pero el crudo `edit` los trae con comillas rectas; propuse el cambio sobre el crudo. Los títulos con cambio van en objetos aparte (39763, 39864, 39877, 40508).

## Dudas de criterio (no cambiado)
- 26628 Naturaleza: al final hay un párrafo de spam de casinos online inyectado (`<p>The Best Slots Tournaments Online... natcasinosverige.com`). HTML raro: conviene revisarlo y borrarlo aparte (no lo toqué).
- 39763: traducción de Adichie, no se aplicó voseo ni se tocaron los guiones de diálogo (-¿Sabes...). «Universidad John Hopkins de Portland» (sería Johns Hopkins, Baltimore) y fechas de las novelas parecen erróneas, no son ortografía y no se cambiaron.
- 39787: «su recompensar en amar» y la puntuación en verso (mayúsculas tras coma) parecen del original, no se cambió. Agregué el cierre faltante » tras «entonces...?».
- 9072 Luces y sombras: «no serla hacia los demás», «cada y en toda vida» y la coma faltante tras «desaliento» parecen del original, no se cambió.
- 9170: «Ver a Jesús, es entonces, morir» (comas entre sujeto y verbo) y «compañeros la sociedad» (40730) se dejaron.
- 40178, 40761 y 40815: «Detenernos - El primer paso a la gratitud» / «Mirar - El segundo paso a la gratitud»: título de libro con subtítulo, no se decidió si minúscula tras el guion. En 40815 ya aparece «Detenernos: el primer paso a la gratitud».
- 40278, 40409, 40444, 40568, 40672, 40806, 40840: «Practicando la Gratitud» (nombre del espacio, con mayúscula) se dejó.
- 40263: «Youtube» → «YouTube» y 40508 igual; los apliqué como mayúscula de marca.
- 40329 (texto de la ONU) y 39763/17881/19503/7584/9343/40730/40878 (traducciones): sin voseo. «¡Únete al movimiento...!» queda.
- 25956: «dirigimos la carta» → «dirigir la carta» y 7584: «nos podemos mover» → «nos podamos mover» los propuse como tipeo, revisar si se prefiere no tocar.
- 40878: «Génesis 3,5» para «Descálzate, el suelo que pisas...» sería Éxodo 3,5; no se cambió. «su Santidad el Dalai Lama» se dejó.
- 40542: «Disponible en nuestras tiendas» (singular, podría ser «Disponibles») se dejó.
- 40315 y 40878: «hermano David» → «Hermano David» también dentro de citas (Nouwen y entrevista), por la regla 5.

## Links / shortcodes sospechosos
- 40840: shortcode `[youtuber youtube='...v=-f72t6JGz8sE']` tiene un ID de 12 caracteres (los de YouTube tienen 11): posible link roto. No se cambió.
- 40263: `<a ...>Haz click aquí</strong></a>` tiene un `</strong>` sin abrir.

## HTML raro (no tocado)
- 40178, 40761: `<strong><h3>...</h3></strong>` y en 40761 un `</strong>` huérfano tras un `<h3>`.
- 39796, 40542: `<strong><span>...</strong></span>` mal anidado.
- 26628: `<h4><blockquote>` y el spam citado arriba.

### Parte 11

# Parte 11 - notas

Entradas leídas completas: 36 (ninguna truncada).

## Dudas de criterio (no se cambió)
- 41432 Cumpleaños de Br. David: la práctica guiada («Ponte», «Comienza», «Haz», etc.) parece traducción de contenido de Br. David / Gratefulness.org. No se aplicó voseo. Si el dueño la considera texto de la Fundación, hay que voseizarla. También quedan «Hno. David» (x2) y «Elecciones en Acción» (nombre de simposio) sin tocar.
- 41432 y 41052 / 41525: «Hno. David» no está en la regla 5, queda igual (41052 «Hno. David»).
- 11972 Somos tierra que anda y 41557, 10940, 17021, 17645, 41150, 41347, 18029, 18063: tuteo de autores (Gawel, Jennings, Tolle, Rosenberg, Lang Elliott, Mujica, Kübler-Ross, Br. David) y citas, no se tocó. En 17645 sí se voseó la ficha de autor («Puedes visitar su página web»).
- 41150: «la esperanza que elijamos» (falta «de que») y 18029: «una de los millares de luces» no se cambiaron (originales dudosos).
- 41150 y 41347 la frase «cada uno de nosotros deberíamos» no se tocó.
- Subtítulos tipo «Práctica: Trascendiendo la mente» / «Meditación guiada: Consciencia del presente»: mayúscula tras los dos puntos, se dejó (formato repetido en toda la serie, pendiente decisión del dueño).
- «Lámpara de Sabiduría», «Lámpara de la Luna Llena» (18458), «Medicina del Estrés y Estilo de Vida» (41362, 41506, 41777), «Cabaña para Sentarse en Quietud»: nombres/inscripciones, se dejaron con mayúsculas.
- 18029: «El Ahora que nunca muere» (título de enlace a otra entrada) no se cambió.
- «Youtube» (37644, 41777): marca, no se cambió a «YouTube».
- 41826: quedó una comilla “ sin cierre en «“Ha sido claro durante décadas... aseguró Masson-Delmotte.» (la cita no cierra antes de «aseguró»). El `todas` la deja como « sin cierre. Revisar a mano.
- 41826: «Pero todos también están de acuerdo que», «coinciden que» (dequeísmo/queísmo), «en un 1,1° grados» no se tocaron.
- 10940: «Ésta/éste» → sin tilde aplicado también en texto de Tolle (regla de tildes).
- 41719 y 41748: se bajó a minúscula «curso de formación en arteterapia y counseling» (título de curso, regla 3). Si el dueño lo considera nombre propio, descartar. En 41719 hay además un reemplazo de campo `title`.
- 41052: hay dos objetos (content y title).

## Orden de los reemplazos
- 41525 Amistad universal: el último reemplazo (‘…’ → “…”, comilla interna) debe aplicarse DESPUÉS del `todas` ” → », o el ” nuevo se convertiría en ». Lo mismo si algún aplicador ejecuta los `todas` al final: en ese caso corregir a mano a “humanidad”.
- 17021: dos reemplazos con título de libro («La Comunicación No Violenta») van antes de los `todas`.

## HTML raro
- 41525: el excerpt abre `<h2><em>` y cierra `</em></span></h5>` (etiquetas desparejadas). No se tocó.
- 41432 tiene `<ul>` dentro de `<h4>` y `<br>` sueltos (válido pero raro).

## Links rotos evidentes
- Ninguno detectado (no se verificaron URLs, solo lectura del crudo).

### Parte 12

# Notas parte 12

## Dudas de criterio (no se cambió)
- 41863 Confiar plenamente en la Vida: «Vida» con mayúscula se deja (el texto mismo lo justifica). «Haz clic» y voseo sí cambiados.
- 41920 Atención docentes: «profesora asociada de Educación» queda (disciplina). «Atención Plena» de la cita de Siegel pasó a título normativo.
- 42349 Elección (Br. David, traducción): se dejan tuteo, «Ego», «Ahora», «El Camino del Agua», «Curso del Agua».
- 42257 La gratitud y el sistema inmune: faltan comas antes de «dice» tras comillas de cierre (“…” dice Eisenberger). No se tocó. Se agregó la comilla de apertura faltante en «Entonces creo que…». Tuteo de los ejemplos citados se deja.
- 6122 El asombro nuestro de cada día: «en su poema Mensajera» sin comillas, no se tocó.
- 12692 (Br. David, entrevista): punto dentro de las comillas en «…isla de orden.» y «…vida divina.» no se tocó.
- 12626, 13407, 42480, 13978 (poemas de Hugo Mujica): se dejan minúsculas de verso («por esto lo nuestro», «dios» en «paradoja de dios»), «con la que», etc. En 42480 «una paja en su ojos» queda: no se sabe si es «su ojo» o «sus ojos». Se corrigió «ni siguiera» y «es sí misma».
- 35645: «soundtouch» (minúscula) vs «Soundtouch», marca, se deja.
- 14194 Espacio interior: «le agregamos esa misma cucharadita de agua» probablemente debe decir «de sal» (traducción de Sharon Salzberg). No se tocó.
- 42335: «cotidianeidad» (RAE prefiere «cotidianidad», ambas válidas) se deja.
- 42641, 42708, 42284: encabezados «Detenernos - El primer paso…» con guion espaciado; no se cambió a dos puntos. «Tienda Online» y «combo Plena Gratitud» se dejan (nombres propios del sitio/producto).
- 42585: «Beneficios de la gratitud - Con Gustavo Rodio» (guion y «Con»), no se tocó. Atributos title de iframes (con «Dr  Joaquín» y &quot;) no se tocaron.
- 42198 y 42554 (taller de danza, texto de la instructora): «en relación a», «16hs.» no se tocaron.
- 41863: no se incluyó «cotidiano» ni otros; guiones de rayas corregidos solo donde estaban dobles.

## Entradas con HTML raro
- 42349 Elección: el contenido termina con un shortcode `[caption id="attachment_25872" ...]` sin cerrar, pegado a «verdadera libertad.» (texto visible roto). No se tocó.
- 42708 Ahora en formato digital: `<h4><span>` sin cerrar que envuelve el `<div class="fva-cols">`; `<strong><h3>` en 42641 y 42708 (h3 dentro de strong).
- 41891, 41920, 42335, 42284 y otras con `<button><a>`: no se tocó.

## Links rotos evidentes
- Ninguno detectado en esta parte.

## Otros
- Todos los excerpt de esta parte están vacíos (no hay objetos de excerpt).
- 41910 y 42585 llevan además un objeto de campo `title`.
- Las 36 entradas se leyeron completas, sin truncar. Algunas tienen `modified` de hoy (2026-11-12): 41920, 42335, 42284, 42708 (otra sesión las tocó; se leyó su estado actual).

### Parte 13

# Parte 13: notas (36 entradas leídas completas, ninguna truncada)

## Dudas de criterio (no cambiado)
- 42725 La educación como un proceso de sanación: "se convierten en nuestra parte de nuestra naturaleza" suena a error de redacción, no se tocó. "Youtube" (marca) quedó igual.
- 8497 Una verdad, muchos caminos: "n°5" en la referencia de la revista no se cambió a "n.º 5".
- 11050 Autoternura y 15356 Felicidades: "Psicología del Budismo" / "el Budismo" (texto de la autora) se dejó con mayúscula.
- 15321 Despedir para acoger: la cita “¿Por qué no? (…)…” no tiene comilla de cierre en el crudo. Se abrió con « y se agregó » después de "del ahora" (suposición de dónde termina la cita, revisar). "Jose Chamorro" sin tilde en pie de foto y firma (aquí y en 17092), no se cambió por no estar seguro del nombre.
- 15474 Más que propósitos, revelaciones: artículo traducido de Kristi Nelson, sin voseo (incluye "puedes compartir", "Haz algo", "Si piensas…").
- 14815, 41284, 43341, 44145, 42725: "Youtube" no se cambió a "YouTube".
- 14815 Día de Acción de Gracias: texto de la oración "Tú has desplegado…" es de Br. David, tuteo conservado.
- 19654 Lo impermanente y lo eterno: <em>scaton</em> probablemente sea "eschaton", no se cambió.
- 43364 Cerramos un ciclo: "Brother David" → "Br. David" aplicado aunque está dentro de una cita de Joaquín Grehan. "Practicando la gratitud" / "Practicando la Gratitud" inconsistentes, no se unificó.
- 43309 Fiestas: "Tienda Online" / "Tienda online" inconsistente, no se unificó. Título "Fiestas..." tres puntos tal cual en el crudo.
- 42973 Cuando las emociones nos enferman: "Medicina del Estrés y Estilo de Vida" y “La Medicina está cambiando” con mayúsculas, no se tocó.
- 43410 Para regalar: "Confiar plenamente en la Vida" con V mayúscula, deliberado según el texto.
- 43915 Adiós a Thich Nhat Hanh: "no dudes de visitar" (¿"en visitar"?) y "New York" no se cambiaron.
- 42891 Es hora de decir ¡basta!: discurso de la ONU (traducción institucional), sin voseo. "Grupo de Expertos" y "80%"/"45 %" sin tocar, dobles espacios al final de línea sin tocar.
- 43473 ¡Elevemos los ojos!: "Tu hermano David" → "Tu Hermano David" (firma de la carta), revisar.
- 41284 ¡Visítanos en Youtube!: "auto-​transformación" tiene un carácter invisible tras el guion. No se cambió a "autotransformación" (el `antes` no se pudo garantizar).
- 31679: "como y cuando podamos" no se tocó.

## HTML raro
- 19654: falta `</h4>` de cierre en el cuarto bloque ("puede ser lo que el tiempo tiene de cumplido, de destino.").
- 31679: `<h4>` abierto dos veces seguidas con blockquote en medio.
- 42973: `<a ...>Sophia Online.</strong></a>` con etiquetas mal anidadas.
- 43364: `<span>` sin cerrar en el último bloque.
- 43410 y 43419: atributos `style= "color:#000000";` mal formados.
- 15474: `<h4></h4>` vacío.

## Links rotos evidentes
- Ninguno detectado a simple vista (los enlaces no se verificaron en línea).

### Parte 14

# Notas parte 14 (36 entradas, solo lectura)

## Orden de reemplazos
- 10431: los dos reemplazos de comillas simples anidadas (‘Los pobres… Unidas’ → “ ”) van DESPUÉS de los `todas` de “ y ”, a propósito: si se aplicaran antes, los “ nuevos se convertirían en «. Si el aplicador exige `todas` al final, mover esos dos a mano o aplicarlos en un segundo paso.

## Dudas de criterio (no se cambió)
- 44190 Curso anual: Ser deseo: «L@s espero» y «U$D» se dejaron. «Ser deseo - Un año de vitalidad radical» con guion corto, no se tocó.
- 44201 Una vela por la paz: «Enciende una Vela» (nombre de sección) se dejó con mayúsculas.
- 44266, 44290, 44327, 44365, 44397, 44425, 44506, 44540, 44574, 44618, 44649, 44703, 44793, 44821, 44863: «Practicando la Gratitud» (nombre del espacio/ciclo) se dejó con mayúsculas; el título de la entrada lo escribe en minúscula (44266). «Youtube» se dejó.
- 44290 y 44327: «Meditación guiada: Detenerse…» / «Mirar…» se dejó con mayúscula tras los dos puntos porque repite el título de la entrada.
- 44319 Hatha Yoga 3: «nos invito a que observemos» posible error (¿«los invito» / «te invito»?); no se cambió.
- 44478 La pausa de los viernes: «Tú, mi otro yo» es el lema de la comunidad, se dejó el tuteo.
- 44707 Una sola Tierra: texto institucional de la ONU, sin voseo («puedes ayudar»). «Humanidad» con mayúscula y «conllevado a que» no se tocaron.
- 17289 Nying-Je (Dalai Lama, traducción): sin voseo. Se dejó «Me pareció que muy apropiado» (¿falta «era»?), «de alguna medida participar» (¿«en alguna medida»?) y «En relación a esto». El guion de «-y, por extensión…-» se pasó a raya (puntuación).
- 10431 (traducción/discurso): «Hermano David» ya estaba bien en varios lugares. El alt de la imagen dice «El hermano David junto a la Madre Teresa» pero es atributo, no se tocó.
- 44253 y 44210: «Puedes sumarte / elegir / colocarte» pasados a voseo porque es texto dirigido al lector (Claudia).
- 13341 El cuarto portal: «haz que tus palabras atraviesen… pregúntate» es cita de máxima sufí, se dejó el tuteo.
- 44276: la cita de E.B. White usa varias comillas seguidas (“…” “El verano terminó”, … “¿Cuántas…?”); todas pasan a « » por igual.
- 44580: modificada hoy (2026-11-12T19:19:15), tiene HTML propio (fva-cols); revisar que no la esté editando otra sesión antes de aplicar.

## Links rotos / sospechosos
- 44327 Mirar: el primer enlace de «También te puede interesar» (imagen) apunta a `…/detenernos-primer-paso-gratitud/` pero la imagen y el título del bloque son de «Mirar – El segundo paso» (`…/mirar-segundo-paso-gratitud/`). Probable error de enlace, no se cambió.

## HTML raro
- 10431: `<h4><blockquote>…</blockquote>…</h4>` y `<hr>` sin cerrar.
- 17289: dos `<h4>` sin cerrar (antes de «Como tal, nuestra capacidad…» y «También hallamos…»).
- 44210 y 44253: `</span>` suelto en «¡Muchas Gracias!».
- 44580: `<ul><h4>` y `<ul>` con emojis y saltos, aviso «¡Atención!» duplicado (jueves agotado) y el primero menciona «tercera opción… martes» mientras la lista sigue mostrando tres opciones (martes, jueves, sábados).
- 44276: la frase del blockquote se repite igual en el párrafo siguiente (probable cita destacada).

## Sin cambios
44327, 44365, 44471, 44540, 44574, 44618, 44649, 44703 (excerpts de todas las entradas vacíos).

### Parte 15

# Notas parte 15

Entradas sin cambios: 45121, 44829, 45767, 45937 (reemplazos vacíos). Ninguna con excerpt, ningún título cambiado.

## Dudas de criterio (no cambiado)
- 44889 ¡Cupos agotados!: «de jueves 7 de julio» (falta «del») no se tocó.
- 44906 Ecos del taller Yuimaaru: testimonios de participantes sin ¡ de apertura («felicitaciones!!!!», «Gracias, súper interesante!», «Me encantó el ejercicio!», «Gracias a todos!!!», «Lindísima ... experiencia!!») se dejaron por ser citas textuales. «Jueves 7 de julio – de 19 a 21 hs.» queda con mayúscula (encabezado). «unx/Muchxs» se dejó.
- 44991 ¿Qué hace Br. David...?: texto traducido de Br. David, se dejó «resulte seguramente», «cerca nuestro», «de acuerdo a». Se corrigió «servir inspiración» → «servir de inspiración» (omisión evidente, revisar si se prefiere no tocar).
- 25160 Oda a la Tierra: poema de Virginia Gawel, posible «sorbrerte» (¿sorberte?) no se tocó.
- 45325 El místico y el alquimista: «Martes a las 19 / Miércoles a las 10» con mayúsculas en lista de horarios y «Ser deseo – Un año» se dejaron. Se cambió «Ser Deseo» → «Ser deseo» (nombre de curso).
- 45121 Pensamientos sobre la amistad: citas de autores con tuteo/imperativo («Guarda», «repréndelo», «búscale») se dejaron; «Leonardo Da Vinci» (¿da Vinci?) no se tocó.
- 45383 Saludos de Br. David: carta de Br. David; «Covid 19», «e-mail» se dejaron. 
- 45625 La mejor versión de ti mismo: título de meditación con «ti mismo» (no voseo) se dejó.
- 17995 Reciprocidad y bondad: traducción de Amy Wright Glenn, sin voseo en diálogos («No tienes excusa», «Espérame»). Se agregó «!» en «hambre!”» y «.» tras «chica”», coma en «“Gracias”,» (puntuación evidente, revisar). Entidad «Mandamientos paradójicos» en mayúscula inicial se dejó (nombre de texto).
- 45866 Programa Brújula: testimonios, se corrigió «conectarne» → «conectarme» (tipeo evidente).
- 45551: en el h3 «es: La práctica» → «es: la práctica» (título tras dos puntos).
- 45013 / 45866: «Inicia el 2 de agosto» no se tocó.

## HTML raro / links
- 44954 y 45139: `</h4>` duplicado tras la lista (`</ul></h4>\r\n</h4>`).
- 45425: `<h4><ul>…</ul><h4>` mal anidado.
- 17995: itálicas desbalanceadas en la bio de Amy (`</em>doula<em>` y un `</em>` extra).
- 44808/45248/45013 etc.: `<ul>` dentro de `<h4>` con emojis como entidades; no tocado.
- Sin links rotos evidentes detectados.
- Comillas rectas dentro de atributos (iframe title con &quot;) no se tocaron.
- Los títulos del listado vienen con entidades (&#8230;, &#8211;); posts-get devolvió «...» y «-». En el JSON de 45273 se usó el título del listado.

### Parte 16

# Notas parte 16 (23 entradas)

## Avisos importantes
- 46157 Sanar la mirada hacia el otro: hay un link ajeno, probablemente spam/inyectado, dentro del h4 final: `<a href="https://kmsauto.tech/">descargar kmsauto</a>`. No se tocó; conviene revisar y sacarlo. (modified 2025-08-04)
- 45596 Retiro presencial 2022: HTML raro. `<ul>` sin `<li>` cerrado con `</h4>` suelto, y un `</em>` suelto tras la bio de Virginia Gawel. No se tocó.
- 46079 Para regalar en estas Fiestas: HTML raro (`<strong><h3>`, `</strong>` desbalanceados en "Arte y Gratitud"). No se tocó.

## Dudas de criterio (no cambiado)
- 45927 La Maga Fiesta: se propuso título «La maga fiesta» (nombre de taller, norma del español). Si es nombre propio del evento, descartar el cambio de título.
- 46026 La ciencia para descubrir tu esencia: «La Pausa de los Viernes» es nombre de un ciclo, se dejó. «¡No te lo pierdas!» se dejó (uso rioplatense aceptado).
- 45596: «Lic. en Relaciones Internacionales» se dejó (abreviatura). «Médico Máster en...» (45942, 46026) se dejó.
- 46079 Para regalar en estas Fiestas: «las Diego Ortiz Mugica» falta una palabra (¿«las fotografías de»?). No se inventó. Se cambió «Fiestas» a «fiestas» (título y excerpt); «Navidad» queda.
- 46111 Día de Acción de Gracias: mensaje de Br. David, se dejó tuteo («dices», «tu hijo»). También quedó «poner en práctica: Mostrar...» con mayúscula tras dos puntos.
- 46123 El valor de un regalo: texto de Br. David, se dejó «dentro nuestro» y «cualquiera haya sido». Se corrigieron «Aún»→«Aun» (x2) y «sólo»→«solo». Voseo solo en el bloque de la Fundación.
- 46168 Gracias para ser esparcidas: en los testimonios de participantes no se tocó «Brother David», la falta de ¡ ni «!» sueltos; solo «sensacion»→«sensación». «la huella que dejo en mí» probablemente sea «dejó», no cambiado. «Cómo 160 personas pudimos servirnos» se dejó. «Clau Dipaq Mamaní» (46168) vs «Mamani» (46264): grafía inconsistente, no cambiado.
- 46264 Celebración de solsticio: «amig@s» se dejó. Poema de Tess Taylor (traducción) sin cambios.
- 46278 y 46123: textos de Br. David, sin voseo.
- Atributos de iframes con errores (no tocados): 46091 `title="...Dr Joaquin Grehan."`.
- Entrada sin cambios: 46019 Talento para amar.
