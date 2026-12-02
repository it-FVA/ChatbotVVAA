# Sitio viviragradecidos.org · correcciones de ortografía, tanda 2 del blog (entradas de 2023 y 2024)

*Preparado el 12/11/2026 en solo lectura. Fuente: el contenido crudo de cada entrada leído con el conector WordPress.com (`wpcom-mcp-posts-get`, `context=edit`, sitio 235490878). No se cambió nada en el sitio. Los reemplazos están en `analisis/sitio-ortografia-blog-2-2026-11.json`, con el mismo formato que el de la tanda 1.*

> **Aplicado el 13/11/2026 (05:00)** por REST desde el wp-admin de producción, en 5 lotes con conteo de ocurrencias antes de cada reemplazo. 106 entradas, todas con respuesta 200, ningún `antes` repetido. Resuelto a mano: 55465 (cinco dobles espacios que eran espacios duros) y 8320 (una comilla de cierre huérfana al final de un párrafo, que ya venía así; se quitó). Los cambios de criterio que la sesión marcó como dudas (aun cuando en la carta de Br. David, cargos en minúscula, títulos de talleres y libros a la norma del español, signos de apertura) se aplicaron según las reglas de Franco. Chequeo posterior: en las 106 entradas, « y » quedaron emparejadas y sin “ ” sueltas. Verificado en pantalla: 26174. Los tres links rotos anotados abajo siguen pendientes.

## Hoy

- **109 entradas** publicadas entre 2023-01-01 y 2024-12-31 (lista completa con `wpcom-mcp-posts-list`, 2 páginas), **540 reemplazos** en 106 entradas. Sin reemplazos: 3.
- Por motivo: forma 202, acento 97, voseo 77, mayuscula 74, tipeo 58, puntuacion 32.
- Cada entrada tiene un objeto con `campo` = `content` (aunque sea con lista vacía) y, si corresponde, otro de `title`.
- Las comillas curvas se convierten con reemplazos `"todas": true` sobre “ y ” (al final de cada lista, salvo donde la nota dice otro orden). El resto de los `antes` deben aparecer una sola vez.

## Cómo aplicarlo

- Cada objeto: `id`, `titulo`, `campo`, `modified`, `reemplazos` (`antes`, `despues`, `motivo`, `todas`). Antes de aplicar, comparar `modified` con la actual: muchas entradas se modificaron el 12/11 y conviene releerlas.
- Respetar el orden de cada lista. En 8320 y 8331 los reemplazos de comillas simples ‘ ’ → “ ” van después de los `todas` de “ ”.
- Los cambios de `title` se aplican con el campo `title`; para `content` y `excerpt`, sobre el crudo tal cual (HTML, saltos de línea y entidades).

## Qué no se pudo verificar

- **Unicidad por script: casi ninguna.** El crudo vuelve del conector solo como respuesta de la herramienta, sin pasar por disco. Cada `antes` se verificó **leyendo** (salvo 26174, contado por script). La sesión que aplica tiene que contar ocurrencias contra el contenido actual y saltar (y avisar) cualquier `antes` que no aparezca exactamente una vez.
- Los `todas` de comillas suponen que todas las comillas “ ” restantes de la entrada son de citas o términos y van emparejadas.
- Las comillas del título de 53988 están como caracteres literales; si el sitio las guarda como `&#8220;`, ajustar ese reemplazo.
- Contenido dinámico (listados, formularios, bloques de plugins) no está en el crudo y no se revisó.

## Links rotos encontrados (no se cambió nada)

- **29781** (Cuerpo, mente y espíritu: ¡plenamente vivos!): https://viviragradecidos.org/temas/resignificar-la-espiritualidad/ (tarjeta «Resignificar la espiritualidad») devuelve 404 (curl 12/11/2026). No se cambió.
- **26174** (Palabras clave para una vida plena): https://viviragradecidos.org/temas/cultivar-la-gratitud/ (tarjeta «Cultivar la gratitud») devuelve 404 (curl 12/11/2026). No se cambió. El link /libros/la-gratitud-corazon-de-la-plegaria/ redirige a /libros-del-hermano-david-steindl-rast/..., funciona.
- **53209** (Cómo educamos): El botón Argentina apunta a .../ar/tienda/cursos-y-programas/como-educamos-grabado/ mientras Chile e Internacional usan como-educamos-2; puede ser un slug distinto o un link roto. No se cambió; verificar en la tienda.

## Por entrada

