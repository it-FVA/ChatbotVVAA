# FOCO — qué nos pidieron y dónde estamos

*Auditoría del 10/9/2026, con todo el material a la vista: el plan de Beto, la reunión del 8/9, el hilo de Slack, la taxonomía v0.2 completa, el set dorado, el inventario y el criterio editorial.*

---

## 1. Todo lo que nos pidieron, en un lugar

Tres fuentes: el **plan de Beto** (formal, 12 semanas), los **action items de la reunión del 8/9**, y lo que **Franco se comprometió** en Slack el 9/9.

### Equipo Técnico — las 6 tareas del plan

| | Tarea | Semanas | Depende de | Estado real |
|---|---|---|---|---|
| **T1** | Banco de pruebas: recall@10, recall@20 y MRR en un comando, con histórico | 1-3 | C1 | ❌ **No existe.** Nada mide números en ninguno de los dos repos |
| **T2** | Búsqueda híbrida BM25 + RRF | 3-5 | — | 🟡 Prototipo escrito (`prototipo_hibrida.py`), **sin medir** |
| **T3** | Reranker cross-encoder sobre 50 candidatos | 4-6 | — | 🟡 Uno casero andando. Sin evaluar alternativas |
| **T4** | Contextual retrieval y re-indexado | 6-9 | valida C4 | ❌ No empezado |
| **T5** | Metadatos, ontología y ponderación por procedencia | 7-10 | C2, C3 | 🟡 Etiquetado v0.2 corrido. Distinciones mitad (a) hecha |
| **T6** | Modo composición | 10-12 | C5 | ❌ No empezado |

### Compromisos de la reunión del 8/9

| Compromiso | Estado |
|---|---|
| Confirmar si los 24k están etiquetados → reportar a Beto | ✅ Hecho (Slack 9/9) |
| Mandar a Beto resumen de próximos pasos técnicos | ✅ Hecho |
| **Revisar estadísticas de tráfico de la web → reportar a Beto** | ❌ **Pendiente.** Beto duda si vale la pena seguir con la web |
| **Comentar la línea editorial en Slack** | ❌ **Pendiente.** Beto pidió a todos leerla y comentar |
| Seguir procesando feedback del chatbot | 🟢 En curso |

### Lo que Franco pidió al equipo el 9/9

| A quién | Qué | Estado |
|---|---|---|
| Amalia | Originales en inglés de los libros | ✅ **Entregado** (llegaron 9/9, salvo las 100 preguntas) |
| Amalia / Popes | Cerrar la taxonomía: temas faltantes y campos amarillos | ❌ 34 de 83 facetas vacías |
| Popes | Columna "Conceptos relacionados" | ❌ Vacía en las 83 filas |
| Popes | Validar el set dorado y la planilla de facetas | ❌ Sin tocar |
| Popes / equipo | Autores de los fragmentos sin atribuir | ❌ Sin tocar |
| Todos | Seguir usando el chatbot como feedback | 🟢 En curso |

**De cinco pedidos, uno entregado.**

---

## 2. El problema de fondo

El plan se llama *"Dos equipos, un objetivo"*. **Hoy hay un equipo.**

El Equipo de Contenidos —el que produce C1 a C5, el que define **qué es correcto**— supone un panel de 4 a 6 personas dedicando 3 a 5 horas semanales durante 9 semanas, coordinado por Amalia.

Ese panel **nunca se constituyó**. Amalia venía haciendo C1, C2 y C3 prácticamente sola, con NotebookLM, y **entra en licencia el 11/9**.

El propio plan lo había anticipado en sus decisiones abiertas: *"¿quiénes integran el panel y con cuánta dedicación? Es un compromiso real y conviene acordarlo antes de empezar, no sobre la marcha."* No se acordó.

Y hay una fecha: **Beto pasa 5 días con Br. David a fin de septiembre / principio de octubre**, y quiere llevar la herramienta cerrada para que él la valide.

**Esto no lo puede resolver Franco.** El principio de separación del plan es explícito: *"si Franco decide por su cuenta qué distinciones importan, el sistema va a ser técnicamente impecable y conceptualmente equivocado."* Conseguir quién ocupe el lugar de Amalia es una decisión de Beto.

---

## 3. La trampa a evitar

**T1 no se puede medir todavía, aunque se pueda construir.**

El banco de pruebas necesita el conjunto dorado. Hay un borrador de 50 consultas — pero sus "pasajes correctos" **los propuso el propio sistema**. Medir recall contra candidatos que generó el sistema es medir el sistema contra sí mismo: daría casi 1,0 y no querría decir nada.

> **El script se puede escribir hoy. El número de línea de base no vale hasta que alguien valide los casos.**

Por eso el desbloqueo más barato de todo el proyecto no es cerrar la taxonomía. Es **que alguien que conozca el mensaje marque OK / cambiar / sacar sobre 50 consultas.** Son horas, no semanas. Y habilita T1 → que habilita medir T2 y T3 → que es la mitad del plan.

Candidatos naturales, ahora que Amalia no está: Beto, Lizzie o Pato Grehan.

---

## 4. Qué hacer, en orden

### Ahora, sin depender de nadie

1. **Escribir el banco de pruebas (T1).** Que corra el conjunto dorado y reporte recall@10, recall@20 y MRR, en un comando, guardando histórico por configuración. Dejarlo listo para el día que haya casos validados.
2. **Sacar las estadísticas de tráfico de la web** y mandárselas a Beto. Lo pidió el 8/9 y está esperando para decidir si sigue invirtiendo ahí.
3. **Comentar la línea editorial en Slack.** También lo pidió, y hay algo concreto que aportar: el cruce de los 14 gestos contra la taxonomía.
4. **Copia de seguridad de `corpus/fragmentos.jsonl`** antes de tocar el pipeline. Ver `SUGERENCIAS.md` §1.

### Apenas se destrabe la validación de los 50 casos

5. **Medir la línea de base.** Es el hito de la semana 3 del plan y no existe.
6. **Medir `prototipo_hibrida.py` contra esa línea** (T2). Ya está escrito.
7. **Evaluar rerankers** (T3). Es, según el plan, la mejora de mayor retorno por hora.

### Pedirle a Beto, con números

8. **Quién reemplaza a Amalia en C1, C3 y C5, y quién coordina.** Con el dato duro: 34 de 83 facetas vacías, y la planilla misma estima que completarlas es *el doble del trabajo ya hecho*.
9. **Que alguien valide las 50 consultas.** Es el cuello de botella real.
10. **Volver a pedir el libro de las 100 preguntas** a Guada. Nunca llegó y es el input de la dimensión de inquietudes humanas.

### Cuando haya tiempo, no antes

11. Incorporar los libros en inglés (una versión por obra) **sin regenerar el corpus**.
12. Cerrar autor/procedencia, empezando por medir cuánto de los 807 artículos web es automatizable.

---

## 5. Lo que hay que decir hacia afuera

Dos números que conviene corregir en la próxima comunicación, porque ya circularon:

- **El 35% sin autor es por fragmento. Por documento es 49,2%**, y son **807 artículos web** los que hay que identificar. Para repartir trabajo sirve el segundo.
- **"81 de 83 facetas tienen material" mide cobertura del corpus, no de la taxonomía.** 34 de esas facetas están vacías: solo tienen el nombre del subtema. Sus asignaciones son débiles por construcción.

Ninguno de los dos es un error: miden cosas distintas. Pero dichos sin el matiz, dan una idea de avance mayor que la real.
