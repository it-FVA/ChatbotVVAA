# Sitio viviragradecidos.org · correcciones de ortografía, tanda 4 del blog (entradas de 2013 a 2019)

*Preparado el 13/11/2026 en solo lectura. Fuente: el contenido crudo de cada entrada leído con el conector WordPress.com (`wpcom-mcp-posts-get`, `context=edit`, sitio 235490878). No se cambió nada en el sitio. Los reemplazos están en `analisis/sitio-ortografia-blog-4-2026-11.json`, con el mismo formato que el de las tandas 1 a 3.*

> **Aplicado el 13/11/2026 (08:10)** por REST desde el wp-admin de producción, en una sola pasada de 592 entradas (archivo subido al navegador, como en la tanda 3), con conteo de ocurrencias y fallbacks para títulos con comillas rectas, CRLF y apóstrofos (los `todas` de ‘ ’ no tocan apóstrofos entre letras ni ’44). Las 592 con respuesta 200. Después, dos reintentos para los `antes` que no coincidían: la mayoría eran espacios duros (U+00A0) dentro de la frase o comillas que un `todas` anterior ya había convertido; unos 50 ya estaban bien en el crudo (los lectores vieron dobles espacios que el crudo no tiene) y unos 20 menores quedaron sin aplicar (detalle abajo en «Qué no se pudo verificar»). **Spam sacado:** 16610 (bloque de Photoshop con link a softomaster) y 26573 (link de cuentas de TikTok). Búsqueda posterior en todo el sitio de «casino», «free download», «viagra» y «betting»: 0 resultados. Chequeo de comillas en las 592: una sola con un cierre sin apertura que ya venía así (20902, se quitó el cierre); el resto emparejado y sin “ ” sueltas.

## Hoy

- **606 entradas** publicadas entre 2013-12-01 y 2019-12-31 (listado completo con `wpcom-mcp-posts-list`, 7 páginas de 100), **4106 reemplazos** en 592 entradas. Sin reemplazos: 14.
- Por motivo: forma 1808, mayuscula 656, acento 618, tipeo 514, puntuacion 292, voseo 218.
- El JSON tiene 672 objetos: uno de `content` por entrada (con lista vacía si no hay cambios), 60 de `title` y 6 de `excerpt`.
- Las comillas curvas se convierten con reemplazos `"todas": true` sobre “ y ” (al final de cada lista). Donde hay comillas anidadas, simples o sin cierre se usaron reemplazos uno por uno, o el reemplazo ‘ ’ → “ ” va después de los `todas`.
- Entradas con más cambios: 29054 (45), 2782 (33), 29667 (31), 19007 (29), 27211 (26), 27600 (25), 15559 (23), 5174 (20), 14534 (20), 29164 (20).

## Cómo aplicarlo

- Cada objeto: `id`, `titulo`, `campo`, `modified`, `reemplazos` (`antes`, `despues`, `motivo`, `todas`). Antes de aplicar, comparar `modified` con la actual. Entradas modificadas el 12/11/2026 o después de leídas, para releer: 8288, 8644, 8926, 13105, 14238, 16699, 19310, 20021, 15785, 26091, 26534, 27211, 27450, 28406, 29733, 30655.
- Respetar el orden de cada lista: donde un `despues` ya contiene « » o “ ” (comillas anidadas, citas sin cierre), el orden importa.
- Los `title` se aplican sobre el título crudo (algunos con entidades como `&#8220;`, otros con comillas rectas aunque el listado los muestre con « »); los de `content`, sobre el crudo tal cual (HTML, saltos de línea CRLF y entidades).
- Contar ocurrencias de cada `antes` contra el contenido actual y saltar (avisando) los que no aparezcan exactamente una vez.

## Qué no se pudo verificar

- **Unicidad por script: ninguna.** El crudo vuelve del conector solo como respuesta de la herramienta y no se guarda en disco. Cada `antes` lo contó a ojo el subagente que leyó esa entrada (19 subagentes de lectura, unas 33 entradas cada uno). Solo se comprobó que el JSON cargue, que los 606 ids sean únicos y que ningún `antes` sea igual a su `despues`.
- Los `todas` de comillas suponen que todas las comillas “ ” restantes de la entrada son de citas o términos y van emparejadas, y que vienen como caracteres Unicode y no como entidades.
- Los títulos que el listado muestra con « » pero cuyo crudo trae comillas rectas (por ejemplo 10354, 12772, 18620, 19120, 25437, 25925, 21898, 24600) se propusieron sobre el crudo; si el sitio los guarda distinto, el `antes` no va a coincidir.
- Contenido dinámico y atributos HTML no se revisaron. Ninguna URL se probó.

## Spam encontrado (no se tocó, no está en los reemplazos)

- **16610**: Después del párrafo «Los recién llegados no se detienen...», hay un h3 «Adobe Photoshop CS6 Free Download full version for Windows 7 64 bit» y un párrafo en inglés con link a softomaster.com (Photoshop CS6 for Windows 7 64-bit). Es spam de descargas. No está en los reemplazos; conviene sacar el h3 y el <p> completos.
- **26573**: Link ajeno al tema suelto entre dos párrafos de la Introducción: <a href="https://kulibin-accs.shop/">Tiktok ads accounts</a> (justo después del párrafo que termina en «hora de ir al colegio.»). No incluido en reemplazos.
- Los `<script>` de Google Analytics pegados en 13269, 14587, 29466, 29538, 29667 y 30764 son restos de plantilla, no spam.
- **Artefacto de un reemplazo masivo previo:** en 18589 y 19999 el texto traía «Vivir Agradecidosistra…» (de «administra…»), corregido en los reemplazos. Conviene buscar «Agradecidosistra» en el resto del sitio.

## Links rotos y HTML roto (no se cambió nada)

- **6499**: Raíz del contenido con HTML roto: el párrafo «Queremos darle forma...» no tiene <h4> de apertura pero cierra con </h4> (no se tocó).
- **3280**: Usa el shortcode [youtuber youtube='...'] (plugin propio); no se verificó que renderice.
- **6523**: Link «La música del silencio» apunta a /novedades/la-musica-del-silencio/ (no probado); en 2349 apunta a /libros/la-musica-del-silencio/.
- **2349**: Link a hesiquia.files.wordpress.com/2009/06/peregrino.pdf (externo, no probado).
- **6796**: Enlaces a meditacioncristiana.net (PDF del encuentro y página del padre Laurence Freeman) sin verificar si siguen vivos.
- **6967**: Enlace externo lausinamistica.wordpress.com sin verificar.
- **9384**: El enlace de SoundCloud de la entrevista y el de madmimi en 9050 son externos; no verificados.
- **8438**: Enlace externo a lausinamistica.wordpress.com (blog de la autora), no verificado.
- **9898**: link a /podemos-recuperar-lo-sagrado/ (y 9880 a /podemos-recuperar-lo-sagrado-continuacion/): no verificado si existen
- **10292**: shortcode [quote ...] cierra con </blockquote>: HTML roto, no tocado
- **12327**: Sin links rotos evidentes; es una nota de colectas de 2015 (info de contacto desactualizada, sin tocar).
- **12798**: Links externos (La Nación, HuffPost, Facebook, Change.org) no verificados; el de HuffPost lleva utm_hp_ref.
- **13322**: Hay un </a> suelto justo después del cierre de [/caption] y antes del h2 (HTML roto, no visible). Link de inscripción madmimi.com/s/ddde76 no probado.
- **13852**: El primer <h4> (Para más información) no se cierra; HTML sin cerrar, no tocado.
- **13967**: <strong>Celebration - Brother David in Patagonia</span></strong> con etiquetas mal anidadas; no tocado.
- **13811**: El caption id 21609 apunta a una imagen de 2020/01 con clase wp-image-30265 distinta; no tocado.
- **13269**: Termina con un script de Google Analytics (UA-65599539-1) pegado en el contenido; no es spam, pero es ajeno al texto.
- **15690**: El enlace «Continuar leyendo» apunta a /redescubrir-nuestros-sentidos-2 (sin barra final), mientras la continuación (23743) enlaza de vuelta a /redescubrir-nuestros-sentidos/. No se verificó que el slug -2 corresponda a la entrada 23743.
- **23743**: HTML roto: hay un párrafo que empieza sin etiqueta ("Hay que aprovechar la primavera para redescubrir el gusto...") y termina con un </h4> suelto. No se tocó.
- **14631**: HTML: hay un </em> suelto después de «noviembre.</strong>» y falta espacio entre «noviembre.» y «Para más información». No se tocó.
- **14587**: Contiene un script de Google Analytics incrustado (UA-65599539-1) al final del contenido. No es spam, pero es ajeno al texto. No se tocó.
- **20899**: Un enlace de «También te puede interesar» (Cuidemos nuestra casa) tiene «Laudato Si» sin apóstrofo final («Laudato si’»). Dato de criterio, no se cambió.
- **15857**: En «También te puede interesar...» el link «¡Quítate los zapatos!» (viviragradecidos.org/quitate-los-zapatos/) lleva tuteo en el título de la otra entrada; no se cambió el texto del link.
- **15999**: El HTML del h4 final («Para más información, haz click aquí.») no cierra </h4> ni <em>; no se tocó.
- **16499**: El texto del link «Aún así, gratitud» se corrigió a «Aun así, gratitud»; si la entrada enlazada (aun-asi-gratitud) conserva «Aún así» en su título, conviene unificar.
- **16699**: Entrada modificada el 12/11/2026 (ya sin spam al final); releer antes de aplicar.
- **20916**: HTML roto: hay un </h3> suelto al final del bloque 'Del evangelio de Lucas' (sin <h3> de apertura). No lo toqué.
- **18194**: HTML sin cerrar: el último <h4><strong> no se cierra y el <hr /> queda dentro. No lo toqué.
- **17691**: HTML desparejo: el resumen abre <h2> y cierra </h5>. No lo toqué.
- **18341**: HTML roto: '<h3>¿Qué es?</strong></h3>' tiene un </strong> sin abrir. No lo toqué.
- **18738**: El href de «hacé clic aquí» es https://fundacioncolumbia.org/agenda/premio-columbia-de-investigacian-en-ciencia-y-espiritualidad (probable error «investigacian» en la URL; no se toca, verificar si carga).
- **26345**: Sin links rotos evidentes.
- **26845**: El correo visible «meditación.cristiana.grupos@gmail.com» tiene tilde en la parte local; una dirección de Gmail no admite tildes, probablemente sea «meditacion.cristiana.grupos@gmail.com». No se cambió (no verificado).
- **27211**: El h2 abre con <em> y cierra con </span> (HTML roto); no es un link pero conviene revisarlo.
- **28754**: Sin links rotos evidentes en el lote (las URLs no se probaron).
- **24685**: El bloque 'También te puede interesar' enlaza el título 'Un estudio muestra que la gratitud fortalece el amor' a /empezar-por-uno-mismo/ pero la imagen apunta a /un-estudio-muestra-que-la-gratitud-fortalece-el-amor/ (posible link cruzado).
- **30605**: HTML con </strong> sin apertura en 'Del evangelio de Mateo (11, 2-11)</strong>' (no se toca).

## Dudas de criterio

Resumen de los criterios que se repiten (el detalle por entrada está abajo y en los subagentes):

- Textos de autores, traducciones, poemas y citas (Hugo Mujica, Virginia Gawel, Chamorro, Bergman, Evangelios, traducciones del Hermano David) no se pasaron a voseo; sí se corrigieron tipeos evidentes dentro de ellos.
- «Jose Chamorro» → «José Chamorro» en varias entradas (confirmar el nombre) y «Segio Bergman» → «Sergio Bergman».
- «Educando a Nuestro Futuro» pasó a «Educando a nuestro futuro» en unas entradas y quedó con mayúsculas en otras: unificar según el nombre oficial del encuentro.
- Cargos, disciplinas y nombres comunes a minúscula (don Eduardo, el papa, secretario general, budismo zen, eneagrama): criterio a confirmar. Disciplinas como Psicología o Filosofía quedaron con mayúscula en varios lotes por no estar en las reglas.