| id | Título | Campo | Reemplazos | Por motivo |
|---|---|---|---|---|
| 59377 | El reino del amor | content | 5 | acento 2, forma 2, tipeo 1 |
| 15325 | ¡Felices Fiestas del Nacimiento! | content+title | 5 | acento 2, forma 2, mayuscula 1 |
| 61125 | La fotografía como camino de aprendizaje con Diego Ortiz Mugica | - | 0 |  |
| 61129 | La Gratitud como camino: el legado de Brother David Steindl-Rast con Lizzie Testa | title | 1 | mayuscula 1 |
| 59082 | “Nos tenemos los unos a los otros” | content+title | 8 | acento 3, forma 5 |
| 58765 | Fe: superar el miedo | content | 7 | acento 2, forma 3, tipeo 1, voseo 1 |
| 57907 | Orientación: nuestro primer paso hacia la plenitud | content | 8 | acento 2, forma 2, tipeo 2, voseo 2 |
| 29781 | Cuerpo, mente y espíritu: ¡plenamente vivos! | content | 38 | forma 35, mayuscula 2, tipeo 1 |
| 8320 | Recuerdos de los últimos días de Thomas Merton | content | 14 | acento 1, forma 11, mayuscula 2 |
| 8331 | Recuerdos de los últimos días de Thomas Merton (continuación) | content | 7 | acento 2, forma 4, tipeo 1 |
| 57788 | Buenas noches: Cómo acompañar al mundo de los sueños | content+title | 10 | forma 2, mayuscula 5, puntuacion 1, voseo 2 |
| 57754 | Interiorización: una tarea para toda la vida | content | 13 | acento 5, forma 4, mayuscula 1, tipeo 1, voseo 2 |
| 57611 | La Noche de la Gratitud | - | 0 |  |
| 45335 | Siempre Tú: la presencia divina en toda relación | content | 16 | acento 6, forma 5, mayuscula 3, voseo 2 |
| 56271 | Gratitud sin condiciones | content | 7 | acento 2, forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 31068 | Sorpresa y gratitud | content | 9 | acento 3, forma 3, mayuscula 2, puntuacion 1 |
| 52755 | ¿Mi riqueza? Ser padre | content | 5 | acento 1, forma 1, mayuscula 1, tipeo 2 |
| 26174 | Palabras clave para una vida plena | content | 51 | acento 32, forma 6, mayuscula 6, puntuacion 6, tipeo 1 |
| 55465 | “Este libro es un verdadero deleite” | content+title | 15 | acento 4, forma 3, mayuscula 1, puntuacion 6, voseo 1 |
| 55388 | El sentido del trabajo | content | 8 | acento 3, forma 2, mayuscula 2, puntuacion 1 |
| 55251 | Embajadores de la Vida | content | 3 | acento 2, mayuscula 1 |
| 55218 | Confiar en el misterio de la vida | content | 1 | acento 1 |
| 55111 | Otoño: conectar con el asombro | content | 4 | forma 3, tipeo 1 |
| 54993 | ¡Basta, por favor! | content | 9 | acento 1, forma 7, mayuscula 1 |
| 54797 | Taller online gratuito: Cultivar la fuerza vital | content | 3 | forma 2, voseo 1 |
| 54193 | Lágrimas cósmicas | content | 3 | forma 2, mayuscula 1 |
| 54185 | Renovar las energías vitales | content | 1 | tipeo 1 |
| 54118 | Entender el sesgo mental | content | 1 | tipeo 1 |
| 54092 | Desplegar la autoestima | content | 1 | tipeo 1 |
| 54067 | Transmutar el dolor | content | 1 | tipeo 1 |
| 54022 | Día de Acción de Gracias | content | 13 | acento 6, forma 6, tipeo 1 |
| 54004 | Fortalecer el poder interior | content | 1 | tipeo 1 |
| 53988 | Ser “psicopateados”: cómo detectarlo | content+title | 3 | forma 1, voseo 2 |
| 54002 | Conectar con la profundidad | content | 1 | tipeo 1 |
| 53958 | Del autoodio a la autoamistad: un camino para recorrer | content | 3 | forma 3 |
| 54003 | Discernir lo urgente de lo importante | content | 1 | tipeo 1 |
| 53823 | El amor que sana al mundo | content | 1 | tipeo 1 |
| 53775 | El coraje de la fe | content | 1 | tipeo 1 |
| 53756 | Defender lo primordial | content | 8 | forma 7, puntuacion 1 |
| 53733 | Fortaleza interior | content | 2 | forma 1, tipeo 1 |
| 53727 | La fuerza de la gratitud | content | 5 | forma 4, tipeo 1 |
| 53689 | ¿Podemos empezar de cero? | content | 8 | forma 4, puntuacion 3, tipeo 1 |
| 53678 | Mis ancestros en mí, yo en mis ancestros | content | 2 | forma 1, voseo 1 |
| 53672 | Ver al otro tal como es | content | 5 | forma 2, mayuscula 2, voseo 1 |
| 53661 | Intensamente | content | 3 | forma 2, voseo 1 |
| 53644 | Diálogo sagrado del cuerpo y las emociones | content | 2 | mayuscula 1, voseo 1 |
| 53628 | El tesoro de la pertenencia | content | 4 | forma 2, puntuacion 1, voseo 1 |
| 53620 | Trascender los límites del yo | content | 2 | tipeo 1, voseo 1 |
| 53607 | Recuerdos del retiro 2023 | content | 5 | forma 3, puntuacion 1, tipeo 1 |
| 53581 | El poder de la integración | content | 2 | tipeo 1, voseo 1 |
| 53525 | La experiencia de ser creador | content | 1 | tipeo 1 |
| 29709 | Como el musguito en la tierra | content | 4 | acento 1, forma 2, tipeo 1 |
| 53513 | Coherencia y armonía | content | 1 | tipeo 1 |
| 53471 | ¡Cumplimos diez años! | content | 6 | forma 3, mayuscula 2, voseo 1 |
| 53447 | S.O.S. Padres en extinción | content | 5 | forma 2, mayuscula 2, voseo 1 |
| 53437 | Salir de la confusión | content | 1 | tipeo 1 |
| 53299 | El valor del perdón | content | 1 | tipeo 1 |
| 53285 | Presencia en la vida cotidiana – ¡Nueva edición! | content | 6 | mayuscula 1, voseo 5 |
| 53252 | Cuando no encajamos en el mundo | content | 8 | forma 2, mayuscula 5, voseo 1 |
| 53248 | La ciencia y el arte de la gratitud | content | 3 | mayuscula 2, voseo 1 |
| 53242 | Volver a ser bosque | content | 8 | acento 1, forma 3, puntuacion 1, tipeo 2, voseo 1 |
| 53239 | Estrés y bienestar | content | 4 | acento 1, forma 1, mayuscula 1, voseo 1 |
| 53376 | Envejecer activo | content | 6 | acento 1, forma 2, mayuscula 2, voseo 1 |
| 53230 | Adolescentes | content | 1 | voseo 1 |
| 53223 | Ser hermanos | content | 6 | forma 3, mayuscula 1, voseo 2 |
| 53209 | Cómo educamos | content | 3 | forma 2, voseo 1 |
| 53141 | ¡Felices 97 años, Br. David! | content | 7 | acento 1, forma 2, mayuscula 3, puntuacion 1 |
| 53155 | Encontrarnos con lo sagrado | content | 1 | tipeo 1 |
| 53652 | Mi trabajo y yo | content | 2 | mayuscula 1, voseo 1 |
| 53080 | Programa Presencia en Educación | content | 5 | mayuscula 1, voseo 4 |
| 53973 | Roles y pactos de pareja | content | 4 | acento 1, forma 2, voseo 1 |
| 53024 | Entretejernos | content | 4 | forma 2, voseo 2 |
| 47889 | La fuerza del Nosotros | content | 12 | forma 7, mayuscula 2, voseo 3 |
| 52975 | Más allá de lo ordinario | content | 2 | forma 1, tipeo 1 |
| 52949 | Abrirse a lo posible | content | 1 | tipeo 1 |
| 54081 | Maitri | content | 3 | mayuscula 1, puntuacion 1, voseo 1 |
| 48667 | El valor de la vida | content | 1 | tipeo 1 |
| 48022 | Estrés y bienestar | content | 8 | acento 4, forma 2, puntuacion 1, voseo 1 |
| 48021 | El cerebro adolescente | content | 4 | acento 1, puntuacion 1, tipeo 1, voseo 1 |
| 48017 | El espíritu de la montaña | content | 1 | tipeo 1 |
| 47983 | Libertad y destino | content | 1 | tipeo 1 |
| 47935 | La fe y el camino | content | 1 | tipeo 1 |
| 47140 | La voz de la consciencia | content | 1 | tipeo 1 |
| 47988 | La ciencia y el arte de la gratitud | content | 4 | mayuscula 3, voseo 1 |
| 47052 | Para calmar los pensamientos | content | 1 | tipeo 1 |
| 47033 | Volver a ser bosque | content | 9 | acento 2, forma 3, mayuscula 1, puntuacion 1, voseo 2 |
| 47004 | El corazón de la bondad | content | 1 | tipeo 1 |
| 46915 | El cofre de los tesoros de la vida | content | 1 | tipeo 1 |
| 46909 | Saludos de Pascua de Br. David | content | 2 | forma 2 |
| 46896 | Despertar del sueño | content | 1 | tipeo 1 |
| 10311 | La fe y el camino | content | 5 | acento 2, forma 2, tipeo 1 |
| 9627 | Encontrar la gratitud en lugares cotidianos | content | 6 | acento 1, forma 4, mayuscula 1 |
| 46781 | Para comprender la mente | content | 1 | tipeo 1 |
| 46757 | Ser hermanos | content | 7 | forma 2, mayuscula 1, voseo 4 |
| 46729 | La fuerza vital del soltar | content | 2 | forma 1, mayuscula 1 |
| 46709 | Taller de constelaciones familiares | content | 5 | forma 1, puntuacion 1, voseo 3 |
| 46677 | Abrirse al cambio | content | 1 | tipeo 1 |
| 46617 | Ser dueño de mi destino | content | 2 | tipeo 2 |
| 16579 | Mujer fenomenal | content | 1 | forma 1 |
| 1646 | Dador de todos los bienes | content | 1 | mayuscula 1 |
| 46579 | Calma, apertura, conexión | content | 7 | acento 1, forma 3, puntuacion 1, voseo 2 |
| 46533 | Programa Presencia en Educación | content | 6 | mayuscula 1, tipeo 1, voseo 4 |
| 46512 | Cómo educamos: una llave para un mundo mejor | content | 7 | forma 2, puntuacion 1, tipeo 2, voseo 2 |
| 46321 | Presencia en la vida cotidiana 2023 | content | 3 | voseo 3 |
| 46504 | Vínculos: Palabras que lastiman | content+title | 2 | mayuscula 1, tipeo 1 |
| 46059 | La sabiduría de los ermitaños | content | 8 | forma 2, mayuscula 5, voseo 1 |
| 45450 | Programa Presencia en Educación | content | 6 | mayuscula 1, tipeo 1, voseo 4 |
| 46342 | Taller de constelaciones familiares | content | 3 | forma 1, puntuacion 1, voseo 1 |
| 46334 | El fin de nuestra infancia | - | 0 |  |

