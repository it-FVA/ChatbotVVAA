# Frase del día: revisión de ortografía y tipografía (24/11/2026)

Fuente única: la planilla maestra «Frases del día — MAESTRO (única planilla)» bajada el 24/11 (última modificación 23/11 22:25) y la tabla `frases` de Supabase, que estaba idéntica a la planilla en texto, autor y práctica (0 diferencias en 1.557 filas).

## Resumen

| | Revisadas | Con corrección aplicada | Dudosas (a Observación) | Descartadas (estilo) |
|---|---|---|---|---|
| Validada | 388 | 35 | 9 | 23 |
| Pendiente | 986 | 19 | 8 | 9 |
| Rechazada | 183 | 0 (no se tocan) | 0 | 17 hallazgos solo informativos |

- Modelo: gpt-5.6-sol (el del proyecto), lotes de 25 a 40 filas, tres pasadas con agrupamientos distintos sobre validadas y pendientes (la tercera no agregó nada en validadas y 5 hallazgos menores en pendientes, todos descartados o dudosos: convergió) y una pasada sobre rechazadas. Se revisaron Frase, Autor y Práctica.
- Tokens: 436.805 de entrada y 71.131 de salida. Costo estimado con los precios de config `openai_precios` (US$ 4 / 20 por millón): **US$ 3.17**.
- Chequeo mecánico aparte (regex sobre toda la planilla): sin dobles espacios, sin espacios antes de signos, sin comillas desparejas, sin signos de cierre sin apertura. Lo único: dos autores con la entidad HTML `&#039;` en lugar del apóstrofo (filas 1039 y 1311), corregidos.
- La corrección más esperable era la de la fila 1043 («lo qué miras»), que ya estaba anotada en el HANDOFF del 23/11.
- Criterio: se aplicó solo lo que es falta objetiva (tildes, concordancia, mayúscula en cita directa tras dos puntos, gentilicios en minúscula en el autor, nombres de autores con la grafía documentada, coma entre sujeto y verbo). Todo cambio donde un corrector humano podría discrepar quedó como dudosa; lo que es estilo (coma por punto y coma, comas optativas, `99 %`, signos de exclamación) se descartó y se lista abajo para transparencia.
- La frase de hoy (24/11) y la de mañana (25/11) no están entre las corregidas: no hay que rearmar ninguna pieza.

## Una convención, no una falta: el punto final y las comillas

De las 388 validadas, 133 tienen el punto final dentro de las comillas de cierre (`…vivir.”`) y 28 lo tienen afuera (`…vivir».`). La norma de la RAE pone el punto afuera, pero la planilla tiene la convención contraria en la gran mayoría, y las 133 son citas que ya salieron así. No se cambió ninguna: es una decisión de estilo para Pato y Lizzie (unificar o dejar). Si se decide unificar, es un reemplazo mecánico que se puede hacer en una pasada.

## Correcciones aplicadas (planilla y tabla con el mismo texto)