- **807**: «¿Que es la Iluminación?» (nombre de la revista What Is Enlightenment?) se cambió a «¿Qué es la iluminación?» (tilde y minúscula); revisar si se prefiere mantener «Iluminación».
- **1060**: El título «¡Quítate los zapatos!» es cita bíblica y título de un texto de Br. David: no se cambió a voseo.
- **1056**: «con la que logrado» (carta citada, mantra es masculino) se propuso «con el que he logrado»: es corrección de sentido, revisar.
- **1667**: «Youtube» (marca) no se cambió a «YouTube».
- **1682**: Título «Entrevista en Claves para un Mundo Mejor» se dejó: es el nombre del programa.
- **2089**: Oración de Br. David («Tú, que eres...»): no se cambió a voseo por ser texto del autor.
- **2166**: Mensaje firmado «Tu Hermano David» con «para ti», «puedas»: texto del autor, voseo no aplicado.
- **22339**: Verso de Eliot «Sin embargo todavía está la fe» sin coma tras «sin embargo»: no se tocó por ser poema. / Se agregó «aun» sin tilde en «O aún una comida buena» (verso, sentido «incluso»): revisar.
- **6499**: Sin cambios de ortografía.
- **6489**: Budismo, Hinduismo, Judaísmo, Cristianismo e Islamismo con mayúscula: las reglas no lo mencionan, no se tocó (la RAE los prefiere en minúscula).
- **6462**: «Gobiernos» con mayúscula se dejó (uso aceptado).
- **3280**: Texto de Sagan en segunda persona («Considera», «Piensa»): traducción, voseo no aplicado.
- **3428**: Queísmo «Estoy seguro que» y «W.B.Yeats» sin espacios no se tocaron (fuera de las reglas).
- **3704**: Cita «(Juan 11,1)» para «que todos tengan vida y vida en abundancia»: la referencia habitual es Juan 10,10. No se cambió.
- **6448**: Párrafo duplicado: la frase «Cuando recibió el abrazo de sus dos amigos...» aparece en un blockquote y otra vez como párrafo; no se toca.
- **4605**: «iglesia católica» e «iglesias pentecostales/tradicionales»: dejadas en minúscula (duda sobre Iglesia con mayúscula).
- **4798**: En el texto de Gawel, el guion de «-me dije-» podría ser raya; no se cambió. Poema de Neruda con «Contigo por el mundo!» sin ¡ de apertura y «sólo» en el poema: no se tocan por ser cita.
- **21724**: Texto de charla de Br. David: «así como tú puedes decirlo» (tuteo) no se cambió a voseo por ser su discurso transcripto.
- **21723**: Texto de charla de Br. David con tuteo en diálogos imaginados («Si lo que buscas...», «acepta lo que tienes»): no se cambió. Blockquote repite un párrafo del cuerpo.
- **21722**: «iglesia» (mandamientos de la iglesia) en minúscula, duda de criterio. Asterisco suelto en «ninguna cosa*.» (parece nota que falta): no se tocó. Tuteo en citas internas no cambiado.
- **5086**: En las comillas rectas con espacio previo dentro de <em> (dice<em> "Así es...") se conservó el espacio tal cual.
- **4992**: Texto de Virginia Gawel (columnista): tuteo («te invito», «tus manos») no se cambió a voseo. Mayúsculas de Budismo Tibetano, Misticismo Cristiano, Tradiciones: no se tocaron. En la cita de Whitman «Por mi fluyen» (falta tilde en mí): no se cambió por ser traducción citada.
- **5174**: HTML roto: el h2 se abre dos veces («<h2><em>...</em><h2>») y nunca se cierra; no se toca. Título del post con typo «hemano» corregido en título y en el cuerpo.
- **5229**: En el poema de Mujica «mira lo que el padre está mirando» (¿Padre?) no se cambió. «evangelio» en minúscula no tocado.
- **5334**: Poema de Mujica: «no sólo pasado», «sálvanos Señor» (falta coma vocativa) y «iglesia» en minúscula no se tocaron por ser texto del autor.
- **5391**: El suicidio: «‘Judy se dio cuenta...’» anidado convertido a “ ” dentro de « ».
- **5480**: Poema de Mujica mezcla «sentí mi dolor» (vos) con «haz tuya mi carne viva» (tú): no se tocó por ser texto del autor.
- **5689**: Evangelio: la cita «Tú eres Pedro...» quedaba abierta con « sin cierre dentro de otra cita; se convirtió en “...” y se cerró tras «contra ella.». Revisar contra la fuente bíblica. También «Yo te dará» corregido a «daré».
- **5810**: Letra de la canción: «que brila, que brilla» parece tipeo de «brilla» pero está en la letra citada: no se cambió.
- **5874**: Texto de Mujica: «no sólo del cristianismo» (sólo con tilde) no se tocó por ser texto del autor en verso.
- **5951**: «por la paz lleva al shlemut» se interpretó como tipeo de «porque la paz lleva»; confirmar.
- **6017**: La cita del libro de Br. David termina con comilla recta de cierre («...nuestra vida".</h4>») pero no tiene comilla de apertura al comienzo del párrafo «Estos son los polos...» (letra capitular con span). No se tocó para no desbalancear; revisar.
- **6103**: Mujica: «no sólo la dádiva» con tilde en el texto del autor no se tocó.
- **6432**: Entrada de programación de festival: mayúsculas de Psicología, Arquetipos, Mediadores, Yo, Mundo Interno (texto original del festival) y títulos de películas en mayúsculas no se tocaron. «Méjico» y «Dalai Lama» no se tocaron. Revisar si «Rwanda → Ruanda» y «EEUU» (EE. UU.) se aplican en toda la web.
- **6243**: Evangelio con comillas simples anidadas ‘ ’ convertidas a “ ” dentro de « ». Mujica: «no sólo entre las horas» no se tocó.
- **6263**: El texto hebreo «ראש השנה‎» se dejó intacto.
- **6271**: Cita de Boff con «sólo»: no se tocó. «New York» no se cambió a «Nueva York». Decimales «1.4 y 5.8°C» pasados a coma con espacio antes de °C (revisar criterio). Comillas anidadas «la Familia de la Tierra» en cita del Hermano David dejadas como “ ” dentro de « ».
- **6322**: Mujica: «sólo en él» y «sólo cuentan con Dios» con tilde: no se tocaron. Evangelio con comillas simples anidadas convertidas a “ ”.
- **6511**: Letra de canción de Aznar entre comillas; «dentro nuestro» no se tocó.
- **6602**: Mujica: «algo se es dado para custodiar» y «ya se nos fue entregado» parecen erratas del autor/transcripción; no se tocaron (sí «se nos será quitado» → «nos será quitado»). Evangelio con comillas simples anidadas convertidas a “ ”.
- **6686**: «Reestablecida»: la RAE prefiere «restablecida» pero admite reestablecer; no se cambió. También en el texto traducido hay frases con sintaxis dudosa («aquellos que no tienen voz se puedan hacer oír») que no se tocaron por ser traducción.
- **6701**: Poema de Hugo Mujica: «el que nos llama a servir Dios» (falta «a») y «excluídos» ya corregido; el «Servir Dios» no se tocó por ser cita.
- **6760**: HTML sobrante «</h3>» justo antes de «</div>» en el recuadro del evangelio (cierre sin apertura); no se tocó. Cita «lo que hagáis al menor...» conserva el vosotros de la cita bíblica.
- **6932**: Poema: «pero rico Epulón» (probablemente falta «el») y «un Leonardo en Roma» para el Juicio Final (suele atribuirse a Miguel Ángel); no se tocaron por ser texto de Hugo Mujica.
- **6947**: «Esclerosis Lateral Amiotrófica» pasado a minúscula por ser nombre de enfermedad; confirmar que se acepta ese criterio.
- **7394**: El atributo title del iframe de YouTube tiene doble espacio («parte 5:  El amor», también en 7385 y 7380); no se tocó por ser atributo.
- **7385**: Asterisco suelto tras «ninguna cosa*» sin nota al pie; no se tocó.
- **7490**: «Celebration - Brother David en Patagonia» es el título del libro; se dejó «Brother» (no se aplicó «Br. David») por ser parte del título. Se puso «Espacio Ensō» para igualar con las otras entradas.
- **7551**: Títulos de la serie «Uniendo partes - Segundo/Tercer/Cuarto encuentro»: se propone minúscula tras el guion (norma de títulos) pero es subtítulo de serie; confirmar. El título del listado trae «&#8211;» (raya) y el crudo con context edit trae guion simple; el antes usa el guion simple.
- **7800**: Cita en inglés también pasada a comillas españolas por la regla general; confirmar. Atribución «-Brother David» pasada a «-Br. David».
- **7887**: «reestablecer la paz» (poema de Howard Thurman traducido) no se cambió. «San Agustín» / «San Pablo» (6870) quedaron con mayúscula (la RAE usa «san»); confirmar criterio.
- **7988**: Título de película «Interestelar» sin comillas ni cursiva en el original; no se tocó.
- **8095**: «Diálogo Interreligioso» (nombre de movimiento) se dejó con mayúsculas por ser posible nombre propio.
- **8354**: En la cita de Welwood, «Creo que este es una especie de ‘peligro ocupacional’» tiene discordancia (este/una); no se tocó por ser traducción.
- **8834**: «Stop-Look-Go!», «attentiveness» y otros términos de Br. David se dejaron con su capitalización original.
- **9050**: «Inconsciente» con mayúscula (sentido junguiano) se dejó; solo se pasó a minúscula «Psicología Transpersonal».
- **9181**: «desforestación» es variante aceptada; no se cambió. «Día Internacional de los Bosques» se dejó (nombre oficial).
- **9203**: Título del libro en inglés «Little pieces of light» sin comillas ni cursiva en el original; no se tocó.
- **9329**: En el pasaje de Marcos la cita «Vayan al pueblo…» estaba sin cierre; se cerró tras «…en seguida» con » y se pasó el anidado a “ ”. / Se pasó a minúscula «Bellas Artes, Filosofía, Antropología Filosófica y Teología» en la nota biográfica (disciplinas); también en 9460. Criterio a confirmar.
- **9450**: «el status» podría ser «el estatus»; no se tocó.
- **9485**: «Esto sería a la eternidad» (aparece dos veces) parece errata de la traducción; no se tocó. Título «El Ahora que nunca muere» con Ahora capitalizado se dejó por ser concepto del autor.
- **9550**: «habían influido su pensamiento» (¿«en su pensamiento»?) no se tocó.
- **9583**: «Don Eduardo» → «don Eduardo» (4 veces, RAE); «buen Viaje y Gracias», «la Claridad» con mayúscula quedan (estilo de la autora)
- **9625**: Verso 'el camino al que nos llama.' / 'la gracia' con punto en vez de coma: poema, no tocado
- **9705**: Hay un </h3></div> huérfano en el crudo (HTML, no tocado)
- **9694**: Cita de Mary Oliver «¿Qué piensas hacer…?» con tuteo: no cambiada (cita)
- **9860**: «Buen Morir» pasa a «buen morir» en título y cita del seminario (norma de títulos); si es concepto propio de Paliar, descartar
- **9880**: Puntos antes del cierre de cita («incomprensibles.» Y unas páginas) no movidos; «Kusnacht» → «Küsnacht»
- **10016**: «¿Quieres ser pleno?» (cita de Juan 5,6) y «Pastoreo del Buey» (nombre de la serie) quedan como están; punto antes del cierre de cita no movido
- **10064**: Nombre del evento «Primer Encuentro de Felicidad» pasa a minúsculas según norma de títulos; horarios inconsistentes (9 a 17, 9.00 a 16.30, cronograma 10 a 17) no tocados
- **10220**: «Primer Encuentro de Felicidad» → «primer encuentro de felicidad», igual que en 10064
- **10268**: Traducción de la carta de Br. David (recuérdame, tus oraciones, Tu Hermano David) sin voseo; hay un </em> huérfano en el HTML
- **10292**: Diálogo traducido Br. David / Eido Roshi: voseo NO aplicado (tú/te/sabes/recuerdas); el shortcode [quote ...] cierra con </blockquote> (HTML roto, no tocado)
- **10354**: Título: get con context=edit lo devuelve con comillas rectas; el listado lo muestra ya con « » (posible filtro de vista). Si el crudo ya tiene « », descartar ese reemplazo
- **10326**: «psico-ético- espirituales» (guion y espacio raros) no tocado
- **10410**: «convalescencia» (2 veces) no tocado: RAE prefiere «convalecencia»
- **10209**: Voseo aplicado solo a «Te lo tienes merecido» y «Aprende a honrar» (blockquote); el resto ya era neutro o infinitivo
- **10593**: Pie de foto «Monasterio de Mount Saviour» vs texto «Mount Savior»: inconsistencia, no tocada. «monje Zen» / «monasticismo Zen» con mayúscula no tocado
- **10645**: «el Papa» → «el papa» (cargo en minúscula, 4 veces); si Franco prefiere mantener «Papa Francisco», descartar esos cuatro reemplazos
- **10778**: «¡Qué inteligente!, solemos decir ¡Con qué inteligencia...»: se agregó dos puntos tras «solemos decir» por falta de puntuación; podría ser punto.
- **10844**: En la cita del cacique Seattle se agregó la palabra faltante «para» («sagrada para el corazón de mi pueblo»). «garage» queda sin tocar (la RAE prefiere «garaje»).
- **10899**: Se agregó «no» en «un dios que no es sino otra persona» (el crudo dice «que es sino»); es traducción de Br. David pero es error evidente de tipeo.
- **11072**: El crudo empieza con HTML roto (</em></h2> inicial y </em></h2> en la bajada); no se tocó. «80 cumpleaños» quizá debería ser «80.º cumpleaños»; no se cambió.
- **11309**: Bio de Hugo Mujica: «Bellas Artes, Filosofía, Antropología Filosófica y Teología» con mayúsculas; no se tocó. El poema es de Mujica, no se cambió nada del verso.
- **11452**: La oración («Tú eres Aquel», «Haznos uno») es texto de Br. David: no se pasó a voseo.
- **11491**: Poema de Hugo Mujica: no se tocó la puntuación (falta una coma tras «comunidad» en «el hermano sin el cual no puede haber comunidad») ni «transcendemos». Bio con «Bellas Artes, Filosofía...» en mayúsculas, sin cambio.
- **12460**: Artículo traducido de Br. David con tuteo («Pregúntate», «Confía»...): no se pasó a voseo. «Te das cuenta que» (sin «de») y mayúscula tras los dos puntos en «Detenerse, escuchar y responder» quedaron sin tocar.
- **12018**: «pueden distaremos del camino interior» aparece dos veces (cita destacada y cuerpo): frase corrupta, no se cambió (falta criterio sobre la palabra original). El <h3> del subtítulo cierra con </strong> sin abrir; no se tocó el HTML.
- **12079**: Título del libro dentro del texto: «Más allá de las palabras – Para comprender el Credo cristiano» (con raya y mayúscula en «Para»); no se cambió por no estar seguro del subtítulo oficial.
- **12189**: Poema de Mujica: no se tocó «un pan que se nos es dado» ni «la única prueba que en verdad». Las comillas simples anidadas del pasaje del evangelio pasan a “ ” con los reemplazos ‘ ’ → “ ” al final.
- **12400**: La cita de Br. David («Tu verdadero ser...», tuteo) no se pasó a voseo. Se cerró la cita con » (faltaba) y los “sí” anidados quedan con comillas inglesas. Se corrigió «nos sea solo emocional» por «no sea» (duda), pero queda el fragmento «Sino que, conscientemente...» con mayúscula inicial.
- **12522**: En la cita de Epstein hay comillas anidadas (“La causa del sufrimiento es el deseo” y “no tener preferencias”): quedan como “ ” dentro de la cita en « ». Se corrigieron «impuso» y «restaurant» dentro de la cita traducida.
- **12565**: Título con comillas inglesas: el crudo del título puede tenerlas como entidades (&#8220; &#8221;); verificar antes de aplicar. «la vulnerabilidad que lo transida» parece error de tipeo («transita»), no se cambió.
- **12735**: Evangelio de Marcos con comillas anidadas: la cita “Este pueblo me honra...” queda con comillas inglesas dentro de la cita en « ». Poema: no se tocaron «se engendre / engendrase» ni «concretarla vida».
- **12772**: El título del crudo lleva comillas rectas ("Un enorme privilegio y una aventura"); el listado en vista las muestra como « ».
- **12747**: Título del libro de Melloni «Sed de Ser» pasado a «Sed de ser» (norma); «Ser» puede ser intencional como concepto. «cercionarnos» corregido a «cerciorarnos» en la cita y en el poema.
- **12817**: «nuestra pertenencia ilimitada – al uno mismo» (cita traducida): posible «a uno mismo», no se cambió.
- **12857**: «Si bien es cierto para escuchar es necesario oír» parece faltar «que»; no se tocó. «¡Ábrete!» de Jesús quedó (cita).
- **13105**: Modificada el 2026-11-12T19:16:24; releer antes de aplicar. Se cambió «Neurociencias» a minúscula (disciplina); «Premio Nobel de Literatura» y «Zen» quedaron.
- **13258**: Poema de Hugo Mujica: se corrigieron tipeos evidentes (sobretodo, cuyo rasgos, punto antes de minúscula) sin tocar el voseo. El cierre de comilla de «profetas“.» estaba con apertura; se lo normalizó a ” antes del reemplazo global.
- **13269**: Títulos de las películas en mayúsculas (HUMAN, UNITY, iGOD) dejados como están; corregido el tipeo «WHEN I WAS I YOUNG». «Cotidianeidad» no se tocó.
- **13451**: Discurso del Papa traducido: se tocaron solo tildes, tipeos, espacio faltante tras punto y cargos en minúscula; «Papa» y «Nación/País» se dejaron. Falta coma en «una hermenéutica una manera» (no tocado).
- **13852**: Título «The Power of the Heart» es de una película en inglés; se dejó sin cambios.
- **13757**: «soluciones que garantizarán el equilibrio» (¿garantizaran?) y «Ernest Haeckel» (Ernst) no se tocaron.
- **13834**: Cita de Gandhi «Por qué, les preguntaba…» sin ¿ y sin cierre: se agregó ¿ y el cierre ” al final de «¿Era cristiano Dios?». Cita de Fischer con comillas simples 'Oh, sí…' pasada a “ ”.
- **13811**: Títulos 13811, 14129, 14179, 20892, 20893: «Primera parte: La paz», etc. dejan mayúscula tras los dos puntos (rótulo de serie); no se cambiaron. Subir a Franco si se quiere minúscula. / Se cambió «New York» a «Nueva York» en el pie de foto, por coherencia con el texto.
- **13874**: Títulos de libros de Swimme y Toulmin pasados a norma española (El corazón oculto del cosmos, etc.). Revista inglesa «The Journal of Consciousness and Change» quedó.
- **13967**: «Celebration - Brother David in Patagonia» es título de un libro en inglés: no se cambió «Brother David» a «Br. David».
- **13986**: Cita de Campbell con comillas anidadas: «la intelligentsia» queda “ ” dentro de « » (reemplazo posterior a los todas).
- **14238**: Modificada el 2026-11-12T19:16:16; releer antes de aplicar. «Frase del día» quedó con mayúscula (nombre del servicio).
- **14294**: Sin norma clara para «el sólo intercambio» en 14294: se pasó a «solo» (adjetivo).
- **14407**: Firma «Tu hermano David» quedó en minúscula (puede ser «tu hermano» literal). «Tibet» pasado a «Tíbet» por consistencia con la nota al pie.
- **14439**: El nombre «Paul Eudokimov» (la grafía usual es Evdokimov) se repite en nota al pie; no se cambió.
- **14500**: En la traducción del poema aparece «Aún así» (debería ser «Aun así»). Se dejó porque es una traducción. Decidir si se corrige.
- **14534**: «(de Helena Blavatsky sus seguidores)» parece faltar un «y» («Blavatsky y sus seguidores»). Se dejó. Además «Alistair Crowley» se escribe habitualmente «Aleister Crowley». Se dejó.
- **14631**: «Primer Encuentro Junguiano» se pasó a «Primer encuentro junguiano» (título del evento); el nombre oficial del evento podría llevar mayúsculas.
- **20897**: Dice que Edmund Burke dijo la frase «hace casi cien años» (murió en 1797) y la cita suele atribuírsele sin fuente. Dato no corregido. También «Lagos de los Cisnes» (obra) se dejó.
- **20899**: Se cambió «Jose» por «José» Chamorro (nombre del columnista, slug del sitio jose-chamorro). Confirmar. «Medio Ambiente», «Naturaleza», «Planeta», «Creación» con mayúscula quedan por ser estilo del autor.
- **20902**: La cita inicial termina en ” pero no tiene comilla de apertura («Cuanto más tardemos...»). La apertura está pegada a un <span> y no se insertó. Falta «y» o «,» en «meses de cuidadosas negociaciones se consideran fundamentales cuatro aspectos». Se dejó.
- **20904**: Voseo no aplicado: es traducción de un artículo de Kristi Nelson («si quieres», «Pruébalo»). Idem 15657 (Patricia Campbell Carlson), 14976 (cita de Susan Collin Marks), 20909 (poema de Kent M. Keith) y 14682 (cita «Haz a los demás...»).
- **20906**: El enlace «¡Quítate los zapatos!» es el título de otra entrada. Si se aplica voseo allí, corregir acá también (¡Quitate los zapatos!). No se cambió.
- **20911**: Se dejó «Celebration – Brother David in Patagonia» sin cambiar a «Br. David» porque es el título en inglés del libro.
- **15559**: «Los Caminos de la Meditación» e «Inteligencia Emocional» llevados a norma (título de libros).
- **16044**: Se quitó la tilde de «sólo» dentro del poema «Emerjo» de Ana María Rodas (Al resurgir solo experimento) por la regla de «solo» sin tilde; si no se quiere tocar el poema, saltar ese reemplazo.
- **16138**: Texto de Bergman con tuteo (fíjate, analiza, Incorpora) no se cambió por ser columna firmada. En 16362 y 17075 se corrigió la firma «Segio» → «Sergio».
- **16203**: En la cita de Campbell «donde solo habían paredes» (debería ser «había»); no se cambió por ser traducción de una cita. «Viaje del héroe» con mayúscula en «encarna el Viaje del héroe» se dejó (referencia al concepto).
- **16232**: El autor figura como «Jose Chamorro» (sin tilde) en el pie de foto y en la firma; igual en 15857, 16699 y 16908. Se dejó el nombre (puede ser José). En 15857 y 16232 el texto del autor usa tuteo/«tú» y no se cambió por ser columna firmada.
- **22927**: Lista de preguntas con tuteo (considerarías, pasas, conoces, sabes, Tienes, Nombra...) en texto del Hermano David traducido: no se cambió a voseo por ser traducción de él. Mismo criterio con el tuteo de 16920 («has dicho», «respondes») y 16610 («Cuando no puedes ir lejos»). / En la traducción del poema de Hopkins aparece «donde, si, aun donde intentamos»; posiblemente «sí». No se cambió. Sí se cambió «Aún donde» → «Aun donde» en la cita en prosa (aun = incluso).
- **16731**: Lista de doce pasos con imperativos de tú (Ordena, Elimina, Asegúrate, Haz todo lo posible, entre tú y tus críticos, Acuérdate...). Es un resumen del video de Wayne Dyer de NetSpirit.tv, no se cambió; si Franco lo considera texto de la Fundación, pasa a voseo (Ordená, Eliminá, Asegurate, Hacé, entre vos y tus críticos, Acordate) y el título «tu vida» queda igual.
- **17138**: Nota biográfica 'Puedes visitar su blog': la tomé como texto de la Fundación (voseo). El cuerpo del relato (traducción de Elizabeth Aquino) no se toca.
- **17221**: Poema (traducción): solo toqué comillas del epígrafe y 'Aún con' → 'Aun con' (sentido 'incluso'); no cambié el imperativo tuteante del poema.
- **17232**: Disciplinas con mayúscula (Psicología, Espiritualidad, Alquimia, Física) no las toqué: la regla no las menciona.
- **17260**: Texto del columnista José Chamorro con tuteo ('tú', 'No te olvides', 'Descubre'): lo dejé como cita de autor. 'mal-educado' (con guion) parece juego intencional, no lo toqué.
- **17590**: 'ha agangrenado' no existe en el diccionario: lo cambié a 'ha gangrenado' (probable tipeo). Texto del columnista, no se toca el resto.
- **17714**: El cuento se atribuye a Gabriel García Márquez (atribución muy discutida); no verifiqué la fuente. En 'tu no sabías... cómo lo lograste?' agregué tilde y ¿ juntos en un solo reemplazo.
- **17945**: Cambié 'Budismo Zen' a 'budismo zen' (RAE) en título y cuerpo; no toqué 'el Zen' suelto ni Psicología/Espiritualidad con mayúscula. Criterio a confirmar.
- **18109**: Poema 'Canto nupcial' (Susana Thénon): solo cambié las comillas del cuerpo y la raya 'yo -el gran amor...-'; no toqué versos.
- **18136**: Texto de Inayat Khan (traducción) con tuteo ('Recuerda', 'tengas', 'tienes'): lo dejé. 'The bowl of Saki' (título en inglés) sin tocar. 'El ego y nuestro verdadero Ser' (título de otra entrada) sin tocar.
- **18163**: Texto de Ken Wilber (traducción) con tuteo imperativo ('Advierte', 'Piensa', 'Descansa'): lo dejé. Los reemplazos de comillas anidadas del extracto van DESPUÉS de los todas (se aplican en orden). Los dos 'cada de una de' se corrigieron antes de los todas.
- **18302**: Texto de Sergio Bergman con tuteo ('aguantas', 'toleras', 'te acepto'): lo dejé. 'Di-s' es grafía intencional.
- **18341**: El lema aparece como “Dibuja una sonrisa” (nombre del sitio dibujaunasonrisa.org) y “Dibujá una sonrisa” en el mismo texto: dejé ambas, no unifiqué.
- **18350**: 'El por qué de la filosofía' lo dejé con 'por qué' separado (cita del capítulo de Savater, no verifiqué la grafía original).
- **18389**: Texto de Thich Nhat Hanh (traducción) con tuteo ('haz', 'Presta', 'puedes', 'sé consciente'): lo dejé. Cierres como “...suave brisa.” (punto dentro de la comilla) quedan como «...brisa.» sin mover el punto.
- **18541**: 'Helena Dunicz-Niwiska' parece 'Dunicz-Niwińska' (apellido polaco); no lo cambié por falta de fuente.
- **18562**: Poema de Blanco Belmonte: modernicé 'sólo' y los guiones de diálogo '-' → '—' (puntuación). Si se prefiere no tocar versos, descartar esos 5 reemplazos.
- **18620**: El listado devuelve el titulo ya con comillas espanolas, pero posts-get (edit) lo devuelve con comillas rectas. Se propone el cambio de titulo segun el get; si ya esta en espanolas, descartar ese objeto.
- **18723**: Nombre de la campana de la ONU «El Mundo que Preferirias»: se paso a norma de titulo (solo primera mayuscula); si se prefiere dejarlo como nombre propio de campana, descartar ese reemplazo.
- **18817**: «Jose Chamorro» pasa a «Jose» con tilde en las dos apariciones visibles (pie de foto y firma); la URL /columnistas/jose-chamorro/ no se toca.
- **18792**: Posibles errores de dato: «Groff» (Stanislav Grof), «dosho» (dojo) y el hijo «Naroyan» (Narayan en la fuente de Tara Brach); los dos primeros se corrigen, «Naroyan» se deja sin tocar por no tener fuente.
- **18849**: «postmodernidad/postmoderno» se deja (la RAE admite ambas formas, prefiere «posmoderno»). El link «Una Presencia omnipresente» queda igual que el titulo de esa entrada.
- **18918**: «Eneagrama» se pasa a minuscula solo en el titulo de la entrada y en el nombre del curso; en el cuerpo y los subtitulos queda capitalizado (¿Que es el Eneagrama?, El Eneagrama). Decidir si se uniforma.
- **19007**: Posible error de nombre: «William Menninger» (en la fuente real es William Meninger); no se toca. Niveles «Infantil», «Primaria», «Secundaria» capitalizados: se dejan por ser nombres de niveles del sistema educativo.
- **19090**: El titulo «Por qué crees que tienes razón...» es el nombre de la charla TED traducida; no se pasa a voseo por ser titulo de terceros.
- **19120**: Igual que 18620: el listado muestra el titulo con comillas espanolas y posts-get con rectas; el objeto de title se basa en el get. «la presidente chilena Bachelet» se deja (la RAE admite «la presidente»).
- **23020**: Posibles errores de nombre sin fuente: «Christoph von Fuerer Haimendorf» (Fürer-Haimendorf); no se toca. «n°5» queda igual (n.º 5 seria la forma RAE). La cita de Rilke «Elegias del Diuno» se corrige a «Elegias de Duino» (titulo conocido).
- **19310**: En la letra en ingles se quitan los «¿» de apertura (son signos del espanol y no corresponden al ingles); la entrada fue modificada el 12/11/2026, verificar que no se haya tocado ya.
- **19440**: Verso «Allí, incluso allí y su decirnos, en nuestro orar...» suena a posible error de transcripcion (¿«en su decirnos»?); no se toca por ser texto de Hugo Mujica sin fuente. «estar al cubierto» se corrige a «a cubierto».
- **19535**: «Ahora el murmullo de los justos juzgan a Jesús» tiene error de concordancia (juzga); no se toca por ser texto de Hugo Mujica.
- **15293**: Cita maya con comillas anidadas: la comilla de apertura no tenía cierre propio (cerraba la interna). Se propone «Del corazón… “Ya estoy aquí… merezcamos”». Los reemplazos de comillas anidadas (oración: "Ya estoy y merezcamos".) deben aplicarse DESPUÉS de los «todas» de “ ”.
- **19570**: Sin cambios. «los derechos adquiridos» (¿ni son derechos?) parece un error de sentido pero no se tocó.
- **19824**: Se corrigió «Jose Chamorro» a «José Chamorro» (nombre propio sin tilde); lo mismo en 19915 y 20397. «Homo Empathicus» (título) se dejó en mayúsculas por ser nombre de la entrada.
- **19852**: Se dejaron sin cambio «Gran Historia» (¿nombre de disciplina?), «19 hs.» y «1er/2do premio» (abreviaturas), por no estar en las reglas.
- **19927**: «Velez Sársfield» pasó a «Vélez Sarsfield» (calle de Córdoba). «te.» como abreviatura de teléfono y «Agape Libros» (¿Ágape?) se dejaron.
- **19915**: El enlace «Dios entrañablemente ilusionado» usa el slug dios-entranablemente-ilusionado (sin ñ); no verificado si resuelve.
- **19999**: «Una persona que Vivir Agradecidosistra bien» es un reemplazo masivo erróneo de «administra» (se corrige). Conviene buscar el mismo artefacto («Vivir Agradecidos» pegado a otra palabra) en el resto del sitio. También: «Victor Frankl» (grafía habitual Viktor) y «auto-buen trato» se dejaron sin tocar.
- **20021**: El HTML de la columna en inglés tiene <h3>Imagine</strong></span></h3> con etiquetas de cierre sueltas (no se tocó). La cita del encabezado terminaba en «paz,”.»; se propone «paz...».».
- **20049**: «Tu hermano David» es la firma de la carta de Br. David; se aplicó la regla 5 (Tu Hermano David). Revisar si se prefiere dejarla en minúscula por ser firma.
- **20149**: «plan misterio del Gran Arquitecto» parece faltar «misterioso/de misterio»; no se tocó. «Januka» pasó a «Jánuca» (forma usada en el cuerpo).
- **20195**: Se agregó punto final a «…rechazábamos!)» (paragraph sin punto). «lo corolamos» y «dentro nuestro» se dejaron.
- **15785**: «Libro de la Sabiduría Celta» se llevó a «Libro de la sabiduría celta» (título). «Maestro Eckhart» se dejó.
- **20311**: «pueden haber muchas luchas» (debería ser «puede haber») no está en las reglas; no se tocó.
- **20371**: Se corrigió una coma/punto («su necesidad. para ser testigo» a coma), «esta» a «está», «siquira». «a anunciarnos al padre» (¿Padre?) no se tocó. Los reemplazos contienen 
  literal del crudo.
- **20378**: Título «Hazte cargo de ti mismo» está en tuteo (título de un texto de Wayne Dyer); no se cambió. La cita de Tolstói quedó como «“¿Y si toda mi vida… qué?” Se le ocurrió… defender…» (comillas españolas externas con inglesas internas) porque el original tenía un cierre ” sin apertura; en esta entrada NO se usa «todas», todos los reemplazos de comillas son individuales.
- **23992**: Cambio «Jose Chamorro» por «José Chamorro» (tilde faltante en nombre). Igual en 24315, 24661 y 24859. «coherencia: No se limitó» pasó a minúscula tras dos puntos.
- **24253**: «Arthur C. Clark» pasó a «Clarke» (nombre del autor). Quedan sin tocar «cotidianeidad», el guion corto usado como raya y «entre –la entrega–» con guiones mixtos.
- **24393**: Las preguntas «¿En qué dios no crees?» y similares quedan como están (citas del libro).
- **24434**: En las citas del Evangelio (24434, 24499, 24631, 24775) se pasaron las comillas rectas a « » y la anidada 'Muéstranos al Padre' a “ ”. En 24631 se quitó un cierre de comillas sobrante tras «sino por mí.»; en 24499 «•Quédate» pasó a «Quédate» y «El entró» a «Él entró».
- **24520**: El título «Becas Columbia de Investigación en Ciencia y Espiritualidad» se deja con mayúsculas por ser nombre de un programa. Decidir si se baja a «Becas Columbia de investigación en ciencia y espiritualidad».
- **24543**: Minúscula tras dos puntos en «ecología: animales», «política: con», «religión: hay» y «lo siguiente: el primer estadio». «postconvencional» se deja (admitida).
- **24600**: El título crudo guarda comillas rectas («Padres y madres "extremos"»). Hay un objeto de title con reemplazo a «extremos».
- **24661**: «una perspectiva enfoque gestáltica» parece un error de redacción (sobra una de las dos palabras). No se toca. «slogan» no se cambia a «eslogan».
- **24809**: «este Programa» (dos veces) queda con mayúscula por ser el nombre del taller. «contigo» pasó a «con vos».
- **24839**: La cita bíblica dice «Mateo 3, 43s» (la referencia real es Mateo 5, 43). No se toca.
- **24859**: El título «Aplícate el cuento» queda tuteante por ser título de un artículo de autor.
- **24874**: «dan la señal de aura para que árboles y arbustos entren…» y «sentiríamos al susurro» parecen erratas del original (¿«de alto»? ¿«el susurro»?). No se tocan.
- **24899**: «4 de julio*» lleva asterisco sin nota al pie en el texto. Se corrigió solo la minúscula.
- **24949**: Se quitó la coma entre sujeto y verbo en «Vivir Agradecidos, forman parte» (criterio propio, no listado en las reglas).
- **25046**: Subtítulo «Movilízate, suscita el cambio» (texto de la ONU) y «Reglas Mínimas de las Naciones Unidas para el Tratamiento de los Reclusos» (nombre de documento) quedan sin cambios (voseo y mayúsculas de título dudosos).
- **25128**: Atributo title del iframe de YouTube dice «Exprimentos sobre el altruismo en niños» (tipeo en atributo, no se toca).
- **25297**: Se corrigieron tipeos dentro del texto del Evangelio y del poema de Hugo Mujica (sucede→suceder, sólo→solo, sobretodo→sobre todo).
- **25320**: «gingko» (dos veces) sin cambio: la forma correcta es ginkgo, pero hay variante aceptada; decidir.
- **25384**: Excerpt: «La Compañía de Artes Rituales ... invitan» (concordancia) sin cambio.
- **25426**: Poema: «más no insustituible» (¿mas?) sin cambio por ser traducción de un autor.
- **25437**: El título en el crudo (context edit) trae comillas rectas, pero el listado lo devuelve ya con « »; se propone el reemplazo de title, verificar antes de aplicar.
- **25467**: Se pasaron a minúscula los términos jungianos (arquetipos, sagrado, misterio, mediadores, yo, mundo interno, consciente, inconsciente) por la norma; decidir si se mantienen con mayúscula. Título «5ta edición» sin cambio (¿5.ª?).
- **25580**: Título del enlace «Enciende una vela» (entrada propia) sin cambio de voseo; solo se cambió el texto del resumen.
- **25644**: Se corrigió «que lo escuchamos a él» por «escuchemos» (paralelo con «nos dejemos crear») y tipeos en el Evangelio y el poema de Mujica.
- **25618**: Transcripción oral con «antes de que nos vamos» (¿nos vayamos?) sin cambio.
- **25653**: El título del crudo trae “ ” curvas; se propone reemplazo de title a « ».
- **25702**: «escena familiar en oriente» sin cambio (¿Oriente?). Comillas simples del Evangelio pasadas a “ ” sin comillas externas en el crudo.
- **25755**: Títulos de los dos proyectos de beca pasados a la norma del español (el primero con «mindfulness» en minúscula en la segunda aparición); decidir si se mantienen. Firma «Coordinadora de Ciencia y Espiritualidad» sin cambio.
- **25809**: «el que juicio que cada vida es» (excerpt y cuerpo) corregido a «el juicio que cada vida es» (posible error del original). «la imagen ... es el del juicio final» (género) sin cambio. «Vida eterna» pasó a minúscula.
- **20901**: El fragmento del Evangelio termina con una comilla recta de cierre sin comilla de apertura (¡Estén prevenidos!"); sin cambio.
- **25900**: Subtítulo del libro «Lo que creemos – Espiritualidad...»: se bajó a minúscula después del guion; decidir.
- **25925**: El título del crudo trae comillas rectas, pero el listado lo devuelve ya con « »; verificar antes de aplicar el reemplazo de title.
- **25944**: «EEUU» → «EE. UU.» (criterio RAE); «Saint Exupery» → «Saint-Exupéry».
- **26031**: El título «¡Conviértete en lo que deseas!» tiene tuteo. Es título editorial pero el texto es traducción de Yogananda (tuteo se deja). No cambié el título; si Franco lo quiere en voseo: «¡Convertite en lo que deseás!».
- **26062**: Cita de Marcos rotulada «(7, 1-11)»: el pasaje (bautismo de Jesús) es Mc 1, 7-11; probable error de referencia, no se tocó. «la iglesia» (minúscula, institución) no se tocó en el poema de Mujica (ver también 26789).
- **26091**: Modificada el 12/11/2026 (releer antes de aplicar). El mail «ffonde@gmail» estaba sin «.com»; lo completé como tipeo (en 26161 y 26221 figura ffonde@gmail.com).
- **26148**: Nombre del autor «Jose Chamorro» sin tilde (aparece así en el pie de foto y firma); se dejó por ser grafía propia del autor.
- **26273**: Modificada el 28/07/2026 (releer antes de aplicar). «Hawaii» (grafía inglesa; RAE: Hawái) no se cambió por estar en un texto traducido de Katie Steedly.
- **26385**: «Descleé» corregido a «Desclée» (editorial Desclée de Brouwer). «Nueva Vida» y «Resurrección» en mayúscula dentro del texto del autor no se tocaron; sí el título del libro de Béjar en las notas.
- **26534**: Modificada el 12/11/2026 (releer antes de aplicar). El título del video en el iframe (atributo title) conserva «la Vida»; no se tocó por ser atributo HTML.
- **26573**: En el caso de «la Vida»/«Amor» y similares no hay cambios. «dondiego» es masculino («las dondiego de día»): no se tocó por ser texto de la autora.
- **26752**: Cita anidada en el evangelio: las comillas simples ‘¿Quién me ha tocado?’ pasan a “ ” dentro de « » (se aplica después de los reemplazos todas). Verso «ni su medida la abarcar nuestro medir» parece tener un error («la abarca» o «el abarcar»), no se tocó por ser texto de Mujica.
- **26789**: «iglesia» en minúscula (institución, 3 veces) y «la única seguridad que se nos está permitida»: no se tocaron por ser texto de Mujica (criterio abierto para Franco: RAE pide «Iglesia» con mayúscula cuando es la institución).
- **27122**: Título del libro de Ricard: el t00edtulo en español es «El cuántum y el loto» (la entrada dice «El Quantum y el Lotus»); solo se aplicó la regla de mayúsculas, la traducción del título se deja a criterio.
- **27182**: «Educando a Nuestro Futuro» es nombre de un evento; se aplicó la norma de títulos («Educando a nuestro futuro») en título y texto. Si Franco lo considera nombre propio, descartar esos dos reemplazos. También: la herramienta devuelve el título con guion simple y el listado con &#8211; (raya); el reemplazo del título no incluye el guion.
- **27211**: «Encuentro» (evento) en minúscula y «Siglo XXI» → «siglo XXI» aplicados por criterio; el h2 trae </span> sobrante en el HTML (no se tocó).
- **34295**: El iframe tiene title="...Br  David" con doble espacio (atributo, no se tocó). Títulos «Educando a Nuestro Futuro» pasados a norma («Educando a nuestro futuro: ...») en título y cuerpo de las 6 entradas de la serie; si Franco prefiere mantener el nombre del encuentro como nombre propio, revertir.
- **27284**: «Declaración de (una) Humanidad Común» pasada a minúscula como título de documento; «Jauma Augusti» podría ser «Jaume» (no se cambió).
- **27303**: «David Goleman» debería ser Daniel Goleman (no se cambió, es cita de la fuente). «Conferencia sobre Educación Consciente» pasada a norma en título y cuerpo.
- **27553**: En la cita de Achaan Chaa: «cada momento con ella es preciosa» (concordancia, traducción; no se cambió).
- **27600**: «Theravara» probablemente sea Theravada y «Dahar Zohar» Danah Zohar; «D´Ors» con acento como apóstrofo; «Jose Chamorro» sin tilde (nombre del autor). No se cambiaron. «postmoderna» se dejó (admitida). Disciplinas y movimientos («Pedagogía Sistémica», religiones) pasados a minúscula por criterio.
- **27634**: Se dejaron «Artes Visuales» (evento y campo) y «Comedia Infanto Juvenil» (nombre propio) con mayúscula; «Cabana» y «20hs.» seguido de minúscula no se tocaron.
- **28000**: Poema de Hugo Mujica: «Es Dios es carne viva» parece errata de la fuente; mezcla navidad/Navidad. No se tocó el poema.
- **28083**: «aquel no ha caído» (falta «que») en la cita de Viktor Frankl, dos veces; no se cambió por ser cita.
- **28185**: Texto de Terri Crosby traducido: «¿Y tú qué haces?», «Te tomas», «Dejas»... se dejaron en tuteo por ser traducción de otra autora.
- **28406**: «a dios» en minúscula (autor Diego Arrascaeta) y «Clínica de Artes Visuales» sin cambiar; guiones simples usados como rayas («-en este caso quien suscribe-») sin cambiar.
- **28621**: Cita de Black Elk («No logras el poder de tu visión...») queda en tuteo por ser traducción.
- **28654**: «Inconsciente» pasado a minúscula en título y cuerpo (Jung: concepto); «Sí mismo» y «Ser/Esencia» se dejaron con mayúscula.
- **28854**: Texto de Br. David: «ya no necesitas de los demás... de ti» (tuteo en traducción) sin cambiar; «Oración del Silencio/del Corazón» y «Gran Misterio» con mayúscula; «San Agustín» sin cambiar.
- **28833**: «Experiencia(s) Cumbre» pasada a minúscula (3 apariciones) por criterio; revertir si se prefiere como concepto.
- **28774**: Cita bíblica 'Hechos 7,27' (el pasaje de 'en él vivimos' es Hechos 17,28); no se tocó. Pie de foto del libro del Dalai Lama usa ' - La ética...' con mayúscula tras el guion; se dejó.
- **28880**: 'asegurándonos que todas las cosas' (falta 'de'): no está en las reglas, no se tocó.
- **9542**: Bio de Hugo Mujica 'alguno de sus libros han sido publicados' (concordancia, en 9542, 17201 y 9984); no está en las reglas, no se tocó.
- **24685**: 'ser un sex-appeal' (cita de Fromm); no se tocó.
- **16818**: 'Vorgandensein' (Heidegger: Vorhandensein) posible errata en la cita de Frankl; no se tocó.
- **28995**: Se cambió 'Jose Chamorro' a 'José Chamorro' (nombre con tilde faltante, en pie de foto y firma); el slug del enlace es jose-chamorro y no se tocó.
- **17490**: HTML con <h4> sin cerrar antes de 'cuando llegamos a escuchar las palabras de Dios' (no se tocó). Poema con 'trasmitimos' en el excerpt (variante admitida por la RAE, se dejó). / Bio de Hugo Mujica 'alguno de sus libros han sido publicados' (concordancia), también en 17578, 17617, 20915; no se tocó.
- **17578**: 'nos dice el génesis' (libro bíblico en minúscula) se dejó; cita del evangelio ya viene con « ».
- **29027**: Cifras '3.8 millones' y '400,000' con formato anglosajón; no se tocó.
- **29054**: Se agregó ¡ dentro del capitel: '>¡S</span>omos'. Se cambió 'Educando a Nuestro Futuro' a 'Educando a nuestro futuro' (título de encuentro; coincide con los títulos de otras entradas del blog que llevan mayúsculas). Se dejaron sin tocar: 'súper alertas', 'atisbos ver la vida con más perspectiva', 'los tiene desarrollar porque está chupado por el sistema' (frases confusas de la entrevista), 'Tranquilos y atentos como una rana' (título de libro sin comillas ni cursiva), voseo dentro de la entrevista (voz del entrevistado).
- **29091**: Sin cambios: 'de mil y un maneras' (concordancia, se dejó); no se detectaron otros errores.
- **10366**: Evangelio de Lucas con comillas mezcladas (“ ... .» ... «Denles ...”): las conversiones globales dejan « » correctos aunque el punto quede dentro de la primera cita.
- **13375**: Poema atribuido a Martha Medeiros; 'brasilera' admitido, no se tocó.
- **29117**: Cita de Helen Keller en blockquote con raya '—Helen Keller' pegada tras comilla: se cambió solo la comilla.
- **29130**: Bio de Hugo Mujica 'alguno de sus libros han sido publicados' (concordancia); no se tocó.
- **29138**: 'nació hace 4.603 billones de años' (la edad del Sol son 4.600 millones de años; 'billones' parece error de la autora), no se tocó. El recuadro final de la autora dice 'Puedes inscribirte escribiendo a...' (texto de la columnista, no de la Fundación); se dejó sin voseo.
- **29164**: Traducción de Eckhart Tolle: se dejaron 'a menos de que' y 'todo que ver'. Cambios hechos: comillas rectas a « », aún/aun, tan sólo y errata 'Echkart'.
- **18268**: Evangelio con cita anidada: se dejó 'Cuídalo, ... volver' con comillas inglesas “ ” dentro de la cita exterior « » (no se usó 'todas' en esta entrada por eso).
- **29240**: Cita de la Fundación Claudio Naranjo en español peninsular ('os queremos', 'tengáis'): no se tocó (cita de otro autor).
- **18327**: Bio de Hugo Mujica 'alguno de sus libros han sido publicados' (concordancia); no se tocó.
- **29345**: Evangelio con comillas simples anidadas ‘ ’ convertidas a “ ” después de las « » (último reemplazo).
- **29351**: Texto con mayúsculas jungianas ('Arquetipos del Alma', 'Mediadores', 'Mundo Interno', 'Consciente', 'Inconsciente', 'Sagrado', 'Misterio'): se dejaron salvo 'Psicología analítica'. Nombres de películas en inglés y 'Directores: Josh and Rebecca Tickell' se dejaron.
- **29409**: Prólogo de Javier Melloni: «de improvisto» (sería «de improviso») y nombre «Jose» sin tilde; no se tocaron por ser texto de autor.
- **29430**: Entrevista: «euducer» (probable «educere»), «Está comprobada que» y otras construcciones del entrevistado; no se tocaron.
- **29452**: «¿Qué piensas al respecto?» queda sin voseo por ser artículo traducido de Lisa Bennett (Gratefulness.org); si se lo considera texto de la Fundación sería «¿Qué pensás al respecto?».
- **18589**: El pasaje del Evangelio no tenía comilla de apertura (antes de «No temas») ni de cierre (tras «mucho más.»); se agregaron « y ». Revisar. «Vivir Agradecidosistrador» es un reemplazo automático erróneo de «administrador».
- **29502**: Artículo de Jack Kornfield (traducción): se dejó «recuerda» y «Siéntate. Quédate quieto» sin voseo. El ¿ de «¿Qué vemos...?» se puso dentro del span de la capitular (queda «¿Q» grande); revisar el aspecto.
- **29538**: «Eneagrama» pasado a minúscula en dos usos comunes (RAE); se dejó «Feel e-learning» y el título del seminario. Revisar si se prefiere mantenerlo como nombre propio.
- **29558**: Excerpt: «los incendios que hoy la están destruyendo es un asunto» (concordancia, sería «son un asunto»); no se tocó.
- **29598**: Se dejaron las comillas simples de la glosa ‘ser nacido’ o ‘nacer’ (uso normativo para significados).
- **29634**: Texto de Bert Hellinger en tuteo («te», «tú», «dejas»); no se tocó por ser texto de autor/traducción. Hay un </em> suelto en el HTML (sin <em> de apertura).
- **29667**: Se dejaron «N°2» y «N°35» (sería «n.º»), «Gestión Educativa y Liderazgo Pedagógico» y los nombres de programas con mayúsculas. Frase de Mani «Me brillan los ojos...» sin cambios.
- **29733**: Entrada modificada el 2026-11-12T23:56:50 (muy reciente); el bloque del video (div vacío) parece haber perdido el embed. Revisar.
- **30764**: Cierre de raya tras paréntesis «de Asís) — buscaron» (espacio antes de la raya): no se tocó por no poder confirmar el carácter exacto del espacio. «transcendencia» se dejó (variante admitida).
- **30756**: Se dejó «Ser Más Nosotros» (nombre de proyecto) con mayúsculas.
- **30746**: Se dejó «Enciende una Vela» (nombre de sección del sitio) con mayúscula.
- **30719**: Los consejos están en tuteo («permanece», «disfruta», «haz») y son texto atribuido al Hermano David; no se pasaron a voseo por ser su texto/traducción. Si se los considera texto de la Fundación habría que voseizarlos.
- **30655**: Entrada modificada el 2026-11-12T19:20:58 (muy reciente). El prólogo de Daniel J. Siegel («deberías», «tu experiencia») queda sin voseo por ser cita.
- **30650**: «y aún conocemos» (podría ser «y aun conocemos») y «transcendiéndose» (variante admitida) no se tocaron.
- **30622**: 'Educando a Nuestro Futuro' (nombre de programa, 3 veces) se dejó con mayúsculas como nombre propio. / 'Martin Luther King, jr.' se dejó tal cual.
- **30605**: 'lo que denunciaron padeciendo el precio' (poema de Mujica) podría ser 'los que'; no se toca.
- **30591**: 'se trasparenta' es variante admitida; no se cambia. 'dentro mío' en la cita de Camus (30585) no se cambia. / Texto de Mujica: se corrigió 'Éste', 'sólo', 'sacrifico' y mayúsculas iniciales; el resto de la poesía intacto.

## Por entrada

| id | Título | Campo | Reemplazos | Por motivo |
|---|---|---|---|---|
| 807 | Una revolución de autoridad | content | 9 | acento 4, forma 2, tipeo 3 |
| 1060 | ¡Quítate los zapatos! | content | 13 | acento 8, forma 2, mayuscula 1, puntuacion 2 |
| 1056 | Reflexiones sobre la verdad | content | 10 | acento 2, forma 3, mayuscula 3, tipeo 2 |
| 1414 | Religión y Espiritualidad (con el Rabino Bergman) | title+content | 2 | mayuscula 2 |
| 1424 | La Gratitud (con el Rabino Bergman) | title+content | 2 | mayuscula 2 |
| 1428 | El futuro de la espiritualidad (con Hugo Mujica) | content | 2 | forma 2 |
| 1427 | El sentido de la vida (con Hugo Mujica) | content | 2 | forma 2 |
| 14563 | Hacia un nuevo encuentro de religión, ciencia y espiritualidad | content | 10 | forma 5, mayuscula 3, puntuacion 1, voseo 1 |
| 2599 | La revolución cristiana | content | 4 | forma 3, mayuscula 1 |
| 1667 | El momento presente | content | 6 | forma 2, mayuscula 1, puntuacion 1, voseo 2 |
| 1672 | La reencarnación | content | 7 | forma 6, mayuscula 1 |
| 1682 | Entrevista en Claves para un Mundo Mejor | content | 3 | forma 2, mayuscula 1 |
| 1688 | La gratitud y el Ahora | content | 2 | forma 2 |
| 2089 | Raíces más profundas en el amor | content | 1 | mayuscula 1 |
| 2166 | ¡Feliz Año Nuevo! | content | 3 | acento 1, forma 1, mayuscula 1 |
| 6561 | Conferencia de Br. David en el TED | content | 5 | forma 2, mayuscula 3 |
| 2349 | Palabras sobre la oración | content | 15 | acento 11, forma 2, puntuacion 1, tipeo 1 |
| 6523 | Presentación del libro &#8220;La música del silencio&#8221; | title+content | 11 | acento 1, forma 4, mayuscula 5, puntuacion 1 |
| 6520 | Ya está disponible el libro "La música del silencio" | title+content | 8 | acento 1, forma 4, mayuscula 2, voseo 1 |
| 22339 | El arte y lo sagrado (continuación) | content | 17 | acento 2, forma 3, puntuacion 11, tipeo 1 |
| 2782 | El arte y lo sagrado | content | 33 | forma 4, puntuacion 28, tipeo 1 |
| 6499 | Asociación Vivir Agradecidos | - | 0 |  |
| 6493 | Retiro en Buenos Aires, primera conferencia | content | 3 | forma 2, mayuscula 1 |
| 6491 | ¡Gracias, Francisco! | content | 6 | forma 3, mayuscula 2, voseo 1 |
| 6489 | Retiro en Buenos Aires, segunda conferencia | content | 7 | acento 2, forma 4, mayuscula 1 |
| 6462 | Las religiones se unen para erradicar la esclavitud y la trata de personas | content | 7 | forma 2, puntuacion 1, tipeo 4 |
| 6460 | Retiro en Buenos Aires, tercera conferencia | content | 8 | acento 4, forma 2, mayuscula 1, tipeo 1 |
| 3280 | Un pálido punto azul | content | 6 | acento 1, forma 4, mayuscula 1 |
| 6458 | Crean mapa interactivo que muestra los conflictos ecológicos del mundo | content | 6 | forma 4, mayuscula 1, voseo 1 |
| 3428 | Mi visión del mundo | content | 5 | acento 2, forma 2, mayuscula 1 |
| 3546 | Acerca del miedo y el fundamentalismo | content | 5 | acento 1, forma 3, mayuscula 1 |
| 12650 | Tres pasos para ser feliz | content | 1 | tipeo 1 |
| 3704 | "Al tercer día resucitó de entre los muertos" | title+content | 11 | acento 3, forma 5, mayuscula 3 |
| 3878 | Escuchar la voz de Dios | content | 4 | forma 3, mayuscula 1 |
| 6450 | Immaculée Ilibagiza visita próximamente Sudamérica | content | 1 | voseo 1 |
| 6448 | ¡Lo logramos! | content | 8 | acento 2, forma 1, mayuscula 2, puntuacion 1, tipeo 2 |
| 4605 | Aliento dentro de cada aliento | content | 12 | acento 1, forma 11 |
| 4798 | La práctica de la alegría | content | 11 | acento 4, forma 4, mayuscula 1, puntuacion 1, tipeo 1 |
| 6442 | Semillas al viento | content | 7 | forma 4, mayuscula 2, voseo 1 |
| 21724 | El ego y nuestro verdadero Ser | content | 6 | acento 1, forma 2, mayuscula 1, puntuacion 1, voseo 1 |
| 21723 | Fe, esperanza y amor | content | 10 | acento 2, forma 4, mayuscula 1, tipeo 2, voseo 1 |
| 21722 | Qué, por qué, cómo | content | 12 | acento 1, forma 2, mayuscula 2, puntuacion 1, tipeo 5, voseo 1 |
| 26070 | Detenernos, mirar, actuar | content | 5 | acento 2, mayuscula 1, tipeo 1, voseo 1 |
| 5086 | El origen de las religiones | content | 17 | acento 1, forma 13, mayuscula 1, tipeo 2 |
| 4992 | Detenerse&#8230; y luego seguir | content | 13 | acento 3, forma 4, mayuscula 2, puntuacion 3, tipeo 1 |
| 5174 | Entrevista al hemano David | content+title | 20 | forma 16, mayuscula 1, tipeo 3 |
| 11681 | Naturaleza divina y humana | content | 2 | forma 2 |
| 5229 | Simples como el pan, humanas como el hambre | content | 5 | forma 4, tipeo 1 |
| 5334 | La barca divina | content | 5 | forma 3, puntuacion 1, tipeo 1 |
| 5391 | ¿Cómo aceptar el suicidio? | content | 9 | forma 4, mayuscula 2, tipeo 3 |
| 5480 | El dolor derriba todas las barreras | content | 6 | forma 2, mayuscula 1, puntuacion 1, tipeo 2 |
| 5689 | Descender para llegar a Dios | content | 8 | acento 1, forma 4, tipeo 3 |
| 5810 | Mano a mano con Pedro Aznar | content | 5 | acento 1, forma 2, mayuscula 1, tipeo 1 |
| 5874 | Depender de quien me necesita | content | 5 | forma 2, mayuscula 1, tipeo 2 |
| 5951 | Celebrar la diferencia | content | 4 | forma 2, mayuscula 1, tipeo 1 |
| 6017 | El sentido de la música | content | 5 | acento 1, forma 2, mayuscula 2 |
| 6036 | Una comunidad de perdón | content | 7 | forma 2, mayuscula 1, tipeo 4 |
| 6103 | El abrazo divino | content | 3 | forma 2, tipeo 1 |
| 6432 | Cine para el alma | content | 11 | acento 4, forma 2, mayuscula 2, puntuacion 1, tipeo 1, voseo 1 |
| 6243 | Generosidad en abundancia | content | 5 | forma 4, tipeo 1 |
| 6263 | Shaná Tová 5775 | content | 4 | forma 2, mayuscula 1, puntuacion 1 |
| 6271 | Es hora de actuar | content | 6 | forma 3, mayuscula 2, puntuacion 1 |
| 6295 | La sonrisa interior | content | 3 | forma 2, puntuacion 1 |
| 6322 | Reconocer nuestra dependencia | content | 7 | forma 4, tipeo 3 |
| 6479 | Iom Kipur, día del perdón | content | 5 | forma 4, tipeo 1 |
| 6511 | ¿Qué hago cuando no hago nada? | content | 9 | acento 2, forma 2, mayuscula 3, tipeo 2 |
| 6602 | Poseer fecundando, fecundar entregando | content | 8 | forma 4, tipeo 4 |
| 6667 | Tiempo de reverdecer | content | 7 | acento 2, forma 3, puntuacion 2 |
| 6686 | Un discurso memorable | content | 7 | acento 3, forma 2, mayuscula 1, tipeo 1 |
| 6701 | Los dos banquetes | content | 14 | acento 1, forma 12, tipeo 1 |
| 6760 | Dar al César y a Dios | content | 6 | forma 3, puntuacion 1, tipeo 2 |
| 6796 | Jornada de meditación cristiana | content | 6 | forma 3, mayuscula 1, tipeo 1, voseo 1 |
| 6827 | Amor y temor | content | 7 | acento 2, forma 2, tipeo 3 |
| 6870 | Trabajo y ocio | content | 8 | acento 6, forma 2 |
| 22174 | Trabajo y ocio (continuación) | content | 4 | acento 2, forma 2 |
| 6932 | A cada instante es el juicio | content | 8 | acento 1, forma 4, puntuacion 1, tipeo 2 |
| 6947 | Aprender de la adversidad | content | 2 | mayuscula 2 |
| 6967 | El arte de disfrutar | content | 3 | mayuscula 1, puntuacion 1, voseo 1 |
| 6998 | Presentación del libro "Celebration" | title+content | 5 | forma 3, mayuscula 2 |
| 7034 | Lo peor del cielo | content | 4 | forma 2, tipeo 2 |
| 7189 | Adivinar derroteros | content | 3 | puntuacion 2, tipeo 1 |
| 7222 | Talleres gratuitos | content | 2 | forma 2 |
| 7396 | El ego y el verdadero Ser | content | 4 | acento 1, forma 2, puntuacion 1 |
| 7394 | El amor | content | 3 | forma 2, tipeo 1 |
| 7392 | La fe y la esperanza | content | 4 | acento 2, forma 2 |
| 7289 | Uniendo partes | content | 19 | forma 2, mayuscula 1, puntuacion 7, tipeo 2, voseo 7 |
| 7311 | ¡Gracias! | content | 11 | forma 7, mayuscula 4 |
| 7390 | Las preguntas ¿Qué? ¿Cómo? | content | 9 | acento 1, forma 2, puntuacion 1, tipeo 5 |
| 7385 | La pregunta ¿Por qué? | content | 5 | forma 2, mayuscula 2, tipeo 1 |
| 7362 | Las lecciones de lo imposible | content | 2 | acento 1, puntuacion 1 |
| 7380 | Detenernos, mirar, actuar | content | 6 | acento 2, forma 2, mayuscula 1, tipeo 1 |
| 7490 | Celebrar la voz | content | 4 | forma 1, puntuacion 1, tipeo 2 |
| 7503 | Volver a pertenecer | content | 4 | forma 2, puntuacion 1, tipeo 1 |
| 7551 | Uniendo partes - Segundo encuentro | title+content | 10 | acento 1, forma 2, mayuscula 1, puntuacion 2, tipeo 1, voseo 3 |
| 7633 | Uniendo partes - Tercer encuentro | title+content | 14 | forma 2, mayuscula 2, puntuacion 1, tipeo 2, voseo 7 |
| 7722 | Uniendo partes - Cuarto encuentro | title+content | 18 | acento 1, forma 3, mayuscula 1, puntuacion 1, tipeo 1, voseo 11 |
| 7800 | ¡Felices Fiestas! | content | 4 | forma 2, mayuscula 2 |
| 7871 | El alma de la Navidad | content | 5 | forma 2, mayuscula 2, tipeo 1 |
| 7887 | Cantar para estar plenamente vivos | content | 9 | acento 2, forma 3, mayuscula 2, tipeo 2 |
| 7928 | La importancia de decir "¡Gracias!" | title+content | 3 | forma 3 |
| 7956 | Segundo encuentro de Vivir Agradecidos | content | 2 | acento 1, mayuscula 1 |
| 7988 | Viaje a las estrellas | - | 0 |  |
| 8052 | Lo que el viento traerá | content | 3 | forma 2, tipeo 1 |
| 8095 | Acerca del fundamentalismo | content | 6 | forma 5, mayuscula 1 |
| 8121 | El peligro de una única historia | content | 7 | forma 7 |
| 8135 | ¿Hay otras opciones? | content | 8 | forma 3, mayuscula 3, puntuacion 1, tipeo 1 |
| 8159 | Otra mirada a las raíces del terrorismo | content | 1 | mayuscula 1 |
| 8180 | Aún así, gratitud | content+title | 7 | acento 2, forma 2, mayuscula 3 |
| 8288 | Día de la No Violencia y la Paz | content | 1 | forma 1 |
| 8354 | Los riesgos del "bypass espiritual" | content+title | 8 | forma 5, puntuacion 2, tipeo 1 |
| 8438 | Un año esencial | content | 1 | voseo 1 |
| 8550 | Medio plano de un botín | content | 2 | forma 2 |
| 8585 | De mi propia vida | content | 2 | forma 2 |
| 8644 | ¡Gracias! | content | 6 | forma 2, mayuscula 1, puntuacion 1, voseo 2 |
| 8834 | Una plenitud examinada | content | 9 | acento 1, forma 6, mayuscula 1, tipeo 1 |
| 8926 | Fotos del encuentro espiritual 2015 | content | 3 | forma 1, voseo 2 |
| 8930 | Sumario del encuentro espiritual 2015 | content | 7 | acento 1, forma 2, mayuscula 1, puntuacion 1, tipeo 1, voseo 1 |
| 8946 | Encuentro de Espiritualidad 2015 | content | 2 | forma 1, tipeo 1 |
| 9093 | Amor y obediencia | content | 9 | acento 4, forma 3, mayuscula 1, voseo 1 |
| 9020 | La religión del corazón | content | 6 | acento 1, forma 3, tipeo 1, voseo 1 |
| 9050 | Retiro de Semana Santa | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 9133 | Hacernos humanos | content | 2 | forma 2 |
| 9181 | Día internacional de los bosques | content | 3 | mayuscula 1, tipeo 2 |
| 9203 | Vivir el otoño | content | 3 | forma 2, tipeo 1 |
| 9243 | Una plenitud examinada: Material del retiro | content+title | 4 | mayuscula 1, voseo 3 |
| 9244 | Satisfacción con el pasado (1) | content | 5 | forma 2, voseo 3 |
| 9329 | El camino hacia la Pascua | content | 15 | acento 1, forma 8, mayuscula 3, tipeo 3 |
| 9384 | La espiritualidad aquí, en la tierra | content | 5 | forma 3, tipeo 1, voseo 1 |
| 9425 | Satisfacción con el pasado (2) | content | 6 | forma 3, voseo 3 |
| 9450 | Pascuas y Pesaj | content | 3 | acento 1, forma 2 |
| 9460 | Nueva y eterna creación | content | 5 | forma 2, mayuscula 1, tipeo 2 |
| 9485 | El Ahora que nunca muere | content | 13 | forma 2, mayuscula 6, puntuacion 5 |
| 9511 | Satisfacción con el pasado (3) | content | 5 | forma 2, voseo 3 |
| 9550 | Padre de nuestra esperanza | content | 10 | acento 1, forma 4, mayuscula 2, puntuacion 1, tipeo 2 |
| 9583 | Debe ser un error… | content | 4 | forma 2, mayuscula 1, tipeo 1 |
| 9601 | Disfrutar las alegrías del presente | content | 5 | forma 2, voseo 3 |
| 9625 | En camino | content | 7 | acento 3, forma 2, tipeo 2 |
| 9670 | Disfrutar las alegrías del presente (2) | content | 6 | acento 1, forma 2, voseo 3 |
| 9705 | Cordero y Pastor | content | 7 | acento 1, forma 2, mayuscula 2, tipeo 2 |
| 9690 | La casa de la esperanza | content | 12 | acento 5, forma 3, mayuscula 1, tipeo 3 |
| 9739 | Ángeles y animales | content | 3 | forma 2, tipeo 1 |
| 9764 | Centinelas del mañana | content | 4 | forma 2, voseo 2 |
| 9792 | Frutos que se entregan | content | 6 | acento 1, forma 2, tipeo 3 |
| 9694 | Vivir con pasión | content | 4 | forma 2, tipeo 1, voseo 1 |
| 9817 | Agradecer en momentos difíciles | content | 5 | acento 2, forma 2, mayuscula 1 |
| 9860 | Acompañar en el Buen Morir | content+title | 6 | forma 2, mayuscula 3, voseo 1 |
| 9880 | ¿Podemos recuperar lo sagrado? | content | 8 | acento 1, forma 5, tipeo 2 |
| 9898 | Dos caminos, una verdad | content | 4 | forma 4 |
| 10016 | El precio de la plenitud | content | 6 | acento 1, forma 5 |
| 10064 | Primer Encuentro de Felicidad | content+title | 14 | forma 2, mayuscula 10, tipeo 1, voseo 1 |
| 10115 | La Ascensión | content | 5 | acento 1, forma 2, tipeo 2 |
| 10133 | La gratitud como ética global | content | 5 | forma 4, mayuscula 1 |
| 10195 | Espíritu vivificante | content | 5 | acento 1, forma 2, tipeo 2 |
| 10220 | La felicidad: tras las huellas del amor | content | 3 | forma 2, mayuscula 1 |
| 10268 | Sesenta años de votos religiosos | content | 3 | forma 2, mayuscula 1 |
| 10282 | A imagen de la Trinidad | content | 5 | forma 2, tipeo 3 |
| 10292 | Un buen equilibrio | content | 9 | acento 4, forma 2, mayuscula 2, tipeo 1 |
| 10354 | "Yo no fui matada" | content+title | 5 | acento 1, forma 4 |
| 10326 | Peligro de incendio | content | 5 | forma 2, puntuacion 2, tipeo 1 |
| 10384 | ¿Cómo rezamos? | content | 4 | forma 2, mayuscula 2 |
| 10410 | La gratitud nos hace humildes | content | 5 | forma 2, mayuscula 1, tipeo 2 |
| 10209 | Honrar tu cicatriz | content | 6 | forma 2, puntuacion 2, voseo 2 |
| 10593 | Una espiritualidad en común | content | 6 | acento 1, forma 2, mayuscula 2, tipeo 1 |
| 10615 | Manifiesto | - | 0 |  |
| 10645 | Cuidemos nuestra casa | content | 10 | acento 1, forma 2, mayuscula 5, tipeo 1, voseo 1 |
| 10673 | Recibir la noche oscura | content | 7 | acento 1, forma 2, puntuacion 2, tipeo 2 |
| 23106 | El monje en nosotros, tercera parte | content | 5 | acento 1, forma 2, puntuacion 1, tipeo 1 |
| 23101 | El monje en nosotros, segunda parte | content | 6 | acento 2, forma 2, puntuacion 1, tipeo 1 |
| 10713 | El monje en nosotros | content | 8 | acento 4, forma 3, mayuscula 1 |
| 10778 | Ser inteligente | content | 2 | puntuacion 1, tipeo 1 |
| 10844 | Un lugar en el mundo | content | 8 | acento 2, forma 2, tipeo 4 |
| 10899 | ¿Damos las gracias o somos agradecidos? | content | 8 | acento 3, forma 2, mayuscula 1, puntuacion 1, tipeo 1 |
| 11072 | ¡Feliz cumpleaños, Su Santidad Dalai Lama! | content | 5 | acento 1, forma 3, tipeo 1 |
| 11117 | El alma, fervorosa y terrenal | content | 8 | acento 3, forma 3, puntuacion 2 |
| 11221 | El polvo del corazón | content | 2 | forma 2 |
| 11260 | Resiliencia | content | 3 | acento 1, mayuscula 1, puntuacion 1 |
| 11309 | Palabra hecha vida | content | 3 | forma 2, tipeo 1 |
| 11318 | El repertorio de la amistad | content | 3 | forma 2, tipeo 1 |
| 11332 | Alma y espíritu | content | 4 | forma 2, mayuscula 2 |
| 11355 | El aleteo de una mariposa | content | 6 | acento 1, forma 2, mayuscula 1, puntuacion 2 |
| 11452 | Oración por la unidad | content | 4 | acento 2, forma 1, mayuscula 1 |
| 11491 | Denles ustedes de comer | content | 6 | forma 2, tipeo 4 |
| 11505 | ¿Vivir agradecidos? Servir a los demás | content | 3 | forma 3 |
| 12460 | Cinco pasos para encontrar tu vocación | content | 10 | acento 3, forma 3, mayuscula 2, puntuacion 1, tipeo 1 |
| 23095 | El camino del corazón (continuación) | content | 7 | forma 2, mayuscula 2, tipeo 3 |
| 12018 | El camino del corazón | content | 9 | acento 1, forma 2, mayuscula 4, puntuacion 1, tipeo 1 |
| 12079 | Mito, metáfora y misterio | content | 9 | forma 4, mayuscula 5 |
| 12138 | La vida después de la guerra | content | 5 | acento 1, forma 3, mayuscula 1 |
| 12189 | Gratuidad hecha pan | content | 8 | acento 3, forma 4, tipeo 1 |
| 12209 | La vida, puro don | content | 11 | acento 1, forma 3, mayuscula 3, puntuacion 2, tipeo 2 |
| 12327 | Colaboremos con las víctimas de las inundaciones | - | 0 |  |
| 12400 | El otro y yo nos pertenecemos | content | 8 | forma 5, puntuacion 1, tipeo 1, voseo 1 |
| 12442 | El pan que nos reúne | content | 5 | acento 1, forma 2, tipeo 2 |
| 12522 | En defensa del deseo | content | 11 | forma 8, tipeo 3 |
| 12565 | “Modo Dios” | title+content | 6 | acento 2, forma 3, mayuscula 1 |
| 12735 | Obediencia, libertad y gratitud | content | 10 | acento 1, forma 8, tipeo 1 |
| 12772 | "Un enorme privilegio y una aventura" | title+content | 4 | forma 4 |
| 12747 | Sed de Ser | title+content | 7 | forma 4, mayuscula 1, tipeo 2 |
| 12798 | Siempre hay alternativas | content | 11 | acento 1, forma 4, puntuacion 5, voseo 1 |
| 12817 | Celebrar la pertenencia | content | 4 | acento 1, forma 2, mayuscula 1 |
| 12857 | ¡Effetá! | content | 3 | forma 3 |
| 12998 | La tensión de la paradoja | content | 4 | acento 2, tipeo 2 |
| 13105 | Nuestros talentos | content | 7 | acento 1, forma 2, mayuscula 1, voseo 3 |
| 13258 | Ser donación | content | 7 | forma 3, puntuacion 1, tipeo 3 |
| 13269 | Anima Film Fest | content | 19 | acento 5, forma 2, mayuscula 2, puntuacion 6, tipeo 4 |
| 13322 | Cuatro puertas a la alegría | content | 3 | forma 2, voseo 1 |
| 13417 | Colaboremos con las víctimas del terremoto | content | 5 | acento 1, forma 2, mayuscula 1, voseo 1 |
| 21898 | "Elijamos vivir en un mundo lo más justo y noble posible" (continuación) | title+content | 9 | acento 2, forma 6, mayuscula 1 |
| 13451 | &#8220;Elijamos vivir en un mundo lo más justo y noble posible&#8221; | title+content | 11 | acento 3, forma 4, mayuscula 2, puntuacion 2 |
| 13512 | Dorothy Day y Thomas Merton, íconos de nuestro tiempo | content | 9 | acento 3, forma 2, mayuscula 3, tipeo 1 |
| 13852 | The Power of the Heart | content | 4 | forma 1, tipeo 1, voseo 2 |
| 13757 | Ecología espiritual | content | 15 | acento 5, forma 6, mayuscula 1, puntuacion 1, tipeo 2 |
| 13834 | Jesús y el Mahatma Gandhi | content | 9 | forma 7, mayuscula 1, puntuacion 1 |
| 13811 | Conversaciones poco comunes – Primera parte: La paz | content | 4 | forma 2, mayuscula 1, tipeo 1 |
| 14129 | Conversaciones poco comunes – Segunda parte: La gratitud y el presente | content | 4 | forma 2, mayuscula 1, tipeo 1 |
| 14179 | Conversaciones poco comunes – Tercera parte: Desapego, amor y comprensión | content | 7 | acento 3, forma 2, mayuscula 1, tipeo 1 |
| 20892 | Conversaciones poco comunes – Cuarta parte: Mindfulness | content | 2 | forma 2 |
| 20893 | Conversaciones poco comunes – Quinta parte: Recuerdos de Martin Luther King | content | 5 | forma 4, mayuscula 1 |
| 13874 | La historia cósmica | content | 13 | forma 2, mayuscula 8, puntuacion 1, tipeo 2 |
| 13932 | La gratitud hacia nuestros ancestros | - | 0 |  |
| 13948 | Maitri: el agradecimiento a sí mismo | - | 0 |  |
| 13967 | Talleres para una vida agradecida | content | 5 | forma 2, mayuscula 3 |
| 13986 | ¿Qué es la mitología personal? | content | 5 | forma 3, puntuacion 1, tipeo 1 |
| 14073 | Poder y servicio | content | 6 | forma 2, puntuacion 1, tipeo 3 |
| 14085 | ¡Cupos completos! | content | 5 | forma 2, mayuscula 3 |
| 14119 | La fuerza transformadora del sufrimiento | - | 0 |  |
| 14154 | Cambiar al otro | content | 4 | forma 4 |
| 14238 | ¡Gracias! | content | 3 | tipeo 1, voseo 2 |
| 14294 | Las paradojas de la felicidad | content | 9 | acento 4, forma 3, tipeo 2 |
| 14319 | Santidad añorada y temida | content | 6 | acento 2, forma 2, tipeo 2 |
| 14329 | Celebrar la Vida | title+content | 2 | acento 1, mayuscula 1 |
| 14407 | La felicidad de un país | content | 8 | acento 2, forma 4, mayuscula 2 |
| 14439 | Monacato interiorizado: una experiencia común | content | 8 | acento 2, forma 3, puntuacion 1, tipeo 2 |
| 14459 | Nuestros miedos más profundos | content+excerpt | 4 | forma 4 |
| 14500 | Invictus | content+excerpt | 5 | acento 1, forma 4 |
| 14519 | Dar como Dios da | content+excerpt | 8 | acento 2, forma 3, puntuacion 1, tipeo 2 |
| 14534 | La promesa de la Nueva Era | content+excerpt | 20 | acento 2, forma 7, mayuscula 4, puntuacion 2, tipeo 5 |
| 14587 | Con las alas del alma | content+excerpt | 4 | forma 4 |
| 14631 | Primer Encuentro Junguiano | content+excerpt+title | 12 | forma 4, mayuscula 5, puntuacion 2, voseo 1 |
| 14642 | Encuentro con Dios a través de los sentidos | content | 9 | acento 2, forma 2, mayuscula 1, tipeo 4 |
| 14682 | Día Internacional de la Tolerancia | content | 6 | forma 4, mayuscula 1, tipeo 1 |
| 20894 | La vida es como un espejo | content | 2 | forma 2 |
| 20896 | Los inocentes no tienen bandera | - | 0 |  |
| 20895 | Unidad en la diversidad | content | 6 | forma 3, mayuscula 3 |
| 20897 | Cuando el mundo duele | content | 4 | acento 1, forma 2, mayuscula 1 |
| 20899 | Corresponsabilidad y agradecimiento ante la Creación | content | 12 | acento 5, forma 3, mayuscula 1, puntuacion 1, tipeo 2 |
| 20900 | El desafío de la humildad | content | 9 | acento 1, forma 5, puntuacion 2, voseo 1 |
| 20902 | Diez claves para entender lo que se decide en la Cumbre del Clima de París | content | 9 | acento 1, forma 2, mayuscula 1, puntuacion 3, tipeo 2 |
| 20904 | Un estudio muestra que la gratitud fortalece el amor | content | 6 | forma 4, mayuscula 1, tipeo 1 |
| 14976 | El regalo de Madiba | content | 14 | acento 3, forma 5, mayuscula 2, puntuacion 3, tipeo 1 |
| 20906 | Dios entrañablemente ilusionado | content | 7 | acento 6, tipeo 1 |
| 20905 | La verdadera conversión | content | 3 | forma 2, tipeo 1 |
| 20908 | Los Diez Mandamientos de la sustentabilidad | content+title | 5 | acento 1, mayuscula 3, tipeo 1 |
| 20909 | De todas maneras | content | 9 | forma 3, mayuscula 5, tipeo 1 |
| 20907 | La canción de los tilos | content | 5 | acento 2, forma 2, puntuacion 1 |
| 20910 | ¿Qué debemos hacer? | content | 5 | forma 2, tipeo 3 |
| 20911 | Un regalo para estas Fiestas | content | 8 | acento 2, forma 3, mayuscula 1, voseo 2 |
| 20912 | Celebrar con los que ya no están | content | 6 | acento 1, forma 4, voseo 1 |
| 15390 | Un pesebre, una noche y una estrella | content | 3 | forma 2, tipeo 1 |
| 15433 | De eternidad y momentos | content | 9 | acento 2, forma 2, mayuscula 1, puntuacion 1, tipeo 3 |
| 15559 | Itinerarios de meditación: descubriendo el propio camino | content | 23 | acento 10, forma 3, mayuscula 6, puntuacion 1, tipeo 3 |
| 15609 | Arquetipos: los personajes que nos habitan | content | 8 | acento 1, forma 5, tipeo 2 |
| 15657 | Cuando la gratitud parece falsedad | content | 5 | acento 1, forma 4 |
| 23743 | Redescubrir nuestros sentidos (continuación) | content | 10 | acento 7, forma 3 |
| 15690 | Redescubrir nuestros sentidos | content | 18 | acento 14, forma 3, tipeo 1 |
| 15744 | La vid, el vino y el escanciador | content | 5 | forma 2, mayuscula 2, puntuacion 1 |
| 15769 | ¿Existen los milagros? | content | 3 | forma 1, tipeo 1, voseo 1 |
| 15857 | La sacramentalidad del momento | content | 15 | acento 4, forma 3, mayuscula 4, puntuacion 2, tipeo 2 |
| 24050 | Nueve formas de no hablar de Dios (continuación) | content | 5 | acento 1, forma 2, mayuscula 1, tipeo 1 |
| 15944 | Nueve formas de no hablar de Dios | content | 6 | acento 2, forma 2, mayuscula 1, tipeo 1 |
| 15999 | El viaje del héroe | content | 5 | forma 3, puntuacion 1, voseo 1 |
| 16010 | El deseo más ardiente | content | 3 | forma 3 |
| 16044 | El arte de renacer | content | 3 | acento 1, forma 2 |
| 16109 | Autocuidado consciente | content | 9 | acento 2, forma 5, tipeo 1, voseo 1 |
| 16138 | Ser templanza | content | 3 | forma 2, tipeo 1 |
| 16195 | Encarnar la transfiguración | content | 4 | forma 2, tipeo 2 |
| 16203 | El viaje de tu vida | content | 9 | acento 1, forma 3, puntuacion 3, tipeo 2 |
| 16232 | A propósito de la inteligencia espiritual | content | 12 | acento 6, forma 2, mayuscula 2, puntuacion 1, tipeo 1 |
| 16315 | Tu voz, tu instrumento | content | 1 | voseo 1 |
| 16339 | ¿Sirve enojarse? | content | 2 | forma 2 |
| 16362 | Ser semejante | content | 5 | acento 1, forma 3, tipeo 1 |
| 16419 | El camino de vuelta a casa | content | 1 | forma 1 |
| 16454 | Vivir es un oficio | content | 7 | acento 3, forma 2, mayuscula 1, tipeo 1 |
| 16499 | Agradecidos a pesar del dolor | content | 8 | acento 1, forma 2, mayuscula 4, voseo 1 |
| 16534 | Mujer | content | 2 | forma 2 |
| 22927 | La naturaleza y la intuición poética (continuación) | content | 7 | acento 2, forma 3, mayuscula 1, tipeo 1 |
| 16610 | La naturaleza y la intuición poética | content | 5 | acento 1, forma 2, mayuscula 1, tipeo 1 |
| 15906 | Próxima visita a Sudamérica | content | 2 | mayuscula 1, voseo 1 |
| 16699 | Abandonarse | content | 8 | acento 3, forma 4, tipeo 1 |
| 16731 | Doce pasos para simplificar tu vida | - | 0 |  |
| 16766 | La naturaleza, nuestro viejo hogar | content | 6 | acento 2, forma 2, puntuacion 1, tipeo 1 |
| 16870 | Soltar, morir, renacer | content | 10 | forma 7, tipeo 3 |
| 16908 | Amor universal: lo insólito de una cena | content | 7 | acento 4, forma 2, mayuscula 1 |
| 16920 | Integrar la sombra | content | 5 | acento 1, forma 3, tipeo 1 |
| 16946 | Inconmensurable entrega | content | 7 | forma 2, mayuscula 2, tipeo 3 |
| 16957 | Plenilunio de Pascua | content | 6 | acento 1, forma 2, mayuscula 2, puntuacion 1 |
| 16971 | Celebrar la eternidad de la vida | content | 6 | forma 4, tipeo 2 |
| 16990 | A cielo abierto | content | 2 | forma 2 |
| 17057 | Liberar lo condicionado | content | 6 | forma 2, mayuscula 2, puntuacion 1, voseo 1 |
| 17075 | Esperanza | content | 3 | forma 2, tipeo 1 |
| 17138 | El árbol amarillo | content | 7 | acento 3, forma 3, voseo 1 |
| 17179 | El hermano David en Colombia | content+title | 6 | forma 2, mayuscula 2, tipeo 2 |
| 17221 | Desiderata | content | 3 | acento 1, forma 2 |
| 17232 | Empezar por uno mismo | content | 11 | acento 2, forma 5, puntuacion 1, tipeo 3 |
| 17260 | Tu pensamiento y tú | content | 3 | acento 1, forma 2 |
| 17338 | El hermano David junto a Anslem Grün | content+title | 9 | forma 4, mayuscula 4, tipeo 1 |
| 17273 | Próximamente: Celebración de la Gratitud | content+title | 4 | mayuscula 3, voseo 1 |
| 17369 | Seres en red: somos un archipiélago | content | 10 | acento 2, forma 3, mayuscula 5 |
| 17501 | Empoderarse | content | 2 | tipeo 2 |
| 17590 | Entregarse como agradecimiento | content | 5 | acento 1, forma 1, tipeo 3 |
| 17714 | Arreglar el mundo | content | 6 | acento 2, forma 3, puntuacion 1 |
| 17765 | Vivamos con asombro | content | 6 | acento 4, forma 2 |
| 20916 | Pan que se entrega | content | 6 | forma 2, mayuscula 1, puntuacion 1, tipeo 2 |
| 17855 | Dejarse vivir | content | 6 | acento 3, forma 1, mayuscula 2 |
| 17945 | Erich Fromm y el Budismo Zen | content+title | 8 | acento 1, forma 3, mayuscula 3, puntuacion 1 |
| 17978 | La indiferencia | content | 3 | forma 2, tipeo 1 |
| 18109 | Desdramatizar: Amar al humor | content+title | 7 | forma 4, mayuscula 1, puntuacion 2 |
| 18136 | El único poder | content | 4 | forma 3, mayuscula 1 |
| 18163 | Una Presencia omnipresente | content+title | 10 | forma 4, mayuscula 2, puntuacion 1, tipeo 3 |
| 18194 | ¡Mujeres en ronda! | content | 1 | acento 1 |
| 17691 | &#8220;Cada momento es un regalo totalmente gratis&#8221; | content+title | 6 | forma 4, mayuscula 1, voseo 1 |
| 18211 | Fecundidad en cada espera | content | 3 | acento 3 |
| 18233 | Salir de la caverna | content | 7 | forma 3, mayuscula 3, puntuacion 1 |
| 18276 | El monasterio más arduo | content | 6 | acento 1, forma 4, puntuacion 1 |
| 18302 | El otro | content | 4 | forma 3, tipeo 1 |
| 18341 | Día del Pequeño Gran Gesto | content | 5 | forma 3, puntuacion 1, voseo 1 |
| 18350 | Las preguntas de la vida | content | 17 | acento 2, forma 9, mayuscula 3, tipeo 3 |
| 18389 | Meditar caminando | content | 5 | forma 2, mayuscula 2, tipeo 1 |
| 18428 | El lecho de Procusto | content | 5 | acento 1, forma 3, tipeo 1 |
| 18541 | ¡Perdón por tanta crueldad! | content | 6 | forma 2, mayuscula 4 |
| 18521 | Gente polinizando gente | content | 6 | forma 2, mayuscula 1, puntuacion 2, tipeo 1 |
| 18562 | El Sembrador | content | 9 | acento 3, forma 3, puntuacion 3 |
| 18569 | Reconocer la interioridad | content | 4 | acento 2, forma 2 |
| 18598 | Detrás de la máscara | content | 11 | acento 7, forma 3, tipeo 1 |
| 18620 | "Nunca hay que rendirse" | content+title | 4 | forma 3, tipeo 1 |
| 18648 | La rica filosofía de los niños | content | 7 | acento 3, forma 4 |
| 18677 | Elogio de la meditación | content | 4 | forma 3, mayuscula 1 |
| 18696 | Cuando solo cabe ser testigos | content | 5 | acento 1, forma 2, mayuscula 1, puntuacion 1 |
| 18723 | Día Mundial de la Asistencia Humanitaria | content | 4 | mayuscula 3, puntuacion 1 |
| 18748 | Una experiencia de cambio de vida | content | 1 | mayuscula 1 |
| 18817 | Atender la vida | content | 7 | acento 3, forma 1, mayuscula 2, tipeo 1 |
| 18792 | La vida como práctica | content | 7 | forma 2, puntuacion 1, tipeo 4 |
| 18849 | Espiritualidad ascendente y descendente | content | 6 | acento 2, forma 3, tipeo 1 |
| 18884 | Para reflexionar con la Madre Teresa | content | 5 | forma 2, mayuscula 2, tipeo 1 |
| 18903 | Yo y Tú | content | 5 | forma 3, mayuscula 1, puntuacion 1 |
| 18918 | Psicología del Eneagrama | content+title | 3 | forma 1, mayuscula 1, voseo 1 |
| 18958 | Ikigai | content | 6 | acento 1, forma 3, mayuscula 1, voseo 1 |
| 18987 | ¿Qué le ocurre a nuestra cultura? | content | 3 | forma 2, mayuscula 1 |
| 19046 | Día Mundial Sin Automóvil | content | 1 | voseo 1 |
| 19007 | Un itinerario espiritual en la escuela | content | 29 | acento 9, forma 3, mayuscula 12, puntuacion 1, tipeo 4 |
| 18928 | Rescatemos nuestro Mediterráneo | content | 4 | forma 2, mayuscula 2 |
| 18738 | Premio Investigación en Ciencia y Espiritualidad | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 19090 | Por qué crees que tienes razón, aunque estés equivocado | content | 4 | forma 2, puntuacion 1, tipeo 1 |
| 19120 | "¡El amanecer de la paz!" | content+title | 10 | forma 7, mayuscula 3 |
| 19151 | Alumbramientos | content | 3 | forma 3 |
| 23020 | Una reverencia profunda (continuación) | content | 9 | acento 2, forma 2, mayuscula 2, puntuacion 1, tipeo 2 |
| 19165 | Una reverencia profunda | content | 9 | acento 2, forma 4, mayuscula 2, puntuacion 1 |
| 19237 | Un obsequio | content | 6 | forma 3, mayuscula 1, puntuacion 1, tipeo 1 |
| 19266 | Vínculos y emociones | content | 11 | forma 2, mayuscula 7, puntuacion 1, voseo 1 |
| 19276 | Un llamado urgente | content | 4 | acento 1, forma 2, tipeo 1 |
| 19310 | Flotando en el viento&#8230; | content | 15 | acento 1, forma 3, puntuacion 11 |
| 19349 | Perseverancia y oración | content | 8 | forma 4, mayuscula 1, tipeo 3 |
| 19291 | Los rasgos de tu presencia | content | 4 | acento 1, forma 3 |
| 19356 | Ira y temor | content | 4 | forma 1, mayuscula 3 |
| 19440 | Desnudos ante Dios | content | 7 | forma 3, mayuscula 1, tipeo 3 |
| 19383 | Después del dolor, el sabor de saber | content | 7 | acento 2, forma 2, mayuscula 1, puntuacion 2 |
| 19535 | Búsqueda mutua y liberación | content | 6 | acento 2, forma 2, mayuscula 1, tipeo 1 |
| 15293 | Unidos a los que ya partieron | content | 8 | acento 1, forma 4, tipeo 3 |
| 19570 | Espiritualidad y conservación | - | 0 |  |
| 15292 | ¿Cuán grande es nuestra familia? | content | 10 | acento 4, forma 2, mayuscula 1, puntuacion 2, tipeo 1 |
| 19598 | La elección que nos cabe | content | 9 | acento 1, forma 6, mayuscula 2 |
| 15294 | Secretos del corazón | content | 5 | acento 2, forma 2, puntuacion 1 |
| 19675 | Hoy puede ser un gran día | content | 3 | forma 2, mayuscula 1 |
| 19700 | Intro-vertirse | content | 9 | acento 1, forma 6, mayuscula 1, tipeo 1 |
| 19725 | Por ellas entra la luz | content | 2 | forma 2 |
| 19750 | La música y la vida | content | 6 | forma 3, mayuscula 3 |
| 19810 | Autorregulación emocional | content | 7 | acento 1, forma 1, tipeo 3, voseo 2 |
| 19824 | Homo Empathicus | content | 10 | acento 3, forma 3, mayuscula 3, tipeo 1 |
| 19852 | Ganadores Premio Fundación Columbia | content | 6 | forma 4, mayuscula 1, puntuacion 1 |
| 19927 | Un regalo para estas Fiestas | content | 9 | acento 2, forma 3, mayuscula 2, voseo 2 |
| 19915 | Despiertos | content | 5 | acento 2, forma 2, mayuscula 1 |
| 19991 | El lugar de la espera | content | 7 | acento 2, forma 3, tipeo 2 |
| 19870 | Por un nuevo comienzo | content | 5 | forma 4, tipeo 1 |
| 19961 | Talento para decepcionarnos | content | 8 | acento 3, forma 2, puntuacion 1, tipeo 1, voseo 1 |
| 19999 | "¡Felicidades!": Entrenarnos para descubrirlas | title+content | 6 | forma 4, puntuacion 1, tipeo 1 |
| 20021 | Imagina&#8230; | content | 5 | acento 1, forma 3, puntuacion 1 |
| 19992 | A nuestro alcance, el gozo | content | 3 | forma 2, mayuscula 1 |
| 20049 | Una estrella, un deseo | content | 2 | mayuscula 2 |
| 20141 | Dios en carne viva | content | 3 | forma 2, tipeo 1 |
| 20149 | El milagro de la Luz | content | 4 | mayuscula 2, tipeo 2 |
| 20195 | Saber despedir, saber “bienvenir” | title+content | 9 | acento 3, forma 4, puntuacion 2 |
| 20397 | Regresar yendo | content | 8 | acento 4, forma 2, mayuscula 1, tipeo 1 |
| 15785 | Transfiguración | content | 7 | acento 2, forma 2, mayuscula 2, voseo 1 |
| 20167 | Un Buen Día (narrado en español) | title+content | 10 | acento 7, forma 1, mayuscula 2 |
| 20299 | Comunicación afectiva | content | 6 | acento 2, forma 1, mayuscula 1, voseo 2 |
| 20257 | El sentido de la vida | content | 4 | forma 4 |
| 20311 | Las flores más hermosas | content | 2 | forma 2 |
| 20371 | Ser testigos | content | 11 | acento 1, forma 6, mayuscula 1, puntuacion 1, tipeo 2 |
| 20378 | Hazte cargo de ti mismo | content | 10 | acento 2, forma 8 |
| 22727 | ¿Por qué fallan las religiones? | content | 4 | acento 1, forma 2, mayuscula 1 |
| 3037 | Reflexiones de Cuaresma | content | 9 | forma 9 |
| 22700 | Sé tú mismo, da lo mejor de ti | - | 0 |  |
| 20407 | Mujeres en círculo | content | 15 | forma 12, puntuacion 2, tipeo 1 |
| 23163 | Noche y día | content | 6 | acento 1, forma 3, puntuacion 1, tipeo 1 |
| 23452 | Lo que quiero ahora | content | 7 | acento 4, forma 2, voseo 1 |
| 23620 | El otro es mi hermano | content | 6 | forma 5, puntuacion 1 |
| 23992 | Reinado de Dios | content | 10 | acento 6, forma 2, mayuscula 1, tipeo 1 |
| 24196 | Ir más despacio... y apreciar más | content | 4 | forma 2, puntuacion 2 |
| 24220 | ¿Es posible cambiar? | content | 8 | acento 1, forma 2, mayuscula 3, tipeo 2 |
| 24253 | Las artes del Mago | content | 9 | forma 4, puntuacion 2, tipeo 3 |
| 24293 | Amar lo incompleto | content | 2 | forma 2 |
| 24315 | La escucha: puerta de encuentro | content | 6 | acento 3, forma 1, tipeo 2 |
| 24345 | Marcha de madres por la paz | content | 4 | forma 2, mayuscula 1, voseo 1 |
| 24367 | Día de la Tierra | content | 6 | acento 1, forma 2, mayuscula 1, voseo 2 |
| 24393 | Confusiones capitales | content | 8 | acento 2, forma 3, mayuscula 1, puntuacion 2 |
| 24434 | El perdón, nueva creación | content | 9 | forma 8, tipeo 1 |
| 24446 | Carpe Diem | content | 2 | forma 2 |
| 24486 | No encajar en el mundo | content | 6 | mayuscula 4, voseo 2 |
| 24499 | El camino a Dios | content | 8 | acento 1, forma 6, tipeo 1 |
| 24505 | Comenzar por casa | content | 9 | acento 5, forma 4 |
| 24520 | Becas Columbia de Investigación en Ciencia y Espiritualidad | content | 2 | puntuacion 1, voseo 1 |
| 24543 | Egocéntrico, etnocéntrico y mundicéntrico | content | 8 | acento 2, forma 2, mayuscula 4 |
| 24600 | Padres y madres "extremos" | title+content | 9 | acento 2, forma 4, tipeo 1, voseo 2 |
| 24631 | Camino, verdad y vida | content | 12 | acento 2, forma 8, tipeo 2 |
| 24639 | La humanidad es potencia | - | 0 |  |
| 24661 | Confianza que bulle | content | 12 | acento 6, forma 3, mayuscula 1, puntuacion 1, tipeo 1 |
| 24713 | El reino del corazón | content | 7 | forma 4, mayuscula 1, puntuacion 1, voseo 1 |
| 24775 | Espíritu: fecundidad y entrega | content | 7 | forma 3, tipeo 4 |
| 24777 | Día Mundial del Medio Ambiente | content | 5 | acento 1, forma 1, mayuscula 1, tipeo 1, voseo 1 |
| 24809 | Nuevo taller online sobre comunicación afectiva | content | 6 | acento 2, forma 1, mayuscula 1, voseo 2 |
| 24839 | Ama a tus enemigos | content | 8 | acento 2, forma 5, mayuscula 1 |
| 24859 | Aplícate el cuento | content | 7 | acento 2, forma 3, tipeo 2 |
| 24874 | El regalo del frío | content | 6 | acento 1, forma 5 |
| 24899 | El abecé de la gratitud: un juego entretenido | content | 14 | acento 3, forma 5, mayuscula 6 |
| 24922 | Encuentro para personas separadas | content | 2 | mayuscula 1, puntuacion 1 |
| 24949 | Claves para saborear la vida | content | 7 | acento 1, forma 3, puntuacion 1, voseo 2 |
| 24981 | Autocuidado consciente | content | 6 | acento 1, forma 3, tipeo 1, voseo 1 |
| 24999 | La vida | content | 6 | acento 1, forma 4, mayuscula 1 |
| 25046 | Día Internacional de Nelson Mandela | content | 10 | acento 1, forma 5, mayuscula 2, puntuacion 1, tipeo 1 |
| 25091 | Agradecida por envejecer | content | 9 | acento 1, forma 7, mayuscula 1 |
| 25128 | ¿Somos buenos por naturaleza? | content | 18 | forma 14, mayuscula 1, puntuacion 2, tipeo 1 |
| 25226 | La inteligencia incomprendida de las emociones | content | 14 | forma 13, puntuacion 1 |
| 25297 | Entrega divina, entrega humana | content | 6 | acento 1, forma 2, tipeo 3 |
| 25320 | Para transitar el camino del asombro | content | 11 | acento 1, forma 7, mayuscula 1, puntuacion 1, tipeo 1 |
| 25347 | Cariño maternal | content | 4 | forma 3, voseo 1 |
| 25384 | Elegir la alegría | content | 4 | forma 2, tipeo 1, voseo 1 |
| 25426 | Mis votos | content | 2 | forma 2 |
| 25437 | "Estar vivo hoy es una oportunidad para empezar de cero" | content+title | 8 | forma 5, mayuscula 2, tipeo 1 |
| 25467 | Anima Film Fest - 5ta edición | content | 13 | acento 4, forma 2, mayuscula 6, puntuacion 1 |
| 25520 | Disfruta de tu hijo | content | 6 | acento 1, forma 4, mayuscula 1 |
| 25544 | Aprendiendo a vivir el don de la jubilación | content | 7 | acento 2, forma 4, voseo 1 |
| 25580 | Un constante dejarse encontrar | content | 5 | acento 1, forma 2, mayuscula 1, voseo 1 |
| 25644 | Caminar en la verdad | content | 12 | forma 8, puntuacion 1, tipeo 3 |
| 25618 | El sentido de la trascendencia | content | 3 | mayuscula 3 |
| 25653 | “La vida es desprolija” | content+title | 9 | acento 2, forma 5, tipeo 2 |
| 25702 | Fidelidad: amor extendiéndose tiempo | content | 9 | acento 1, forma 7, tipeo 1 |
| 25714 | El talento es el prójimo | content | 8 | acento 2, forma 4, tipeo 2 |
| 25755 | Ganadores Becas Columbia de Investigación en Ciencia y Espiritualidad | content | 5 | forma 2, mayuscula 2, puntuacion 1 |
| 25777 | Camina Conmigo | content+title | 6 | forma 3, mayuscula 2, voseo 1 |
| 25809 | El verdadero Juicio | content+title | 14 | acento 3, forma 5, mayuscula 2, puntuacion 1, tipeo 3 |
| 25816 | ¿Querer estar en este mundo? | content | 3 | mayuscula 2, tipeo 1 |
| 25848 | Tesoro oculto del corazón | content | 2 | forma 2 |
| 20901 | Un ser de esperanzas | content | 2 | mayuscula 1, tipeo 1 |
| 25900 | Acerca del crecimiento espiritual | content | 13 | forma 7, mayuscula 2, puntuacion 3, tipeo 1 |
| 25925 | Nuevo taller: "Ellas cantan" | content+title | 5 | forma 4, tipeo 1 |
| 25944 | Susurros en el desierto | content | 7 | acento 4, forma 2, puntuacion 1 |
| 25991 | Volver a celebrar, volver a jugar | content | 15 | acento 1, forma 12, mayuscula 2 |
| 26010 | Plegaria | content | 3 | forma 2, tipeo 1 |
| 26031 | ¡Conviértete en lo que deseas! | content | 4 | acento 1, mayuscula 2, puntuacion 1 |
| 26062 | El poder del amor, la fuerza del perdón | content | 13 | acento 1, forma 8, mayuscula 2, tipeo 2 |
| 26091 | Naturaleza viva | content | 8 | forma 2, puntuacion 1, tipeo 3, voseo 2 |
| 26148 | El camino | content | 7 | forma 7 |
| 26161 | Las doce escalas del viaje | content | 4 | forma 2, puntuacion 2 |
| 26211 | La gratuidad del perdón | content | 8 | forma 6, mayuscula 1, tipeo 1 |
| 26221 | Las moradas del amor | content | 4 | forma 2, tipeo 2 |
| 26245 | Vivir agradecida: para aplaudirla de pie | content | 10 | acento 3, forma 3, mayuscula 2, tipeo 2 |
| 26273 | El asombro | content | 6 | forma 3, mayuscula 1, tipeo 1, voseo 1 |
| 26291 | La pulsión del amor | content | 11 | forma 8, tipeo 3 |
| 26345 | Mente abierta, corazón abierto | content | 14 | acento 2, forma 7, mayuscula 4, tipeo 1 |
| 26385 | Después del silencio | content | 11 | acento 1, forma 6, mayuscula 2, puntuacion 1, tipeo 1 |
| 26423 | En paz | content | 3 | acento 1, forma 2 |
| 26375 | La vida cotidiana, ¿puede ser contemplativa? | content | 4 | puntuacion 1, tipeo 1, voseo 2 |
| 26489 | ¿Quién es Dios? ¿Cómo reconocerlo en nuestra vida? | content | 3 | puntuacion 1, tipeo 1, voseo 1 |
| 26510 | Sobre el amor y la muerte | content | 5 | forma 3, voseo 2 |
| 26534 | Confiar en Dios, confiar en la Vida | title+content | 13 | acento 1, forma 5, mayuscula 2, puntuacion 1, tipeo 2, voseo 2 |
| 26573 | Donde vive el asombro | content | 6 | forma 2, mayuscula 1, puntuacion 1, tipeo 2 |
| 26671 | Hermano Cuerpo | content | 6 | forma 4, mayuscula 1, voseo 1 |
| 26687 | ¿Dónde estás? | content | 5 | acento 1, forma 2, puntuacion 1, tipeo 1 |
| 26700 | Me lo contó un pajarito | content | 3 | forma 2, tipeo 1 |
| 26752 | La medida de la fe | content | 14 | acento 4, forma 6, puntuacion 2, tipeo 2 |
| 26739 | Pertenecemos aquí | content | 4 | forma 3, tipeo 1 |
| 26789 | El poder del despojo | content | 8 | forma 4, mayuscula 1, puntuacion 1, tipeo 2 |
| 26804 | Morir para ser yo | content | 6 | forma 4, tipeo 1, voseo 1 |
| 26845 | Santidad: ¿Qué significa en el siglo XXI? | title+content | 6 | forma 1, mayuscula 3, voseo 2 |
| 26872 | El arte de acompañar en el buen morir | content | 2 | voseo 2 |
| 27018 | ¡Gracias, Tomás! | content | 1 | mayuscula 1 |
| 12843 | Un Dios tangible | content | 8 | acento 3, forma 2, tipeo 3 |
| 27122 | El simple secreto de la felicidad | content | 7 | forma 2, mayuscula 3, tipeo 2 |
| 27144 | La neurociencia de las emociones positivas | content | 1 | mayuscula 1 |
| 27182 | Educando a Nuestro Futuro - ¡Gracias! | title+content | 4 | forma 2, mayuscula 2 |
| 27211 | Educar desde el corazón | content | 26 | forma 17, mayuscula 6, tipeo 1, voseo 2 |
| 34295 | Educando a Nuestro Futuro: Conclusión | content+title | 8 | forma 2, mayuscula 3, puntuacion 1, voseo 2 |
| 34302 | Educando a Nuestro Futuro: Christian Plebst | content+title | 8 | forma 2, mayuscula 2, puntuacion 2, voseo 2 |
| 34300 | Educando a Nuestro Futuro: Tania Singer | content+title | 7 | forma 2, mayuscula 2, puntuacion 1, voseo 2 |
| 34293 | Educando a Nuestro Futuro: Laszlo-Luksha | content+title | 7 | forma 2, mayuscula 2, puntuacion 1, voseo 2 |
| 34297 | Educando a Nuestro Futuro: Br. David | content+title | 11 | forma 3, mayuscula 4, puntuacion 1, tipeo 1, voseo 2 |
| 34292 | Educando a Nuestro Futuro: Alberto Rizzo | content+title | 9 | forma 2, mayuscula 4, puntuacion 1, voseo 2 |
| 27284 | Conferencia sobre Raimon Panikkar | content | 9 | mayuscula 5, puntuacion 2, voseo 2 |
| 27303 | Conferencia sobre Educación Consciente | content+title | 6 | mayuscula 5, voseo 1 |
| 27450 | Recuerdos del Anima Film Fest | content | 9 | forma 3, mayuscula 3, tipeo 1, voseo 2 |
| 27515 | Adiós a Thomas Keating | content | 9 | forma 4, mayuscula 5 |
| 27553 | Impermanencia | content | 4 | forma 3, tipeo 1 |
| 27600 | Mindfulness: ¿La contemplación renombrada? | content+title | 25 | acento 1, forma 2, mayuscula 13, tipeo 9 |
| 27634 | Clínica de Artes Visuales | content | 14 | acento 2, forma 3, mayuscula 8, tipeo 1 |
| 27897 | Luz en la oscuridad | content | 7 | forma 5, mayuscula 2 |
| 28000 | Nacimiento de la esperanza | content | 3 | forma 2, tipeo 1 |
| 27988 | Hacer de una fiesta un festín | content | 7 | acento 1, forma 2, mayuscula 1, puntuacion 1, tipeo 2 |
| 28056 | Los caminos del viento | content | 3 | forma 3 |
| 28083 | El amor de Dios en tiempos de poda | content | 11 | acento 2, forma 2, mayuscula 4, puntuacion 2, tipeo 1 |
| 28135 | Rueda de arquetipos | content | 5 | forma 2, mayuscula 3 |
| 28185 | Lecciones de lluvia | content | 1 | voseo 1 |
| 28335 | Palabra y plenitud | content | 9 | forma 8, tipeo 1 |
| 28346 | El viaje de la heroína | content | 7 | forma 5, mayuscula 1, tipeo 1 |
| 28406 | El don de la presencia | content | 14 | acento 3, forma 3, mayuscula 6, voseo 2 |
| 28370 | Coro Una Tierra | content | 6 | mayuscula 1, voseo 5 |
| 28586 | La poeta del asombro | content | 9 | forma 4, mayuscula 3, tipeo 2 |
| 28603 | Nostalgia y temor | content | 3 | forma 2, tipeo 1 |
| 28621 | El héroe interior | content | 5 | forma 2, mayuscula 1, puntuacion 1, voseo 1 |
| 28654 | La inteligencia del Inconsciente | content+title | 7 | forma 2, mayuscula 5 |
| 28726 | Diálogos sobre transdisciplina y sustentabilidad | content | 3 | forma 2, mayuscula 1 |
| 28747 | Nuestras opciones | content | 11 | forma 10, tipeo 1 |
| 28754 | El llamado del otoño | content | 3 | acento 1, forma 2 |
| 28854 | Ética y religión, tercera parte | content | 14 | acento 1, forma 5, mayuscula 5, tipeo 1, voseo 2 |
| 28833 | Ética y religión, segunda parte | content | 13 | forma 5, mayuscula 6, voseo 2 |
| 28774 | ¿Qué es más importante, la ética o la religión? | content | 11 | forma 5, mayuscula 5, voseo 1 |
| 28880 | Una crisis revela el don de la vida | content | 7 | acento 1, forma 4, mayuscula 1, puntuacion 1 |
| 9542 | El destino de nuestras heridas | content | 4 | acento 1, forma 2, tipeo 1 |
| 24685 | ¿Es el amor un arte? | content | 13 | acento 7, forma 3, mayuscula 2, tipeo 1 |
| 17201 | Noche y amanecer | content | 16 | acento 9, forma 4, puntuacion 1, tipeo 2 |
| 9984 | Amar nos libera | content | 8 | acento 5, forma 2, tipeo 1 |
| 16818 | Destino, libertad y responsabilidad | content | 13 | acento 6, forma 2, tipeo 1, voseo 4 |
| 28986 | Vínculos y emociones | content | 3 | acento 1, tipeo 1, voseo 1 |
| 28995 | Homo reciprocus | content | 6 | acento 3, mayuscula 2, tipeo 1 |
| 17490 | Palabra y silencio | content | 4 | acento 1, forma 2, tipeo 1 |
| 29009 | Amaranta, infancia respetada | content | 7 | forma 3, mayuscula 2, tipeo 1, voseo 1 |
| 17578 | La esperanza más humana | content | 4 | forma 2, puntuacion 1, tipeo 1 |
| 29027 | ¿Economía gris o economía verde? | content | 8 | forma 7, mayuscula 1 |
| 17617 | Aliento de Vida | title+content | 3 | forma 2, mayuscula 1 |
| 29054 | Mindfulness: entender la vida en su plenitud | content | 45 | acento 8, forma 12, mayuscula 6, puntuacion 9, tipeo 10 |
| 20915 | A imagen de la Trinidad | content | 5 | forma 3, tipeo 2 |
| 1027 | Dar gracias por las pequeñas (y grandes) cosas de la vida | content | 12 | acento 6, forma 2, puntuacion 4 |
| 29091 | Alumbrar la noche oscura | - | 0 |  |
| 10366 | Alimento y celebración | content | 3 | forma 3 |
| 13375 | Muere lentamente | content | 3 | forma 3 |
| 29117 | Helen Keller, una historia de superación | content | 7 | acento 1, forma 2, puntuacion 1, tipeo 3 |
| 29130 | Vida que no se detiene | content | 17 | acento 2, forma 14, mayuscula 1 |
| 29138 | Una emoción que transforma | content | 5 | forma 2, mayuscula 3 |
| 18188 | Misión: despojo y entrega | content | 7 | acento 3, forma 4 |
| 29164 | El despertar de una nueva conciencia | content | 20 | acento 4, forma 14, mayuscula 1, tipeo 1 |
| 18268 | El buen samaritano | content | 11 | forma 10, tipeo 1 |
| 29240 | Adiós a Claudio Naranjo | content | 4 | forma 4 |
| 29267 | Un mundo distinto | content | 7 | forma 2, mayuscula 1, tipeo 4 |
| 18327 | Reunir | content | 5 | forma 3, mayuscula 1, tipeo 1 |
| 29290 | Teoría de los buenos deseos | content | 3 | forma 2, mayuscula 1 |
| 29298 | Embellecer los días | content | 6 | acento 3, forma 2, mayuscula 1 |
| 29345 | Diálogo entre dos abismos | content | 11 | forma 9, mayuscula 2 |
| 29351 | Anima Film Fest 2019 | content | 12 | acento 4, forma 2, mayuscula 3, tipeo 3 |
| 29409 | Bajo azul que envuelve | content | 3 | mayuscula 1, tipeo 1, voseo 1 |
| 29430 | Mindfulness: “Estamos ante un cambio en el paradigma” | content+title | 5 | forma 4, mayuscula 1 |
| 18554 | Vacío y plenitud | content | 15 | acento 1, forma 13, mayuscula 1 |
| 29452 | Propósito y sentido | content | 5 | forma 2, mayuscula 3 |
| 29466 | ¿Tiene un sentido la vida? | content | 6 | acento 1, forma 2, puntuacion 1, tipeo 2 |
| 18589 | Tu tesoro, tu corazón | content | 10 | forma 6, puntuacion 1, tipeo 3 |
| 29502 | Estabilizar la mente | content | 9 | acento 1, forma 6, mayuscula 1, puntuacion 1 |
| 29538 | Eneagrama: mapas para la vida | content | 8 | acento 1, forma 2, mayuscula 3, voseo 2 |
| 18671 | División | content | 5 | acento 1, forma 2, mayuscula 1, tipeo 1 |
| 29558 | Por qué necesitamos la Amazonia | content | 7 | acento 2, forma 4, mayuscula 1 |
| 29580 | ¡Muy pronto! Anima Film Fest 2019 | content | 3 | acento 2, voseo 1 |
| 29598 | ¿Qué es la naturaleza? | content | 8 | forma 4, mayuscula 1, puntuacion 2, tipeo 1 |
| 29634 | La vida | - | 0 |  |
| 16484 | Los dos hijos | content | 7 | acento 3, forma 4 |
| 29667 | Celebremos la Educación | content+title | 31 | acento 1, forma 23, mayuscula 3, puntuacion 1, tipeo 2, voseo 1 |
| 19078 | Ser capaces de ver | content | 6 | acento 1, forma 2, mayuscula 2, tipeo 1 |
| 29733 | ¡Despertemos! | content | 3 | forma 2, mayuscula 1 |
| 29754 | Día internacional de la no violencia | content | 14 | forma 9, mayuscula 3, tipeo 2 |
| 29816 | Un llamado a cuidar la Amazonia | content | 14 | forma 10, mayuscula 1, tipeo 2, voseo 1 |
| 30781 | Programa de autocuidado consciente | content | 9 | acento 1, forma 3, mayuscula 1, puntuacion 1, tipeo 1, voseo 2 |
| 30777 | Perseverancia y oración | content | 6 | forma 4, tipeo 2 |
| 30773 | Desnudos ante Dios | content | 4 | forma 2, tipeo 2 |
| 30764 | Senderos que se bifurcan | content | 9 | acento 2, forma 4, mayuscula 1, puntuacion 2 |
| 30760 | Búsqueda mutua y liberación | content | 4 | acento 2, forma 2 |
| 30756 | Más fácil que comer chocolate | content | 4 | forma 3, voseo 1 |
| 30752 | El amor no construye muros | content | 5 | forma 3, tipeo 2 |
| 30746 | Una vela por la paz | content | 3 | tipeo 1, voseo 2 |
| 30719 | Consejos prácticos para vivir la gratitud | content | 5 | acento 2, forma 2, mayuscula 1 |
| 30698 | Hacia un nuevo modelo educativo | content | 3 | voseo 3 |
| 30694 | Reinar sirviendo | content | 12 | acento 1, forma 5, mayuscula 3, puntuacion 2, tipeo 1 |
| 30686 | Programa de autorregulación emocional | content | 5 | forma 1, tipeo 2, voseo 2 |
| 30655 | Atención plena para docentes | content | 5 | forma 2, mayuscula 1, tipeo 1, voseo 1 |
| 30650 | Un ser de esperanzas | content | 7 | forma 2, mayuscula 1, tipeo 4 |
| 30622 | El futuro de la educación | content | 16 | forma 13, mayuscula 1, puntuacion 1, voseo 1 |
| 30609 | Atención plena en el aula | content | 6 | forma 4, mayuscula 1, voseo 1 |
| 30605 | El lugar de la espera | content | 7 | acento 2, forma 4, tipeo 1 |
| 30598 | ¡Felices Fiestas! | content+title | 7 | forma 1, mayuscula 2, voseo 4 |
| 30591 | El amor verdadero | content | 10 | acento 3, forma 4, mayuscula 2, tipeo 1 |
| 30585 | ¡Feliz Nacimiento! | content | 4 | forma 3, mayuscula 1 |