## Dudas (no se cambió nada, a decidir)

- **59377** (El reino del amor): «Padre Nuestro» (dos veces) con mayúscula: la RAE escribe «padrenuestro» en minúscula; no se cambió por ser el nombre de la oración y por el criterio ya usado con el libro «El padrenuestro» (60437). A decidir.
- **59377** (El reino del amor): Diálogo de Br. David y Brigitte con tuteo («usas», «tu reino»): texto de autores, no se cambió. «Dentro una comunidad» se corrigió a «dentro de una comunidad» (omisión evidente) aunque está en texto de Br. David.
- **15325** (¡Felices Fiestas del Nacimiento!): «Fiestas» con mayúscula en el texto («estas Fiestas», «Fiestas del Nuevo Nacimiento»): se bajó solo en el título. Si se quiere uniformar, bajar también en el cuerpo.
- **15325** (¡Felices Fiestas del Nacimiento!): Firma «Tu hermano David» es el cierre de la carta de Br. David; no se pasó a «Hermano David». El guion corto en «–dice San Agustín–» no se cambió.
- **59082** (“Nos tenemos los unos a los otros”): Firma «Hermano David» ya está bien. La palabra «contrapondrá» y «Su respuesta ... vino acompañada con» no se tocaron.
- **58765** (Fe: superar el miedo): Tuteo en el texto de Br. David del libro («¿Confías en la Vida?», «¿Cuál de estas dos actitudes básicas eliges?», «¿Crees...?»): no se cambió por ser texto de autor. «Vida» con mayúscula es concepto de Br. David.
- **57907** (Orientación: nuestro primer paso hacia la plenitud): En el botón del inicio el texto del link está partido: «Puedes adquirirlo a</a>quí» (solo «a» queda dentro del link). Se cambió solo el voseo («Podés») y no el HTML; conviene corregir el HTML a mano en el editor.
- **57754** (Interiorización: una tarea para toda la vida): Mismo botón partido que en 57907 («Puedes adquirirlo a</a>quí»): se cambió solo el voseo. «Sí Mismo», «Gran Tú», «Ahora» con mayúscula son conceptos de Br. David, no se cambiaron.
- **45335** (Siempre Tú: la presencia divina en toda relación): Mismo botón partido («Puedes adquirirlo a</a>quí»): se cambió solo el voseo. Tuteo en el texto de Br. David («El escéptico dentro tuyo», «Puedes observar», «tu imaginación») no se cambió por ser texto de autor.
- **45335** (Siempre Tú: la presencia divina en toda relación): Los subtítulos «La Presencia Divina en nuestra vida» → «La presencia divina en nuestra vida» (se uniformó con «Presencia divina en la amistad y en el amor»). Si «Presencia Divina» es concepto de la casa, revertir.
- **29781** (Cuerpo, mente y espíritu: ¡plenamente vivos!): Tuteo en el texto de Br. David («Piensa en un momento de tu vida», «no puedes prescindir», «a través tuyo») no se cambió por ser texto de autor. «Todos los códigos morales que se ha desarrollado» (concordancia) no se cambió.
- **29781** (Cuerpo, mente y espíritu: ¡plenamente vivos!): El poema de Chuang Tzu (traducción de Merton) mezcla comillas rectas y una curva de cierre; se convirtieron todas a « » con reemplazos específicos, sin usar «todas».
- **8320** (Recuerdos de los últimos días de Thomas Merton): ORDEN: el reemplazo «contemplativo» o «ermitaño» (devuelve “ ” a las comillas anidadas dentro de la cita de Merton) y los de comillas simples ‘ ’ → “ ” van DESPUÉS de los «todas»; su `antes` existe solo una vez que los «todas» ya corrieron (en el crudo original está con “ ”).
- **8320** (Recuerdos de los últimos días de Thomas Merton): Las etiquetas <h3> de los subtítulos están sin cerrar (<h3>...<h3>): HTML, no se tocó. En el epígrafe de la foto, dentro del shortcode [caption], dice «Whithethorn» y en el texto «Whitethorn»: no se tocó por estar dentro del shortcode.
- **8320** (Recuerdos de los últimos días de Thomas Merton): Hay una comilla de cierre ” suelta al final del párrafo «Todo ello implica entender al tiempo...» (sin apertura); se convierte con los «todas» pero conviene revisar. «Zen», «Budismo» con mayúscula en texto de Br. David no se cambiaron.
- **8331** (Recuerdos de los últimos días de Thomas Merton (continuación)): ORDEN: los reemplazos de comillas simples ‘ ’ → “ ” van DESPUÉS de los «todas». «etc, etc» (sin puntos ni punto final tras el cierre de la cita) no se cambió. Subtítulos con <h3> sin cerrar (HTML). «Budismo Zen», «Cristianismo», «Hinduismo» con mayúscula en texto de Br. David y en un subtítulo: no se cambiaron.
- **57788** (Buenas noches: Cómo acompañar al mundo de los sueños): Se bajaron mayúsculas del título del libro («Buenas noches: cómo acompañar al mundo de los sueños»), de los cuatro subtítulos en negrita y del título de la entrada. Confirmar el título oficial del libro en la tienda.
- **57611** (La Noche de la Gratitud): Sin cambios. «Noche de la Gratitud» y «Día de la Gratitud» quedan con mayúscula como nombres del evento. El atributo title del iframe de YouTube dice «La Noche de la Gratitud» (atributo, no se toca).
- **56271** (Gratitud sin condiciones): Tuteo en el texto de Joe Primo («has tenido», «puedes», «te perderás») no se cambió por ser texto de otro autor, traducido. «Hno. David» se dejó (abreviatura).
- **31068** (Sorpresa y gratitud): «debajo mío», «arcoiris» no se cambiaron. «Nazis» pasó a «nazis».
- **52755** (¿Mi riqueza? Ser padre): «Día del padre» en el h2 pasó a «Día del Padre» para igualarlo con el cuerpo. Texto de Kevin Lee, no se cambió nada más.
- **26174** (Palabras clave para una vida plena): Texto de Br. David con tuteo («Si tú eres uno de ellos, puedes en realidad necesitar...», «tu corazón») no se cambió. «creatura», «dentro nuestro», «sicología» no se cambiaron (variantes aceptadas o texto de autor).
- **26174** (Palabras clave para una vida plena): «La pregunta es: A la experiencia de tu corazón» y «El desafío es: Despierta...» quedan con mayúscula tras los dos puntos (texto de Br. David). «Católico» con mayúscula en la definición juega con la mayúscula: se dejó.
- **55465** (“Este libro es un verdadero deleite”): Concordancias en el texto de Nouwen: «conceptos... se volvían... claras» y «el temor, la aprensión y la sospecha nos hace» no se cambiaron. El guion «–y aún de las personas-» tiene dos tipos de guion distintos; solo se corrigió el acento («aun»). Dice «disponible... para Argentina y para Chile» pero hay un solo botón (Argentina).
- **55388** (El sentido del trabajo): «El Canon de Pachelbel» no se cambió (pieza musical). El resto son cambios de acento y de título del libro.
- **55251** (Embajadores de la Vida): «Embajadores de la Vida» (título y h2) y «Vida» con mayúscula: concepto de Br. David / de la Fundación, no se cambió. «Jornada de Planeamiento» se bajó a minúscula en el cuerpo.
- **55218** (Confiar en el misterio de la vida): El h2 dice «carta de Pascuas» y el cuerpo «carta de Pascua»; no se cambió. «Vida» con mayúscula en título y texto: no se cambió.
- **55111** (Otoño: conectar con el asombro): Todos los habitantes de la Tierra -con los matices propios de cada latitud- usa guion corto en lugar de raya (—); no se cambió.
- **55111** (Otoño: conectar con el asombro): «a nosotros, oros»: no se entiende bien (¿«otros»? ¿«oros» como las hojas doradas?); no se cambió, confirmar con la autora.
- **55111** (Otoño: conectar con el asombro): «Cuatro Ojos (Junonia Genoveva Hilaris)»: el nombre científico va «Junonia genoveva hilaris» (epíteto en minúscula) y el nombre común suele ir en minúscula; no se cambió.
- **54993** (¡Basta, por favor!): La invitación final («Si tú también estás preocupado... quieres cooperar... haz clic») es del mensaje de Br. David (firma «De corazón a corazón, Br. David»), por eso se dejó el tuteo. Si se considera texto de la Fundación, pasar a voseo (vos, querés, hacé clic).
- **54193** (Lágrimas cósmicas): «Lágrimas Cósmicas» con mayúsculas (término de Anthony Chavez, en el h2 y en la carta) y «Vida»: parecen conceptos propios, no se cambiaron.
- **54193** (Lágrimas cósmicas): En la carta de Br. David queda «para estas Fiestas» con mayúscula (la RAE pide «fiestas»); solo se bajó la mayúscula en el h2 de la Fundación.
- **54022** (Día de Acción de Gracias): En el texto de Br. David se corrigieron aún cuando → aun cuando y aún las → aun las (sentido «incluso»); si se prefiere no tocar la carta, saltear esos reemplazos.
- **53988** (Ser “psicopateados”: cómo detectarlo): «Youtube» en el botón de suscripción: la marca se escribe «YouTube»; no se cambió por la regla de marcas.
- **53958** (Del autoodio a la autoamistad: un camino para recorrer): Poema y texto de Virginia Gawel con «–según entiendo–» y géneros masculinos: respetado tal cual.
- **53756** (Defender lo primordial): El pie de foto está dentro del shortcode [caption] y mantiene las comillas curvas “Dark elegy” (no se tocó); por eso en esta entrada no se usó «todas» para las comillas y se cambiaron una por una.
- **53756** (Defender lo primordial): «duelamos las vidas»: «duelar» no es verbo de uso estándar (¿«lloramos»?); no se cambió.
- **53756** (Defender lo primordial): Quedan dos espacios finales antes de saltos de línea («... demasiado grande. », «comprender.  ») y un <br> suelto tras el caption; no se tocaron.
- **53727** (La fuerza de la gratitud): «La fuerza del Nosotros»: se dejó «Nosotros» con mayúscula por ser nombre del retiro; con la norma de títulos sería «La fuerza del nosotros». Decidir.
- **53727** (La fuerza de la gratitud): Firma «-Hermano David Steindl-Rast» usa guion corto en vez de raya (—); no se cambió.
- **53689** (¿Podemos empezar de cero?): En la letra de la canción de Jorge Drexler: «estamos tú yo solos en el mundo» (falta «y»: «tú y yo»); no se cambió por ser texto citado.
- **53689** (¿Podemos empezar de cero?): «Roles y Pactos en la Pareja» pasó a «Roles y pactos en la pareja» (norma de títulos); si es el nombre comercial del taller y debe respetarse, saltear ese reemplazo.
- **53689** (¿Podemos empezar de cero?): «Cinturón blanco» (canción de Drexler) no lleva comillas ni cursiva; no se tocó.
- **53678** (Mis ancestros en mí, yo en mis ancestros): Modificada el 12/11/2026 19:16: releer antes de aplicar. El HTML tiene un </span> suelto al final y un <h3> que envuelve el bloque de botones; no se tocó.
- **53678** (Mis ancestros en mí, yo en mis ancestros): El aviso «Este taller se ofreció en vivo el domingo 23 de octubre de 2022» aparece dos veces idéntico (el domingo es correcto); sin cambios.
- **53672** (Ver al otro tal como es): Modificada el 12/11/2026 19:16: releer antes de aplicar. El HTML tiene un </span> suelto al final y un <h3> que envuelve el bloque de botones; no se tocó.
- **53672** (Ver al otro tal como es): Se bajaron «Licenciada» y «Directora» a minúscula (cargos y títulos en la RAE); si en las bios de columnistas se prefiere mantener, saltear.
- **53678** (Mis ancestros en mí, yo en mis ancestros): «psico-oncología» pasó a «psicooncología» (RAE); en la bio de Gustavo Rodio. «Universo» con mayúscula en «En el Universo todo es relación» no se cambió (posible concepto).
- **54185** (Renovar las energías vitales): Las entradas de «Practicando la Gratitud» repiten el título del iframe «Meditación guiada» (correcto); solo el h3 decía «guidada».
- **53661** (Intensamente): Guiones usados como rayas («-en lo personal, y por extensión en lo vincular-»), no cambiados.
- **53644** (Diálogo sagrado del cuerpo y las emociones): «Medicina del Estrés y Estilo de Vida»: si es la disciplina, iría en minúscula salvo nombre de programa; no cambiado.
- **53628** (El tesoro de la pertenencia): «Gran todo» con mayúscula en «ser parte del Gran todo»: posible concepto propio, no cambiado.
- **53607** (Recuerdos del retiro 2023): «Marisol Martin» podría ser «Martín»; «Retiro 2023» con mayúscula (nombre del evento); guiones por rayas («-algo importante para mí-»). No cambiados. El título del evento se pasó a «La fuerza del nosotros» (norma de títulos); confirmar.
- **29709** (Como el musguito en la tierra): «vivir en solero perenne»: «solero» podría ser otra palabra (¿«verano»?); no cambiado.
- **53513** (Coherencia y armonía): «Joaquin» sin tilde dos veces, ambas dentro del atributo title de los iframe; no se tocó por ser atributo.
- **53437** (Salir de la confusión): «Mindfuness» (mindfulness) en el atributo title del primer iframe; no se tocó por ser atributo.
- **53471** (¡Cumplimos diez años!): «la Vida es buena»: «Vida» con mayúscula como concepto; no cambiado. Hay un <h3> cerrado con </h4> en el recuadro de «Visita aquí»; no se tocó.
- **53447** (S.O.S. Padres en extinción): Título del libro con guion «S.O.S. Padres en extinción - ¿Crisis adolescente o adultos en crisis?»: solo se cambiaron las comillas; verificar el título oficial (¿dos puntos en vez de guion?). Hay un </strong> sobrante dentro del link «haz clic aquí».
- **53285** (Presencia en la vida cotidiana – ¡Nueva edición!): El <ul> está dentro de un <h4> y las viñetas son emojis en línea; no se tocó.
- **53252** (Cuando no encajamos en el mundo): «Complejo de Inadecuación Esencial» con mayúsculas (concepto propio); «ese grupo de personas que genere» (¿«generen»?). No cambiados.
- **53239** (Estrés y bienestar): «nuestra plena ser humanidad» parece error de redacción (¿«plena humanidad»?); mezcla de «nuestra tecnología» con «te tensiona y estresa»; no cambiados.
- **53223** (Ser hermanos): «Fundación familias y parejas» (¿«Fundación Familias y Parejas»?): nombre propio, no cambiado.
- **53209** (Cómo educamos): Los links de compra de Chile y resto del mundo terminan en «como-educamos-2» y el de Argentina en «como-educamos-grabado»; ver «links_rotos».
- **53620** (Trascender los límites del yo): «Practicando la Gratitud» con mayúscula: nombre de programa, no cambiado (igual en 53581, 53525, 53513, 53437, 53299).
- **53141** (¡Felices 97 años, Br. David!): «Br David» se pasó a «Br. David»; «hermano David» a «Hermano David» (3 veces, incluida la dedicatoria «querido hermano David»).
- **53155** (Encontrarnos con lo sagrado): Los atributos title de los iframes dicen «Dr. Joaquin Grehan» (sin tilde): están dentro de etiquetas, no se tocaron.
- **46915** (El cofre de los tesoros de la vida): El atributo title del primer iframe dice «Dr.Joaquín» (sin espacio): dentro de etiqueta, no se tocó.
- **53652** (Mi trabajo y yo): «invertimos -consciente o inconscientemente- gran parte» usa guion corto en vez de raya (—); no se cambió. «Magister en Comunicación» (¿«Magíster» o «Máster»?) y «Counselor Psicológico en Desarrollo Personal y Profesional» (cargos con mayúscula) no se cambiaron. Se bajó a minúscula «liderazgo, cultura y equipos de alto rendimiento».
- **53080** (Programa Presencia en Educación): Testimonios de participantes (texto citado) sin tocar: «valorarnos!!!» y «Muchísimas gracias!» sin ¡ de apertura, «me di cuenta que» (de que), «Estoy agradecida de esta posibilidad».
- **53080** (Programa Presencia en Educación): «Cada encuentro tiene una duración de 2 horas impartido» (concordancia: impartidos) no se cambió. Los bloques «Contenido del programa» quedan vacíos. «Para registrarte, haz clic según» aparece dos veces idéntico y se cambia con todas:true.
- **53973** (Roles y pactos de pareja): «Fundación familias y parejas, Buenos Aires» (nombre de institución, ¿Familias y Parejas?) no se cambió.
- **53024** (Entretejernos): Hay un </strong> sobrante al final de la frase «¡te invitamos a replicar esta iniciativa...!»: HTML, no se tocó. «Gratitud en acción» (nombre del área) se dejó.
- **47889** (La fuerza del Nosotros): Título y lema «La fuerza del Nosotros» (y «Retiro presencial» con mayúscula en «El Retiro de 2022» frente a «retiro» en el extracto) no se cambiaron por ser nombre del evento. Hay </em> sobrante tras la bio de Virginia Gawel y un <ul> mal cerrado con </h4>: HTML, no se tocó. Se aplicaron «Co-fundadora» a «Cofundadora», «psico-oncología» a «psicooncología», «Directora» a «directora» y «Medicina del Estrés y Estilo de Vida» a minúsculas (criterio a confirmar).
- **54081** (Maitri): «situaciones que nos pone la vida» (concordancia: ponen) no se cambió.
- **48022** (Estrés y bienestar): «maneras que permanentemente renueva» (renuevan), «pleno ser humanidad» e «infanto juvenil» (¿infantojuvenil?) no se cambiaron. «de aún no haber aprendido» es correcto con tilde.
- **48021** (El cerebro adolescente): «Esta relación particular ... son los que pueden afectar» (concordancia dudosa) no se cambió.
- **47988** (La ciencia y el arte de la gratitud): Se bajaron a minúscula «médico máster», «la gratitud y el bienestar» y «medicina del estrés y estilo de vida»; confirmar si «Gratitud» y «Bienestar» son conceptos de la Fundación.
- **47033** (Volver a ser bosque): «Sobre el final del taller, ... de una manera lúdica e inspirada!» no tenía ¡: se agregó antes de «de una manera». Alternativa: cambiar el cierre por punto.
- **46909** (Saludos de Pascua de Br. David): «la iglesia pronto cayera»: ¿«Iglesia» con mayúscula como institución? No se cambió, es texto de Br. David.
- **10311** (La fe y el camino): «Nadie nos puede decir, “Sí, puedes salir adelante...”»: tuteo dentro de una cita de Br. David, no se cambió.
- **10311** (La fe y el camino): «En lo que único en que podemos apoyarnos» se propone como «En lo único en que podemos apoyarnos» (error evidente en texto traducido de Br. David); confirmar.
- **10311** (La fe y el camino): «y hace a la armonía más interesante»: concordancia (¿«hacen»?), no se cambió.
- **9627** (Encontrar la gratitud en lugares cotidianos): «enfocar nuestra atención a la plenitud» (¿«en»?), no se cambió por ser texto traducido de la autora.
- **46757** (Ser hermanos): «Fundación familias y parejas»: nombre de institución con minúsculas, no se cambió sin verificar la grafía oficial.
- **46757** (Ser hermanos): Entrada modificada el 12/11 (19:18): conviene releerla antes de aplicar.
- **46729** (La fuerza vital del soltar): «el Sol», «la Tierra» y «la Vida» con mayúscula en texto poético de la columnista: no se cambió. «18.24» (hora con punto) tampoco.
- **46709** (Taller de constelaciones familiares): «el flujo de la Vida» en el h2: «Vida» con mayúscula como concepto, no se cambió.
- **16579** (Mujer fenomenal): Poema de Maya Angelou: se dejan «ésa soy yo» (cuatro veces), «por que soy una mujer» (¿«porque»?) y el tuteo («Ahora comprendes», «Cuando me veas») por ser texto de autor.
- **1646** (Dador de todos los bienes): «Texto del video»: oración de Br. David en tuteo a Dios («Tú has desplegado», «Abre nuestros corazones»), no se cambió.
- **46579** (Calma, apertura, conexión): «nos olvidamos que estamos hechos» (¿«de que»?) en el texto de la participante, no se cambió. Entrada modificada el 12/11.
- **46579** (Calma, apertura, conexión): Se agregó «¿» en «si la emoción brotaba... ¿podemos reducirlo...?»: la pregunta empieza con «¿Si las historias...», confirmar que se prefiere así.
- **46533** (Programa Presencia en Educación): El h3 «Contenido del programa» queda sin texto debajo (probablemente un bloque dinámico fuera del crudo). También «2 horas impartido» (¿«impartidos»?). Entrada modificada el 12/11.
- **45450** (Programa Presencia en Educación): Mismo caso que 46533: sección «Contenido del programa» vacía en el crudo y «2 horas impartido». Entrada modificada el 12/11.
- **46321** (Presencia en la vida cotidiana 2023): Entrada modificada el 12/11 (19:14): conviene releerla antes de aplicar.
- **46512** (Cómo educamos: una llave para un mundo mejor): Hay un </strong> sobrante en «hs</strong> (hora Argentina)» y la entrada fue modificada el 12/11 (19:18); no se tocó el HTML.
- **46504** (Vínculos: Palabras que lastiman): El título del iframe de YouTube dice «PALABRAS QUE LASTIMAN» en mayúsculas: es un atributo, no se tocó.
- **46059** (La sabiduría de los ermitaños): «Diálogos para la Convergencia Espiritual» (serie), «Tarot, Cábala, Astrología», «Covid-19» y «Tienda online» quedan con mayúsculas: pueden ser nombres propios; decidir. Entrada modificada el 12/11 (19:18).
- **46059** (La sabiduría de los ermitaños): El título «La sabiduría de los ermitaños» del libro se unificó al de la entrada (h3 con mayúsculas internas); verificar el título oficial del libro.
- **46334** (El fin de nuestra infancia): «más atención a la siguiente etapa ... que el duelo» (¿«que al duelo»?) y «nuestra propia Esencia» con mayúscula: no se cambió.