| Fila | Validada | Campo | Actual | Corregida | Motivo | Dudosa | Nota |
|---|---|---|---|---|---|---|---|
| 9 | Validada | autor | Proverbio Sufi | Proverbio sufí | tilde | no | gentilicio o adjetivo en minúscula |
| 43 | Validada | frase | …nte, compasiva y creativa a la vida, encuentra su regreso a casa en un nivel más… | …nte, compasiva y creativa a la vida encuentra su regreso a casa en un nivel más… | puntuación | no | coma entre sujeto y verbo |
| 68 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 69 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 74 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 75 | Validada | frase | …no vive, sufre o celebra en su vida, hace un aporte a la Vida misma que jamás se… | …no vive, sufre o celebra en su vida hace un aporte a la Vida misma que jamás se… | puntuación | no | coma entre sujeto y verbo |
| 78 | Validada | frase | …cluso si la persona no es amable, aún así podemos amarla, si somos capaces de ve… | …cluso si la persona no es amable, aun así podemos amarla, si somos capaces de ve… | tilde | no | «aun así» va sin tilde |
| 80 | Validada | autor | Proverbio Oriental | Proverbio oriental | mayúscula | no | gentilicio o adjetivo en minúscula |
| 81 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 117 | Validada | autor | Proverbio Árabe | Proverbio árabe | mayúscula | no | gentilicio o adjetivo en minúscula |
| 180 | Validada | frase | …más rápido cuando nos hemos perdido, es un hábito absurdo que tenemos los seres … | …más rápido cuando nos hemos perdido es un hábito absurdo que tenemos los seres … | puntuación | no | coma entre sujeto y verbo |
| 208 | Validada | frase | Caminante no hay camino, se hace camino al andar. | Caminante, no hay camino, se hace camino al andar. | puntuación | no | vocativo: el verso de Machado lleva coma («Caminante, no hay camino») |
| 227 | Validada | frase | … debemos preguntarnos si somos o no, capaces de aprender."… | … debemos preguntarnos si somos o no capaces de aprender."… | puntuación | no | coma entre sujeto y verbo |
| 232 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 233 | Validada | autor | Proverbio Zen | Proverbio zen | mayúscula | no | gentilicio o adjetivo en minúscula |
| 234 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 234 | Validada | frase | …e maduran en la vida (se hacen sabios)."… | …e maduran en la vida (se hacen sabias)."… | errata | no | concordancia: personas → sabias |
| 239 | Validada | autor | Proverbio Persa | Proverbio persa | mayúscula | no | gentilicio o adjetivo en minúscula |
| 258 | Validada | autor | Jorge Iván Carbajal Posada | Jorge Iván Carvajal Posada | autor | no | el médico colombiano es Jorge Carvajal Posada |
| 260 | Validada | frase | …hacer a los demás no es comunicarle nuestra riqueza, sino hacerle descubrir la s… | …hacer a los demás no es comunicarles nuestra riqueza, sino hacerles descubrir la s… | errata | no | concordancia: a los demás → comunicarles / hacerles |
| 271 | Validada | autor | Fridelin Steir | Fridolin Stier | autor | no | el teólogo es Fridolin Stier |
| 272 | Validada | autor | Antoine de Saint-Exupery | Antoine de Saint-Exupéry | autor | no | Saint-Exupéry lleva tilde |
| 280 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 285 | Validada | autor | Dicho Jasídico | Dicho jasídico | mayúscula | no | gentilicio o adjetivo en minúscula |
| 286 | Validada | autor | Proverbio Hebreo | Proverbio hebreo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 289 | Validada | autor | Proverbio Indio | Proverbio indio | mayúscula | no | gentilicio o adjetivo en minúscula |
| 297 | Validada | autor | Haiku Japonés | Haiku japonés | mayúscula | no | gentilicio o adjetivo en minúscula |
| 302 | Validada | autor | Autor Anónimo / Drummond | Autor anónimo / Drummond | mayúscula | no | gentilicio o adjetivo en minúscula |
| 321 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 344 | Validada | frase | …ontrar una oportunidad para hacerlo, es la clave de la felicidad.… | …ontrar una oportunidad para hacerlo es la clave de la felicidad.… | puntuación | no | coma entre sujeto y verbo |
| 346 | Validada | autor | Proverbio Inglés | Proverbio inglés | mayúscula | no | gentilicio o adjetivo en minúscula |
| 396 | Validada | autor | Proverbio Chino | Proverbio chino | mayúscula | no | gentilicio o adjetivo en minúscula |
| 404 | Validada | autor | Proverbio Zen | Proverbio zen | mayúscula | no | gentilicio o adjetivo en minúscula |
| 446 | Validada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | gentilicio o adjetivo en minúscula |
| 555 | Validada | frase | …ue estemos despiertos a esta verdad, será la medida de nuestra gratitud; y la gr… | …ue estemos despiertos a esta verdad será la medida de nuestra gratitud; y la gr… | puntuación | no | coma entre sujeto y verbo |
| 241 | Pendiente | frase | …stá en el tiempo que ellas duran, más sí en la intensidad con que suceden.”… | …stá en el tiempo que ellas duran, mas sí en la intensidad con que suceden.”… | tilde | no | «mas» adversativo va sin tilde |
| 622 | Pendiente | autor | Eugene Ionesco | Eugène Ionesco | autor | no | Eugène Ionesco |
| 893 | Pendiente | frase | Y le dije a mi cuerpo, bajito: «quiero ser tu amigo». Respiró hondo. Y contes… | Y le dije a mi cuerpo, bajito: «Quiero ser tu amigo». Respiró hondo. Y contes… | mayúscula | no | cita directa tras dos puntos empieza con mayúscula |
| 917 | Pendiente | frase | …también ensanchar el círculo de quiénes te importan y de quiénes compartís las a… | …también ensanchar el círculo de quienes te importan y de quienes compartís las a… | tilde | no | «quienes» relativo, sin tilde |
| 965 | Pendiente | frase | …rse con el amanecer. Mejor decir: «ah, bienvenido, viejo amigo. Acá estás otra v… | …rse con el amanecer. Mejor decir: «Ah, bienvenido, viejo amigo. Acá estás otra v… | mayúscula | no | cita directa tras dos puntos empieza con mayúscula |
| 1028 | Pendiente | autor | Vaclav Havel | Václav Havel | autor | no | Václav Havel |
| 1039 | Pendiente | autor | John O&#039;Donohue | John O'Donohue | errata | no | entidad HTML &#039; en vez de apóstrofo |
| 1043 | Pendiente | frase | La cuestión no es lo qué miras, sino qué ves. | La cuestión no es lo que miras, sino qué ves. | tilde | no | «lo que» relativo, sin tilde (fila que ya estaba marcada) |
| 1141 | Pendiente | frase | … caos y la desesperación y decir: «todavía estoy acá».… | … caos y la desesperación y decir: «Todavía estoy acá».… | mayúscula | no | cita directa tras dos puntos empieza con mayúscula |
| 1156 | Pendiente | practica | Ante una circunstancia difícil de este día, hacé una pausa, respirás hondo una vez y sostené con calma la mano de alguien que también la esté atravesando. | Ante una circunstancia difícil de este día, hacé una pausa, respirá hondo una vez y sostené con calma la mano de alguien que también la esté atravesando. | errata | no | voseo: «respirá» (imperativo), no «respirás» |
| 1219 | Pendiente | autor | Antoine de Saint-Exupery | Antoine de Saint-Exupéry | autor | no | Saint-Exupéry lleva tilde |
| 1249 | Pendiente | frase | …conciencia de «qué hermoso es esto», es una oración de aprecio, un momento de gr… | …conciencia de «qué hermoso es esto» es una oración de aprecio, un momento de gr… | puntuación | no | coma entre sujeto y verbo |
| 1296 | Pendiente | autor | Rev. angel Kyodo Williams | Rev. angel Kyodo williams | autor | no | la autora firma «angel Kyodo williams» en minúscula; la Observación de la fila ya lo pedía |
| 1311 | Pendiente | autor | John O&#039;Donohue | John O'Donohue | errata | no | entidad HTML &#039; en vez de apóstrofo |
| 1318 | Pendiente | frase | …. Despiértate cada mañana y dite: «llegué hasta acá desde donde empecé, y estoy … | …. Despiértate cada mañana y dite: «Llegué hasta acá desde donde empecé, y estoy … | mayúscula | no | cita directa tras dos puntos empieza con mayúscula |
| 1409 | Pendiente | autor | Jacques Prevert | Jacques Prévert | autor | no | Jacques Prévert |
| 1474 | Pendiente | frase | …s lo que nos hace humanos. Cuando lo negamos, cuando empujamos la alegría a los … | …s lo que nos hace humanos. Cuando la negamos, cuando empujamos la alegría a los … | errata | no | concordancia: la alegría → «la negamos» |
| 1491 | Pendiente | autor | Vincent Van Gogh | Vincent van Gogh | mayúscula | no | «van Gogh» con minúscula (ya está así en otra fila) |
| 1491 | Pendiente | practica | Elegí a una persona que suele quedarte fuera de tu danza cotidiana e incluíla este día con una llamada para preguntarle cómo está y escuchar su respuesta. | Elegí a una persona que suele quedarte fuera de tu danza cotidiana e incluila este día con una llamada para preguntarle cómo está y escuchar su respuesta. | tilde | no | «incluila» sin tilde (ui es diptongo) |

