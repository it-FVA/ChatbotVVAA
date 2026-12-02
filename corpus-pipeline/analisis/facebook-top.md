# Facebook de Vivir Agradecidos: qué funcionó (15/10/2026)

Fuente: `facebook-historial-2026-10-15.csv` (8.998 posteos, 2016-2026, bajados con `conectores/historial_facebook.py`).
Métricas: reacciones, compartidos, comentarios, vistas y clics por posteo. Meta ya no entrega impresiones
(las "30 millones de reproducciones" que recordaba Beto); reacciones y compartidos ordenan igual.

## Lo grande (2016-2017)

- El top 50 por reacciones + compartidos es **100 % frase sobre foto**, con un texto de acompañamiento de
  menos de 80 caracteres ("Para reflexionar…", "El poder del amor", "¿Qué opinas de esta frase?"). 45 de los
  50 son de 2016. Ninguno menciona a Br. David en el texto; ninguno lleva link.
- Los compartidos son el motor: hay posteos con 20.000 a 47.000 compartidos y casi sin reacciones (la
  foto circulaba sola). Ejemplos: "Para reflexionar…" del 19/12/2016 (46.878 compartidos), "¿Qué opinas de
  esta frase?" del 18/10/2016 (37.546), "Todo tiempo tiene su tiempo…" (21.210), "La sabiduría de El
  Principito" (25.123), una bendición irlandesa (24.415).
- Récord de reacciones: "El poder del amor" (4/10/2016, 36.058 reacciones, 11.018 compartidos).

## La caída, en números

| Época | Posteos | Mediana de reacciones | Media |
|---|---|---|---|
| 2016-2017 | 2.973 | 453 | 1.058 |
| 2018-2019 | 2.942 | 317 | 398 |
| 2020-2021 | 1.451 | 119 | 267 |
| 2022-2023 | 1.018 | 37 | 57 |
| 2024-2026 | 614 | 20 | 38 |

Parte es Facebook (el alcance orgánico de las páginas cayó para todos), parte es volumen: en 2016-2017
se publicaba 4 veces por día; hoy, una cada 3 días.

## Lo que funciona hoy (últimos 12 meses)

Los 10 mejores están entre 100 y 210 reacciones, 10.000 a 17.000 vistas. Son:
- Frases cortas con emoji inicial y mirada de Br. David, sobre foto ("Cada experiencia que atravesamos…",
  "Cuando practicamos la gratitud, cambia nuestra mirada…", "La gratitud ensancha el corazón…").
- Dos videos: el primer episodio de "¿Qué significa realmente vivir agradecidos?" (211 reacciones) y el
  del siglo de Br. David (145).
- La Pausa de los Viernes (137).

## Para el banco de fotos y para el bot

1. **El formato ganador no cambió**: frase breve sobre foto, texto de acompañamiento corto, sin link. Es
   exactamente lo que el bot ya arma con "texto sobre imagen". Vale reforzarlo: caption de una línea.
2. **Las fotos del top 50 de 2016** están en la columna `foto` del CSV (URL de Facebook). Julián puede
   bajarlas y subirlas al banco con etiquetas; muchas son naturaleza y luz, como decía Beto.
3. **Las frases del top** son material para el bot si tienen autor identificable; las que son "para
   reflexionar" sin autor no se usan (regla "no inventar").
4. Pendiente: mirar las 50 fotos (no solo el texto) para clasificar naturaleza / animales / personas.
