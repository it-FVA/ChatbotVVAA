# -*- coding: utf-8 -*-
"""Informe PDF: auditoría SEO y GEO de viviragradecidos.org (9/12/2026). Fuente: docs/analisis/notfair-seo-geo-sitio-2026-12-09.md"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

RAIZ = r"C:\Users\Franco\Documents\GitHub\ChatbotVVAA"
SALIDA = os.path.join(RAIZ, "docs", "analisis", "informe-seo-geo-sitio-2026-12-09.pdf")
F = os.path.join(RAIZ, "fuentes")
pdfmetrics.registerFont(TTFont("Lato", os.path.join(F, "Lato-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Lato-It", os.path.join(F, "Lato-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Raleway-SB", os.path.join(F, "Raleway-Clips-SemiBold.ttf")))
pdfmetrics.registerFontFamily("Lato", normal="Lato", bold="Raleway-SB", italic="Lato-It", boldItalic="Raleway-SB")

AZUL = colors.HexColor("#00323F")
AMARILLO = colors.HexColor("#F4B43C")
GRIS = colors.HexColor("#444444")
SUAVE = colors.HexColor("#6B7280")
CREMA = colors.HexColor("#FBF6EA")
LINEA = colors.HexColor("#E3E1DA")

def st(nombre, **kw):
    base = dict(fontName="Lato", fontSize=10.5, leading=15, textColor=GRIS, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(nombre, **base)

S = {
    "titulo": st("titulo", fontName="Raleway-SB", fontSize=24, leading=30, textColor=AZUL, spaceAfter=6),
    "sub": st("sub", fontSize=12, leading=17, textColor=SUAVE, spaceAfter=18),
    "h1": st("h1", fontName="Raleway-SB", fontSize=16, leading=20, textColor=AZUL, spaceBefore=14, spaceAfter=8),
    "h2": st("h2", fontName="Raleway-SB", fontSize=12, leading=16, textColor=AZUL, spaceBefore=10, spaceAfter=5),
    "p": st("p", spaceAfter=7),
    "chico": st("chico", fontSize=9, leading=12.5, textColor=SUAVE),
    "celda": st("celda", fontSize=9, leading=12),
    "celdab": st("celdab", fontName="Raleway-SB", fontSize=9, leading=12, textColor=AZUL),
    "num": st("num", fontName="Raleway-SB", fontSize=22, leading=26, textColor=AZUL),
    "numlab": st("numlab", fontSize=9, leading=12, textColor=SUAVE),
    "bullet": st("bullet", leftIndent=12, bulletIndent=2, spaceAfter=4),
}

def P(t, s="p"): return Paragraph(t, S[s])
def B(t): return Paragraph(t, S["bullet"], bulletText="•")

def tabla(filas, anchos, cab=True, zebra=True):
    datos = []
    for i, f in enumerate(filas):
        datos.append([Paragraph(c, S["celdab"] if (cab and i == 0) else S["celda"]) for c in f])
    t = Table(datos, colWidths=anchos, repeatRows=1 if cab else 0)
    est = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINEA),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if cab: est += [("BACKGROUND", (0, 0), (-1, 0), CREMA), ("LINEBELOW", (0, 0), (-1, 0), 0.8, AZUL)]
    t.setStyle(TableStyle(est))
    return t

def pie(canvas, doc):
    canvas.saveState()
    canvas.setFont("Lato", 8); canvas.setFillColor(SUAVE)
    canvas.drawString(20 * mm, 12 * mm, "Auditoría SEO y GEO de viviragradecidos.org · 9 de diciembre de 2026")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Página {doc.page}")
    canvas.setStrokeColor(LINEA); canvas.line(20 * mm, 16 * mm, A4[0] - 20 * mm, 16 * mm)
    canvas.restoreState()

doc = SimpleDocTemplate(SALIDA, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=22 * mm,
                        title="Auditoría SEO y GEO de viviragradecidos.org", author="Fundación Vivir Agradecidos · plataforma de contenido",
                        subject="Informe del 9 de diciembre de 2026")
ANCHO = A4[0] - 40 * mm
h = []

# ---------------- Portada / resumen
logo = os.path.join(RAIZ, "web", "public", "logo.png")
if os.path.exists(logo):
    im = Image(logo); r = im.imageWidth / im.imageHeight; im.drawHeight = 16 * mm; im.drawWidth = 16 * mm * r
    h += [im, Spacer(1, 8)]
h.append(P("Auditoría SEO y GEO del sitio viviragradecidos.org", "titulo"))
h.append(P("Informe del 9 de diciembre de 2026 · Hecho con los procedimientos abiertos de NotFair (licencia MIT) · 19 páginas, 7 sitemaps, robots y 38 enlaces revisados · Incluye lo corregido ese mismo día", "sub"))

h.append(P("En una línea", "h1"))
h.append(P("El sitio se deja rastrear y tiene buen contenido, pero lo que Google, WhatsApp y los buscadores de inteligencia artificial ven de él está mal presentado: descripciones con código, una portada que promociona un evento pasado, artículos sin autor identificable y fechas que no dicen nada. Casi todo se arregla con horas de trabajo, no con semanas."))

nums = [[P("5,1 / 10", "num"), P("48 / 100", "num"), P("66 / 100", "num"), P("60 / 100", "num")],
        [P("Portada, puntaje SEO de página", "numlab"), P("Portada, preparación GEO", "numlab"), P("Biografía de Br. David, GEO", "numlab"), P("Artículo de muestra, GEO (tope por falta de autor)", "numlab")]]
tn = Table(nums, colWidths=[ANCHO / 4] * 4)
tn.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CREMA), ("TOPPADDING", (0, 0), (-1, 0), 10), ("BOTTOMPADDING", (0, 1), (-1, 1), 10),
                        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
h += [Spacer(1, 6), tn, Spacer(1, 4)]
h.append(P("GEO es la preparación de una página para ser citada por ChatGPT, Claude, Perplexity o las respuestas de IA de Google. El puntaje describe preparación, no probabilidad de cita.", "chico"))

h.append(P("Qué se hizo", "h1"))
h.append(P("Se descargaron y analizaron, con un script propio y sin tocar nada del sitio, la portada, las páginas de Br. David (hub, biografía y artículos), Quiénes somos, Contacto, Frase del día, Libros y una ficha de libro, el blog, Donaciones, la landing de los cien años, el tema Gratitud, tres artículos, una categoría y el archivo de autor. Además robots.txt, los siete sitemaps, llms.txt, 38 enlaces internos y 11 páginas utilitarias del sitemap."))
h.append(P("Se siguieron como guía los procedimientos de auditoría de sitio, de página, de GEO, de sitemap, de metadatos, de datos estructurados y de enlaces de NotFair, que son documentos abiertos con licencia MIT: 46 procedimientos escritos como listas de verificación con criterios de evaluación, que un agente de IA sigue paso a paso. Lo que esos procedimientos piden de Search Console o Analytics quedó marcado como hueco, porque al momento de la auditoría no estaban conectados."))
h.append(P("Convención: <b>observado</b> es lo que se vio ese día en el HTML o los XML. <b>Estimado</b> es una inferencia. <b>Supuesto</b> es algo sin comprobar. <b>Hueco</b> es evidencia que el procedimiento pide y no hay.", "chico"))

# ---------------- Hallazgos
h.append(PageBreak())
h.append(P("Los hallazgos que más pesan", "h1"))
hallazgos = [
    ("1. Siete páginas principales muestran código en la descripción",
     "Br. David (hub), Quiénes somos, Contacto, Frase del día, Libros, la ficha de un libro y Artículos de Br. David tienen una meta description que empieza con <font face='Lato-It'>[smartslider3 slider=\"131\"] [lgc_column grid=\"33\"...]</font>. Es el texto que sale debajo del título en Google y en las vistas previas de WhatsApp, Instagram y mail. Viene del extracto automático de contenido viejo que ya no se renderiza. Observado."),
    ("2. La portada no dice qué es el sitio y está vencida",
     "El lema del sitio es el propio dominio, por eso el título es «Vivir Agradecidos – viviragradecidos.org» y la descripción de la organización en los datos estructurados dice solo «viviragradecidos.org». El encabezado principal es «La ESPIRAL de la VIDA». La descripción habla de «este julio» y el primer bloque invita a un encuentro del 15 de noviembre. Observado."),
    ("3. Los artículos no tienen autor identificable",
     "Las 1.388 entradas figuran escritas por la cuenta técnica «adminviviragradecidos», con avatar genérico, en los datos estructurados y en el archivo de autor. El texto dice que es de Br. David, pero la estructura no. Para un buscador de IA eso tapa la autoridad del contenido, y el procedimiento GEO lo trata como veto. Observado."),
    ("4. Las fechas de modificación no son confiables",
     "1.333 de las 1.388 entradas aparecen modificadas el 13 de noviembre de 2026 con segundos de diferencia entre sí, aunque fueron publicadas entre 2013 y 2026. Estimado: un re-guardado masivo. Google ignora la fecha cuando no es consistente, y los motores de IA la usan como señal de frescura. Observado."),
    ("5. El sitemap lleva a Google a páginas que no valen",
     "1.672 URLs, entre ellas 11 páginas de «gracias» y de prueba (donación exitosa, suscripción exitosa, actividades semanales ok) sin noindex, el archivo de la cuenta técnica, 82 categorías y 70 etiquetas, muchas con una sola entrada. Observado."),
    ("6. Encabezados rotos e imágenes sin descripción",
     "Quiénes somos tiene siete H1 y los párrafos marcados como H2. La biografía y la página de libros marcan párrafos enteros como H2. El hub de Br. David tiene dos H1 y 52 palabras. En las páginas revisadas la mayoría de las imágenes no tiene texto alternativo, incluidas 12 de las 14 tapas de libros y las fotos de Br. David. Estimado: etiquetas de encabezado usadas en Elementor para dar tamaño visual. Observado."),
    ("7. Los artículos no enlazan nada",
     "De 38 enlaces internos revisados ninguno está roto y 10 redirigen (menú viejo de libros y URLs sin barra). Pero los artículos casi no tienen enlaces en el cuerpo: no se enlazan entre sí ni a los libros o temas, y las fuentes de los textos traducidos se citan a veces, nunca con enlace. Observado."),
]
for t, cuerpo in hallazgos:
    h.append(KeepTogether([P(t, "h2"), P(cuerpo)]))

h.append(P("Lo que está bien", "h2"))
for t in ["HTTPS, redirecciones correctas de http y www, canonical limpio en páginas y entradas, un solo idioma declarado.",
          "El HTML llega completo desde el servidor, sin depender de JavaScript, y robots.txt no bloquea a ningún rastreador, tampoco a los de IA.",
          "Datos estructurados sin errores, generados por Jetpack: Organización, sitio, artículos y migas. Solo falta completarlos.",
          "Ningún enlace roto en la muestra. Pocos terceros cargados (Tag Manager, Perfit, WordPress.com)."]:
    h.append(B(t))

# ---------------- Prioridades
h.append(P("Cinco prioridades SEO", "h1"))
h.append(P("Esfuerzo: chico es horas, mediano es días, grande es semanas o requiere una decisión previa. Contenido es quien escribe; sitio es quien administra WordPress y Elementor.", "chico"))
h.append(tabla([
    ["#", "Qué", "Cambio propuesto", "Esfuerzo", "Quién"],
    ["1", "Descripciones con código en 7 páginas principales", "Escribir una descripción de 120 a 160 caracteres por página y cargarla en Jetpack SEO o en el extracto. Después repasar las 130 páginas buscando un corchete en la descripción.", "Chico (7), mediano (130)", "Contenido escribe, sitio carga"],
    ["2", "Portada vencida y sin lema", "Cambiar el lema del sitio en Ajustes generales (alimenta título, vista previa y datos de la organización). Encabezado que diga qué es el sitio. Descripción sin fecha. Quitar el bloque del 15 de noviembre.", "Chico", "Sitio, con texto de contenido"],
    ["3", "Sitemap e indexación", "Noindex a las páginas de gracias y prueba. Sacar del sitemap el autor técnico, las etiquetas y el formato de entrada. Decidir qué pasa con las categorías de una sola entrada.", "Mediano", "Sitio"],
    ["4", "Imágenes sin texto alternativo", "Cargar el alt en la biblioteca de medios, empezando por tapas de libros, fotos de Br. David e imágenes de navegación.", "Chico por página, mediano el sitio", "Contenido redacta, sitio carga"],
    ["5", "Encabezados rotos por Elementor", "Cambiar la etiqueta HTML de cada widget (H1 a H2, H2 a párrafo) sin tocar el estilo. Un solo H1 por página.", "Mediano, grande si se toca la plantilla de entradas", "Sitio"],
], [8 * mm, 34 * mm, 78 * mm, 26 * mm, 24 * mm]))
h.append(Spacer(1, 6))
h.append(P("Segundo nivel: corregir los 10 enlaces del menú que redirigen, enlazar los artículos entre sí y hacia libros y temas, medir la velocidad real con PageSpeed Insights antes de tocar nada, y decidir qué hacer con las tres versiones de la sección Temas que conviven.", "chico"))

h.append(P("Cinco prioridades GEO", "h1"))
h.append(tabla([
    ["#", "Qué", "Cambio propuesto", "Esfuerzo", "Quién"],
    ["1", "Autor real en los artículos", "Firma visible y autor en los datos estructurados como persona (Br. David Steindl-Rast o el columnista), con enlaces a Wikipedia y grateful.org, y crédito de traducción. Opción A: usuarios por autor y reasignar entradas. Opción B: campo de autor original en la plantilla. Levanta el veto que hoy tapa el puntaje.", "Mediano", "Sitio decide y configura, contenido completa biografías"],
    ["2", "Identidad de la organización", "Primero el lema. Después datos completos de la Organización (descripción real, razón social, perfiles, contacto) y una ficha de Persona para Br. David en la biografía. Quiénes somos con datos verificables: año de fundación, países, vínculo con grateful.org.", "Mediano", "Contenido datos, sitio marcado"],
    ["3", "Contenido citable", "Cada texto traducido con fuente y enlace, fecha original y traductor. Citas marcadas como tales. La Frase del día siempre con autor y obra. Una guía de carga de cinco líneas para quien publica.", "Chico por pieza, grande como proyecto", "Contenido"],
    ["4", "Fechas honestas", "No volver a re-guardar en masa. Si hace falta, con un script que no toque la fecha de modificación. Revisar la portada después de cada evento.", "Chico", "Sitio"],
    ["5", "Política de bots de IA", "Decidir si se deja pasar a los rastreadores de respuestas (OAI-SearchBot, Claude-SearchBot, PerplexityBot) y aparte a los de entrenamiento (GPTBot, ClaudeBot). Revisar la opción de WordPress.com sobre rastreadores de IA. Hoy robots.txt permite todo pero el hosting desafía a los rastreadores y no se sabe qué pasa con los reales.", "Chico", "Sitio"],
], [8 * mm, 32 * mm, 82 * mm, 24 * mm, 24 * mm]))

# ---------------- Huecos y balance
h.append(P("Lo que no se pudo medir", "h1"))
for t in ["<b>Search Console.</b> Al momento de la auditoría no estaba conectado: sin consultas, impresiones, clics, posiciones ni cobertura de indexación. No se sabe todavía qué páginas traen visitas ni si las descripciones con código afectaban los clics.",
          "<b>Analytics.</b> Sin sesiones ni conversiones (suscripciones a la Frase del día, donaciones).",
          "<b>Velocidad real.</b> Solo peso de recursos: la portada carga 244 KB de estilos y scripts y 600 KB de imágenes. No se midió con Lighthouse ni con datos de usuarios reales.",
          "<b>Acceso de los bots de IA.</b> Las pruebas con identidad de rastreador desde una IP común devuelven 403 con un desafío de JavaScript del hosting. Es anti-suplantación, no una política del sitio. Qué pasa con GPTBot o ClaudeBot verificados no se puede saber desde afuera.",
          "<b>Cobertura.</b> 19 páginas de 1.672 URLs. Es una muestra, no un rastreo completo.",
          "<b>Plan de WordPress.com.</b> Qué permite sobre sitemap, robots y plugins se supone pero no se verificó."]:
    h.append(B(t))
h.append(P("Search Console se conectó esa misma tarde, ver más abajo. Es lo que más cambia la próxima auditoría: permite saber qué buscan las personas que llegan y qué páginas vale la pena arreglar primero.", "p"))

h.append(P("Qué aportó usar los procedimientos de NotFair", "h1"))
h.append(P("<b>Sumó método.</b> Un orden completo de revisión que evitó olvidos (el sitemap de usuarios y las páginas de gracias salieron de ahí), la disciplina de separar observado, estimado y hueco, una tabla actualizada de rastreadores de IA, un árbol de decisión de datos estructurados que descarta lo que Google ya no muestra, y una rúbrica GEO con vetos que puso en el centro el problema del autor técnico. Estimado: entre un cuarto y un tercio menos de tiempo que armar lo mismo desde cero."))
h.append(P("<b>No sumó herramientas.</b> Los procedimientos son texto. Todo lo que mide se hizo con descargas y un script propio, que queda en el repositorio para repetir la auditoría. Más de la mitad del procedimiento depende de Search Console, que ahora ya está conectado. La rúbrica GEO está pensada para contenido comercial y encaja a medias con textos espirituales."))
h.append(P("<b>Balance.</b> La guía hizo más probable encontrar todos los problemas en una pasada y escribirlos con el grado de certeza correcto. Lo que más vale para la Fundación, más allá de esta auditoría, es el modelo: conocimiento de un oficio escrito como procedimientos modulares con criterios de evaluación, que un agente sigue según la tarea. Es la misma idea que conviene aplicar a los agentes de la plataforma de contenido. Para repetir la auditoría en tres meses alcanza con este informe y el script."))

h.append(P("Qué se corrigió esa misma tarde", "h1"))
h.append(P("Con el informe en mano se hicieron las correcciones chicas, todas verificadas después en el sitio publicado y registradas con el valor anterior y el nuevo para poder volver atrás."))
for t in ["<b>Lema del sitio.</b> De «viviragradecidos.org» a «Gratitud y enseñanzas de Br. David Steindl-Rast en español». Cambia el título de la portada, la vista previa al compartir y la descripción de la organización en los datos estructurados.",
          "<b>Descripciones.</b> La portada ya no habla de julio, y las siete páginas que mostraban código tienen una descripción real de 140 a 160 caracteres: Br. David, Quiénes somos, Contacto, Frase del día, Libros, la ficha de un libro y Artículos de Br. David.",
          "<b>Páginas fuera de Google.</b> Las 12 páginas de gracias y prueba quedaron con noindex, sin cambiar su estado, porque siguen siendo el destino de los formularios.",
          "<b>Imágenes.</b> Texto alternativo en 23 imágenes de la biblioteca: tapas de libros, fotos de Br. David, mosaicos de navegación y el logo.",
          "<b>Quiénes somos.</b> De siete H1 a uno, sin tocar el diseño.",
          "<b>Search Console.</b> Propiedad del sitio creada y verificada con la cuenta de la Fundación, y sitemap enviado. En dos o tres semanas va a haber datos de consultas, indexación y velocidad real, que es lo que faltó en esta auditoría."]:
    h.append(B(t))
h.append(P("Quedó para hacer a mano en el editor de Elementor, en tres clics: bajar el encabezado «La ESPIRAL de la VIDA» de la portada y ocultar el bloque del encuentro del 15 de noviembre. Lo mediano, sobre todo poner a Br. David como autor de los artículos, se decide con los datos de Search Console.", "p"))
h.append(Spacer(1, 10))
h.append(P("Informe completo con todas las tablas, URLs y evidencia: docs/analisis/notfair-seo-geo-sitio-2026-12-09.md en el repositorio de la plataforma. Captura del 9 de diciembre de 2026 entre las 11:20 y las 11:50, hora de Argentina.", "chico"))

doc.build(h, onFirstPage=pie, onLaterPages=pie)
print("escrito", SALIDA)