## Dudosas: quedaron en la columna Observación con el prefijo «Ortografía:», sin aplicar

| Fila | Validada | Campo | Actual | Propuesta | Motivo | Dudosa | Nota |
|---|---|---|---|---|---|---|---|
| 18 | Validada | frase | … simple para un día feliz es ésta: Detente y despierta; mira y está atento a lo … | … simple para un día feliz es ésta: detente y despierta; mira y está atento a lo … | mayúscula | sí | tras los dos puntos («ésta: Detente») iría minúscula; «está atento» es válido |
| 72 | Validada | frase | …conociendo innumerables pequeños tús. Sin embargo, en mi mundo interior experime… | …conociendo innumerables pequeños túes. Sin embargo, en mi mundo interior experime… | errata | sí | plural de «tú» como sustantivo: «túes» según la RAE; es traducción de Steindl-Rast |
| 127 | Validada | autor | Papa Juan XXIII | papa Juan XXIII | mayúscula | sí | la RAE escribe «papa» en minúscula; por respeto suele ir con mayúscula |
| 224 | Validada | autor | Ernesto Sabato | Ernesto Sábato | autor | sí | el autor firmaba «Sabato» sin tilde; en Argentina se escribe de las dos formas |
| 242 | Validada | autor | John Roger | John-Roger | autor | sí | el autor se escribe «John-Roger», con guion |
| 251 | Validada | autor | John Roger | John-Roger | autor | sí | el autor se escribe «John-Roger», con guion |
| 349 | Validada | frase | …nces hazte esta pregunta crucial: ¿me lleva el corazón por esta ruta?”… | …nces hazte esta pregunta crucial: ¿Me lleva el corazón por esta ruta?”… | mayúscula | sí | mayúscula tras los dos puntos en la pregunta («¿Me lleva…?») |
| 374 | Validada | frase | “Quien poco piensa, se equivoca mucho.” | “Quien poco piensa se equivoca mucho.” | puntuación | sí | coma entre sujeto y verbo en un refrán («Quien poco piensa, se equivoca mucho») |
| 438 | Validada | autor | Papa Juan XXIII | papa Juan XXIII | mayúscula | sí | la RAE escribe «papa» en minúscula; por respeto suele ir con mayúscula |
| 620 | Pendiente | autor | L.R. Knost | L. R. Knost | espacio | sí | iniciales con espacio («C. S. Lewis») según la norma; se dejó como estaba |
| 681 | Pendiente | autor | E.B. White | E. B. White | espacio | sí | iniciales con espacio («C. S. Lewis») según la norma; se dejó como estaba |
| 694 | Pendiente | autor | A.J. Muste | A. J. Muste | espacio | sí | iniciales con espacio («C. S. Lewis») según la norma; se dejó como estaba |
| 774 | Pendiente | frase | …pio cerebro, nuestro propio corazón, es nuestro templo; la filosofía es la bonda… | …pio cerebro, nuestro propio corazón es nuestro templo; la filosofía es la bonda… | puntuación | sí | coma antes del verbo que cierra una aposición |
| 958 | Pendiente | autor | M.J. Ryan | M. J. Ryan | espacio | sí | iniciales con espacio («C. S. Lewis») según la norma; se dejó como estaba |
| 1096 | Pendiente | frase | …ue estar marcada por un sentido de Responsabilidad Universal, no solo de nación … | …ue estar marcada por un sentido de responsabilidad universal, no solo de nación … | mayúscula | sí | «Responsabilidad Universal» es un concepto del Dalai Lama; la norma pide minúscula |
| 1168 | Pendiente | autor | C.S. Lewis | C. S. Lewis | espacio | sí | iniciales con espacio («C. S. Lewis») según la norma; se dejó como estaba |
| 1230 | Pendiente | frase | … interminable de llegar a otro lado, es quizás la ofrenda más hermosa que podemo… | … interminable de llegar a otro lado es quizás la ofrenda más hermosa que podemo… | puntuación | sí | coma antes del verbo que cierra una aposición |

