# Mensaje a Beto — borrador (11/9)

*Continúa el mensaje de Slack del 9/9. Ajustar con el feedback que llegue antes de mandar.*
*Antes de enviar: prender `BUSQUEDA_HIBRIDA`, `LIMPIEZA_EXTRA` y, leído el bloque, `SYSTEM_MSG_V2` en los secrets de Streamlit — el mensaje dice que están prendidos.*

---

Beto, te actualizo desde el mensaje anterior. Pasaron cosas de los dos lados y hay un par de números que tengo que corregir.

**Primero, dos correcciones a lo que te mandé.** El 35% sin autor era por fragmento. Medido por documento —que es la unidad para repartir trabajo— es 49%: 972 de 1.976, y 807 son artículos web. Y lo de "81 de 83 facetas tienen material" medía cobertura del corpus, no de la taxonomía: al abrir la planilla, los temas 1 y 2 tienen 49 facetas desarrolladas y los temas 3 a 6 tienen 34 que son solo el título, sin definición ni cita. La misma planilla lo estima como el doble del trabajo ya hecho.

**Lo que se hizo del lado técnico.** Lo que pedías primero: ahora se puede medir. Armé el banco de pruebas (recall y MRR sobre el set dorado, en un comando, con histórico). Con eso comparé la búsqueda actual contra la híbrida (palabra exacta + sentido) y la híbrida gana en todos los cortes: por documento, recall@20 0,85 contra 0,73. La comparé también por contenido, leyendo los pasajes que devuelve cada una en seis consultas: nunca es peor y es claramente mejor en "voluntariado" y en "gratitud vs autoayuda". Ya quedó prendida en la app, junto con una limpieza que saca solapas y duplicados. Y amplié el system message con las 7 distinciones de tu taxonomía, Go = Responder, la línea editorial, y una regla nueva: cuando un fragmento no tiene autor, decirlo en vez de presentarlo como de la Fundación.

Una aclaración sobre el banco: mide bien, pero todavía no es línea de base, porque los pasajes "correctos" del set dorado los propuso el propio sistema. Vale recién cuando alguien que conoce el mensaje marque OK / cambiar / sacar sobre las 50 consultas.

**Tu caso del voluntariado, hoy.** Lo probé anoche en la app: devuelve seis clips de YouTube, ninguno de Br. David, y tres sin autor. El motivo es el que vos intuías: Br. David no dice "voluntariado", dice servicio, responder, sí a la pertenencia. Ni la palabra exacta ni el parecido lo resuelven. Lo resuelve la columna "Conceptos relacionados" de la taxonomía —traducir la consulta a su vocabulario— y esa columna está vacía. Del lado del código llegamos hasta acá; lo que sigue es contenido.

**Lo que dicen las conversaciones reales.** Revisé las de Amalia, Lizzie, Julián y las tuyas. El problema número uno de los usuarios no es relevancia, es atribución: "quiero que sean de Brother David, no de personas que hablan sobre eso", "pensamientos textuales". Y una que duele: Amalia pidió el episodio de Ecos "Decir sí a la vida", el bot le dijo que no existía, y está en el corpus con ese título exacto. Ese tipo de caso la híbrida lo arregla.

**Dónde estamos trabados, y necesito decisiones tuyas.** De los cinco pedidos del mensaje anterior volvió uno (los libros en inglés, gracias Amalia). Con Amalia en licencia desde ayer, C1, C3 y C5 del plan y la coordinación del panel quedaron sin dueño, y el panel de 4-6 personas nunca se constituyó. Concretamente:

1. ¿Quién toma la taxonomía (temas 3-6, campos amarillos, Conceptos relacionados) y quién coordina?
2. ¿Quién valida las 50 consultas del set dorado? Es lo más chico que destraba lo más grande: son horas, y habilita medir todo lo demás. Yo agregaría las consultas reales de estas semanas —voluntariado, decir sí a la vida, cultivar la esperanza— para que el set tenga casos de verdad.
3. El libro de las 100 preguntas nunca llegó. ¿Lo volvemos a pedir a Guada?
4. Vas a estar con Br. David a fin de mes: ¿qué es exactamente lo que querés mostrarle? Cambia qué hay que cerrar primero.

Todo esto está documentado en la carpeta del proyecto —estado, plan, arquitectura del buscador, sugerencias—, así que el detalle de cualquier cosa está a mano.

Y sigue valiendo: sigan usando el chatbot. Las conversaciones se guardan y son el mejor feedback que tenemos.
