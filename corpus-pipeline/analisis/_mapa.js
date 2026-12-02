const docx=require('docx');
const {Document,Packer,Paragraph,TextRun,HeadingLevel,Table,TableRow,TableCell,WidthType,BorderStyle,ShadingType,AlignmentType}=docx;
const fs=require('fs');
const AMBER="F39C12", TINTA="1A1A1A", GRIS="F4F2EE";
const F="Arial";

function t(text,{b=false,sz=18,color=TINTA,it=false}={}){return new TextRun({text,bold:b,italics:it,size:sz,color,font:F});}
function p(runs,{sp=80,after=80,align}={}){return new Paragraph({spacing:{before:sp,after},alignment:align,children:Array.isArray(runs)?runs:[runs]});}
function h(text){return new Paragraph({spacing:{before:160,after:60},children:[new TextRun({text,bold:true,size:22,color:AMBER,font:F})]});}

// tabla de mapeo
const cols=[1500,3050,2450,1200,1160];
function cell(text,{b=false,sz=15,fill,color=TINTA}={}){
  return new TableCell({width:{size:0,type:WidthType.DXA},shading:fill?{type:ShadingType.CLEAR,fill}:undefined,
    margins:{top:40,bottom:40,left:60,right:60},
    children:(Array.isArray(text)?text:[text]).map(x=>new Paragraph({children:[new TextRun({text:x,bold:b,size:sz,color,font:F})]}))});
}
function row(cells,{fill}={}){return new TableRow({children:cells.map((c,i)=>cell(c,{fill,sz:14}))});}
const header=new TableRow({tableHeader:true,children:["Tarea del plan","Qué es (en criollo)","Cómo estamos","Esfuerzo","Orden"].map(x=>cell(x,{b:true,color:"FFFFFF",fill:AMBER,sz:15}))});
const filas=[
["C1 Set dorado + T1 banco de pruebas","Preguntas reales con su respuesta correcta, para poder MEDIR si mejora.","Falta. Es el prerrequisito de todo. Template ya armado para Amalia.","Bajo (Amalia, 3-4 días)","1°"],
["T2 Búsqueda híbrida (BM25 + vectorial)","Suma la 'palabra exacta' al buscador; rescata el vocabulario propio (esperanza ≠ expectativa).","No hecho. Prototipo ya probado; en nuestro setup es fácil (en memoria).","Bajo","2°"],
["T3 Reranker","Reordena leyendo consulta y pasaje juntos: lo mejor, arriba.","Tenemos uno casero (el modelo elige de ~15). Mejorable con uno por API.","Bajo / Medio","3°"],
["T4 Contextual retrieval + re-index","Que cada fragmento 'sepa' de qué capítulo y argumento viene.","No hecho. Reprocesa las 24.000 piezas (re-embeddear).","Alto","4°"],
["C2 ontología + T5 metadatos y procedencia","Los conceptos de Br. David (= taxonomía de Ama, ampliada) + etiquetas + que su palabra directa pese más.","Semilla hecha: taxonomía v0.1 + guardrail de voz. Falta la ontología con 'se distingue de'.","Medio / Alto (panel)","5°"],
["T6 modo composición + C5 plantillas","Pasar de 'buscar' a devolver un borrador estructurado (anzuelo, desarrollo, práctica, cierre).","No hecho. Es la Fase 2; se enlaza con el desarrollo de Juli.","Alto","6°"],
];
const table=new Table({columnWidths:cols,width:{size:9360,type:WidthType.DXA},
  rows:[header,...filas.map((f,i)=>new TableRow({children:f.map(c=>cell(c,{sz:14,fill:i%2?GRIS:undefined}))}))]});

function bullet(text){return new Paragraph({bullet:{level:0},spacing:{after:40},children:[new TextRun({text,size:16,color:TINTA,font:F})]});}

const doc=new Document({styles:{default:{document:{run:{font:F}}}},sections:[{
 properties:{page:{size:{width:12240,height:15840},margin:{top:900,bottom:900,left:1000,right:1000}}},
 children:[
  new Paragraph({spacing:{after:40},children:[new TextRun({text:"Mejora del buscador del corpus — lo que ya tenemos vs. el plan de Beto",bold:true,size:26,color:TINTA,font:F})]}),
  p(t("Fundación Vivir Agradecidos · preparado para la reunión · septiembre 2026",{sz:15,color:"7A7266",it:true}),{after:120}),
  p([t("En una línea: el plan es excelente y ambicioso, pero no arrancamos de cero — varias piezas ya están hechas o a medias. Los tres primeros pasos son baratos, no rompen nada de lo que anda, y atacan justo el problema de precisión que notó Beto.",{sz:16})],{after:120}),
  table,
  h("3 realidades de nuestro setup (para no prometer de más)"),
  bullet("Los vectores hoy NO están en Postgres/pgvector: viven en un archivo en memoria. Buena noticia: a nuestra escala, la búsqueda híbrida es aún más fácil (sumamos BM25 en memoria, sin migrar nada)."),
  bullet("El reranker abierto que sugieren (BGE) probablemente no entre en Streamlit gratis (sin GPU). Para nosotros conviene uno por API (Cohere / Jina / OpenAI). Detalle de hosting, nada grave."),
  bullet("El contextual retrieval sí implica re-embeddear las 24.000 piezas: costo bajo, pero es la fase delicada."),
  h("Lo que ya mostró el prototipo (BM25 sobre el corpus real)"),
  bullet("Distinciones firmadas (esperanza vs expectativa, gratuidad): BM25 trae justo los pasajes con el término exacto que el vectorial difumina. Éste es el win claro de la híbrida."),
  bullet("'Día del voluntariado': ni palabra exacta ni vector alcanzan solos (traen coincidencias sueltas). Ahí el que manda es el reranker + el modo composición, no la híbrida. (Honesto: es el caso de Beto.)"),
  bullet("En varias consultas aparece Br. David mezclado con facilitadores (ej. Hugo Mujica): por eso importa la ponderación por procedencia (T5)."),
  h("Decisiones que te tocan como PM (Beto las deja abiertas)"),
  bullet("Panel de expertos: quiénes y con cuánta dedicación (sugerido 4-6 personas, 3-5 hs/semana, ~9 semanas). Pato Grehan, Mario y quienes conozcan el mensaje."),
  bullet("Quién coordina el panel (por defecto Amalia, pero le suma carga) y tu propia dedicación (el plan asume 12 semanas sostenidas)."),
  bullet("Regla de oro del plan: los equipos se pasan archivos concretos (planillas, listas), no opiniones. Vos no definís qué distinciones del mensaje importan; el panel no opina de modelos técnicos."),
  p([t("Mi recomendación: arrancar por el set dorado (ya te dejé el template para Amalia) y, en paralelo, el prototipo de híbrida. El resto se decide con números.",{sz:16,b:true})],{sp:140}),
 ]
}]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync("Mapa-buscador-actual-vs-plan.docx",b);console.log("OK docx");});