## Descartadas: el modelo las propuso y no son falta

| Fila | Validada | Campo | Actual | Propuesta | Motivo | Dudosa | Por qué se descartó |
|---|---|---|---|---|---|---|---|
| 55 | Validada | frase | …hacer del autocuidado una prioridad, y reservar tiempo para las actividades que … | …hacer del autocuidado una prioridad y reservar tiempo para las actividades que … | puntuación | no | estilo o convención de la planilla, no es falta |
| 112 | Validada | autor | Henry Van Dyke | Henry van Dyke | autor | no | «Henry Van Dyke» es la grafía correcta del nombre (estadounidense) |
| 214 | Validada | frase | “El cambio es una puerta que tiene el picaporte únicamente para el lado de adentro.” | “El cambio es una puerta que tiene el picaporte únicamente para el lado de adentro”. | puntuación | no | estilo o convención de la planilla, no es falta |
| 218 | Validada | autor | Henry Van Dyke | Henry van Dyke | autor | no | «Henry Van Dyke» es la grafía correcta del nombre (estadounidense) |
| 228 | Validada | frase | "Si cierras la puerta a todos los errores dejarás afuera la verdad." | "Si cierras la puerta a todos los errores dejarás afuera la verdad". | puntuación | no | estilo o convención de la planilla, no es falta |
| 232 | Validada | frase | "Gozamos poco por lo mucho que tenemos y sufrimos mucho por lo poco que nos falta." | "Gozamos poco por lo mucho que tenemos y sufrimos mucho por lo poco que nos falta". | puntuación | no | estilo o convención de la planilla, no es falta |
| 233 | Validada | frase | "Únicamente los peces muertos van a favor de la corriente." | "Únicamente los peces muertos van a favor de la corriente". | puntuación | no | estilo o convención de la planilla, no es falta |
| 239 | Validada | frase | “La mitad de la alegría reside en hablar de ella.” | “La mitad de la alegría reside en hablar de ella”. | puntuación | no | estilo o convención de la planilla, no es falta |
| 243 | Validada | frase | “La vida es como una leyenda: no importa que sea larga, sino que esté bien narrada.” | “La vida es como una leyenda: no importa que sea larga, sino que esté bien narrada”. | puntuación | no | estilo o convención de la planilla, no es falta |
| 266 | Validada | frase | …o también en saber para qué se vive.”… | …o también en saber para qué se vive”.… | puntuación | no | estilo o convención de la planilla, no es falta |
| 270 | Validada | frase | "No hay milagros para aquel que no sabe asombrarse." | "No hay milagros para aquel que no sabe asombrarse". | puntuación | no | estilo o convención de la planilla, no es falta |
| 271 | Validada | frase | "El que tiene esperanza siempre está unos pasos más adelante de sí mismo." | "El que tiene esperanza siempre está unos pasos más adelante de sí mismo". | puntuación | no | estilo o convención de la planilla, no es falta |
| 276 | Validada | frase | "No puede haber grandes dificultades cuando abunda la buena voluntad." | "No puede haber grandes dificultades cuando abunda la buena voluntad". | puntuación | no | estilo o convención de la planilla, no es falta |
| 287 | Validada | frase | Sé vigilante, defiende tu mente de los pensamientos negativos. | Sé vigilante; defiende tu mente de los pensamientos negativos. | puntuación | no | estilo o convención de la planilla, no es falta |
| 290 | Validada | frase | La verdad se asemeja a Dios, no se revela de inmediato, sino que debe se… | La verdad se asemeja a Dios; no se revela de inmediato, sino que debe se… | puntuación | no | estilo o convención de la planilla, no es falta |
| 309 | Validada | frase | …upados tratando de explicar la vida olvidamos escucharla, aprender de ella y, so… | …upados tratando de explicar la vida, olvidamos escucharla, aprender de ella y, so… | puntuación | no | estilo o convención de la planilla, no es falta |
| 334 | Validada | frase | La gota abre la piedra, no por su fuerza sino por su constancia. | La gota abre la piedra, no por su fuerza, sino por su constancia. | puntuación | no | estilo o convención de la planilla, no es falta |
| 335 | Validada | frase | Ser feliz es una decisión, no nos olvidemos de eso. | Ser feliz es una decisión; no nos olvidemos de eso. | puntuación | no | estilo o convención de la planilla, no es falta |
| 411 | Validada | frase | El ser humano es un ser inacabado, durante su vida nunca es, está siendo. Cons… | El ser humano es un ser inacabado; durante su vida nunca es, está siendo. Cons… | puntuación | no | estilo o convención de la planilla, no es falta |
| 431 | Validada | frase | …Si abandonas tu apego a lo conocido estarás entrando al campo de todas las posib… | …Si abandonas tu apego a lo conocido, estarás entrando al campo de todas las posib… | puntuación | no | estilo o convención de la planilla, no es falta |
| 543 | Validada | frase | …d le otorga alegría a mi vida. Pero, ¿cómo podría alegrarme de cosas que doy por… | …d le otorga alegría a mi vida. Pero ¿cómo podría alegrarme de cosas que doy por… | puntuación | no | estilo o convención de la planilla, no es falta |
| 576 | Validada | frase | La obediencia no es limitación, es escucha amorosa y disposición a responde… | La obediencia no es limitación; es escucha amorosa y disposición a responde… | puntuación | no | estilo o convención de la planilla, no es falta |
| 577 | Validada | frase | …; como el Yo, soy uno con todos... debido a que el Yo no está en el tiempo ni en… | …; como el Yo, soy uno con todos... Debido a que el Yo no está en el tiempo ni en… | mayúscula | no | estilo o convención de la planilla, no es falta |
| 789 | Pendiente | autor | Mateo Askaripour | Matéo Askaripour | autor | no | «Mateo Askaripour» es la grafía del autor |
| 953 | Pendiente | frase | Agradece lo que tienes y está listo para compartirlo cuando llegue el momento. | Agradece lo que tienes y estate listo para compartirlo cuando llegue el momento. | errata | no | «está listo» es imperativo válido |
| 1033 | Pendiente | practica | Sé hoy luz para una persona, no esperes que te la den. | Sé hoy luz para una persona. No esperes que te la den. | puntuación | no | coma por punto: estilo |
| 1077 | Pendiente | frase | Seguí mi pasión y me guio la luz que tenía adentro. Esa luz no me per… | Seguí mi pasión y me guió la luz que tenía adentro. Esa luz no me per… | tilde | no | «guio» va sin tilde desde la Ortografía de 2010 |
| 1120 | Pendiente | autor | Maria Popova | María Popova | autor | no | «Maria Popova» es la grafía de la autora |
| 1414 | Pendiente | autor | Susa Talan | Susan Talan | autor | no | «Susa Talan» es la grafía de la autora |
| 1421 | Pendiente | frase | Qué maravilloso sería que, mientras descubrim… | ¡Qué maravilloso sería que, mientras descubrim… | puntuación | no | signos de exclamación: estilo |
| 1440 | Pendiente | autor | A.A. Milne (via Eeyore) | A.A. Milne (vía Eeyore) | tilde | no | la Observación ya dice publicarla como anónima; el «via» inglés desaparece con eso |
| 1490 | Pendiente | frase | Los humanos compartimos el 99% del mismo ADN. Qué extraordinario que lleve… | Los humanos compartimos el 99 % del mismo ADN. Qué extraordinario que lleve… | espacio | no | «99 %» con espacio es recomendación, no falta |

