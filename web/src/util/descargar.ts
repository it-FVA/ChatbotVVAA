// (15/12, documento de Beto) Descargar la pieza en JPG desde el navegador: un <a download> con una URL de objeto (blob).
// Las imágenes de WordPress son de otro origen: `download` en un link directo no funciona, por eso se baja el blob primero.

/** Dispara la descarga de `url` (una URL de objeto o del mismo origen) con ese nombre de archivo. */
export function descargarUrl(url: string, nombre: string) {
  const a = document.createElement("a");
  a.href = url;
  a.download = nombre;
  a.rel = "noreferrer";
  document.body.appendChild(a);
  a.click();
  a.remove();
}

/** Baja una imagen de otro origen como blob y la descarga; si el otro origen no deja (CORS), la abre en otra pestaña. */
export async function descargarImagenRemota(url: string, nombre: string) {
  try {
    const r = await fetch(url, { mode: "cors" });
    if (!r.ok) throw new Error(String(r.status));
    const blob = await r.blob();
    const objeto = URL.createObjectURL(blob);
    descargarUrl(objeto, nombre);
    window.setTimeout(() => URL.revokeObjectURL(objeto), 10_000);
    return true;
  } catch {
    window.open(url, "_blank", "noopener");
    return false;
  }
}

/** Nombre de archivo para la pieza: `<título o frase>-<formato>-<1080|2160>.jpg`, sin acentos ni espacios. */
export function nombreArchivoPieza(base: string, formato: string | null | undefined, escala: 1 | 2) {
  const limpio = (base || "pieza")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-+|-+$/g, "")
    .toLowerCase()
    .slice(0, 40) || "pieza";
  return `${limpio}-${formato || "cuadrado"}-${1080 * escala}.jpg`;
}
