"""
probar_publicar.py — Prueba el circuito de publicación con el switch que esté configurado.

Siempre empieza mostrando los modos activos. Después hace UNA cosa:

  python conectores/probar_publicar.py
      solo muestra los modos. No hace nada más.

  python conectores/probar_publicar.py --wordpress --titulo "Frase del día: ..." --texto "<p>...</p>"
      arma una entrada y hace lo que diga PUBLICAR_WORDPRESS (simulado / borrador / real).

  python conectores/probar_publicar.py --subir ruta/imagen.jpg --titulo "nombre para la biblioteca"
      sube la imagen a la biblioteca de medios de WordPress y devuelve la URL (según PUBLICAR_WORDPRESS).

  python conectores/probar_publicar.py --instagram --imagen https://... --texto "..."
      arma el posteo y hace lo que diga PUBLICAR_INSTAGRAM (simulado / real).

Con --texto-archivo ruta.txt el texto se lee de un archivo (para textos largos o con saltos de línea).
Si el modo es "real" pide confirmar escribiendo SI.
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publicar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wordpress", action="store_true")
    ap.add_argument("--instagram", action="store_true")
    ap.add_argument("--subir", metavar="ARCHIVO")
    ap.add_argument("--titulo", default="")
    ap.add_argument("--texto", default="")
    ap.add_argument("--texto-archivo", metavar="ARCHIVO")
    ap.add_argument("--imagen", default="", help="URL pública https de la imagen (Instagram)")
    ap.add_argument("--quien", default=os.environ.get("USERNAME") or os.environ.get("USER") or "")
    a = ap.parse_args()

    cfg = publicar.Config()
    r = cfg.resumen()
    print(f"Modos: WordPress = {r['wordpress']}   Instagram = {r['instagram']}")
    print(f"Claves: WordPress {'OK' if r['wp_configurado'] else 'FALTAN'}   Instagram {'OK' if r['ig_configurado'] else 'FALTAN'}")

    texto = a.texto
    if a.texto_archivo:
        texto = open(a.texto_archivo, encoding="utf-8").read()

    if a.subir:
        if not os.path.exists(a.subir):
            raise SystemExit(f"No existe {a.subir}")
        if cfg.modo_wp == "real" and input("  Sube la imagen al sitio (modo real). ¿Confirmás? (SI) ") != "SI":
            raise SystemExit("Cancelado.")
        res = publicar.subir_imagen_wordpress(cfg, a.subir, os.path.basename(a.subir), a.titulo or os.path.basename(a.subir), quien=a.quien)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if a.wordpress:
        if not a.titulo or not texto:
            raise SystemExit("Hacen falta --titulo y --texto (o --texto-archivo).")
        if cfg.modo_wp == "real" and input("  Modo REAL: se publica y sale por newsletter. ¿Confirmás? (SI) ") != "SI":
            raise SystemExit("Cancelado.")
        res = publicar.publicar_wordpress(cfg, a.titulo, texto, quien=a.quien)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if a.instagram:
        if not a.imagen or not texto:
            raise SystemExit("Hacen falta --imagen (URL https) y --texto (o --texto-archivo).")
        if cfg.modo_ig == "real" and input("  Modo REAL: lo ven los seguidores. ¿Confirmás? (SI) ") != "SI":
            raise SystemExit("Cancelado.")
        res = publicar.publicar_instagram(cfg, a.imagen, texto, quien=a.quien)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    print("\nNo se hizo nada. Opciones: --wordpress, --subir, --instagram (ver el encabezado del archivo).")


if __name__ == "__main__":
    main()