## Rechazadas: hallazgos solo informativos (no salen, no se tocaron)

| Fila | Validada | Campo | Actual | Propuesta | Motivo | Dudosa | Nota |
|---|---|---|---|---|---|---|---|
| 52 | Rechazada | frase | …io al costado mítico del hombre... As un resultado, hay mucho que se le escapa.… | …io al costado mítico del hombre... Como resultado, hay mucho que se le escapa.… | errata | no | rechazada: no se toca |
| 128 | Rechazada | frase | …de hacer resolvería los problemas mas grandes que hay en el mundo."… | …de hacer resolvería los problemas más grandes que hay en el mundo."… | tilde | no | rechazada: no se toca |
| 162 | Rechazada | autor | Benjamín F. Fiarles | Benjamin F. Fairless | autor | no | rechazada: no se toca |
| 169 | Rechazada | frase | …er es seguir confiando y solo ser mas cuidadoso en quien confías dos veces.… | …er es seguir confiando y solo ser más cuidadoso en quién confías dos veces.… | tilde | no | rechazada: no se toca |
| 235 | Rechazada | frase | "El día que descubrí cuál era mi esencia, todo lo que antes buscaba, vino hacia mí." | "El día que descubrí cuál era mi esencia, todo lo que antes buscaba vino hacia mí." | puntuación | no | rechazada: no se toca |
| 326 | Rechazada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | rechazada: no se toca |
| 340 | Rechazada | frase | La mente que se abre a una nueva idea, jamás volverá a su tamaño original. | La mente que se abre a una nueva idea jamás volverá a su tamaño original. | puntuación | no | rechazada: no se toca |
| 377 | Rechazada | autor | Oración Budista | Oración budista | mayúscula | no | rechazada: no se toca |
| 380 | Rechazada | frase | …do lo que te molesta de otros seres, es solo una proyección de lo que no has res… | …do lo que te molesta de otros seres es solo una proyección de lo que no has res… | puntuación | no | rechazada: no se toca |
| 384 | Rechazada | autor | Parábola Oriental / Fredy Kofman | Parábola oriental / Fredy Kofman | mayúscula | no | rechazada: no se toca |
| 390 | Rechazada | autor | Autor Anónimo | Autor anónimo | mayúscula | no | rechazada: no se toca |
| 390 | Rechazada | frase | "No puedo darte la fórmula del éxito, pero sí la del fracaso: Trata de complacer a todos." | "No puedo darte la fórmula del éxito, pero sí la del fracaso: trata de complacer a todos." | mayúscula | no | rechazada: no se toca |
| 405 | Rechazada | frase | …con los demás y con nosotros mismos, en última instancia determina la calidad de… | …con los demás y con nosotros mismos en última instancia determina la calidad de… | puntuación | no | rechazada: no se toca |
| 437 | Rechazada | autor | Proverbio Ruso | Proverbio ruso | mayúscula | no | rechazada: no se toca |
| 465 | Rechazada | frase | …ás nadar hacia nuevos horizontes sino tienes el valor de perder de vista la cost… | …ás nadar hacia nuevos horizontes si no tienes el valor de perder de vista la cost… | espacio | no | rechazada: no se toca |
| 480 | Rechazada | frase | …an que no son capaces de hacer algo, no lo harán nunca, aunque tengan las aptitu… | …an que no son capaces de hacer algo no lo harán nunca, aunque tengan las aptitu… | puntuación | no | rechazada: no se toca |
| 489 | Rechazada | frase | … sea tan infinito como ese universo, es un milagro que no ceso de agradecer.… | … sea tan infinito como ese universo es un milagro que no ceso de agradecer.… | puntuación | no | rechazada: no se toca |

## Cómo se aplicó

- Planilla: desde el Chrome de Franco (perfil «Vivir Agradecidos»), pegando en A1 el bloque completo de 1.558 filas × 8 columnas con las celdas corregidas (el mismo camino que la carga del 23/11), y verificado bajando el CSV con el conector: solo las celdas previstas distintas.
- Tabla: `actualizar_frase(id, {...})` por id para `texto`, `autor` o `practica`, sin tocar fecha, estado, imagen ni publicacion_id. Después se comparó planilla y tabla: 0 diferencias.
- Scripts de la revisión (fuera del repo, en el scratchpad de la sesión): `revisar.py` (lotes al modelo), `armar.py` (triage), `informe.py` (este informe y el TSV).
