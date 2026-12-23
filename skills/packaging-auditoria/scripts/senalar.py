#!/usr/bin/env python3
"""Señala los hallazgos de la auditoría sobre el arte, con el número de la tabla.

Uso: senalar.py figuras.json [-o CARPETA] [--hallazgos 1,2,3,M1]

figuras.json:
{"figuras": [{
  "salida": "fig2.jpg",
  "archivo": "ARTE.pdf",          PDF, .ai con compatibilidad PDF, o imagen
  "pagina": 1,
  "recorte": [x0, y0, x1, y1],    mm de la página, igual que medir.py (en imágenes, px). Opcional
  "girar": 180,                   0/90/180/270 para dejar el panel como se lee
  "ancho_px": 2000,
  "letra": 32,                    cuerpo de los números, en px
  "marcas": [{
    "n": "1",                     número de la tabla ("1", "M3") o texto en marcas de tipo ref/hueco
    "caja": [x0, y0, x1, y1],     mm de la página SIN girar: el script las gira
    "sev": "critico",             critico | importante | mejora | ref | hueco
    "pos": "l",                   lado del número: l r t b, o esquina tl tr bl br, ya con la figura girada
    "falta": true,                línea discontinua: falta algo o es el sitio propuesto
    "texto": "falta el email"     opcional, se añade al número
  }]}]}

Avisa de números que se pisan, de marcas fuera del recorte y, con --hallazgos,
de los números de la tabla que no están en ninguna figura.
"""
import argparse, glob, json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

COL = {"critico": (183, 28, 28), "importante": (214, 104, 0), "mejora": (138, 112, 0),
       "ref": (0, 114, 188), "hueco": (0, 135, 68)}
K = 72 / 25.4


def fuente(px):
    for pat in ("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "Arial*Bold*.ttf"):
        f = glob.glob("/usr/share/fonts/**/" + pat, recursive=True)
        if f:
            return ImageFont.truetype(f[0], px)
    for nombre in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"):   # Windows y macOS
        try:
            return ImageFont.truetype(nombre, px)
        except OSError:
            pass
    return ImageFont.load_default(px)


def cargar(fig):
    ruta, ancho = fig["archivo"], fig.get("ancho_px", 2000)
    giro = fig.get("girar", 0) % 360
    if giro % 90:
        sys.exit("girar tiene que ser 0, 90, 180 o 270")
    if ruta.lower().endswith((".pdf", ".ai")):
        import pymupdf
        pag = pymupdf.open(ruta, filetype="pdf")[fig.get("pagina", 1) - 1]
        rec = fig.get("recorte") or [v / K for v in pag.rect]
        base = (rec[2] - rec[0]) if giro in (0, 180) else (rec[3] - rec[1])
        esc = ancho / base
        px = pag.get_pixmap(matrix=pymupdf.Matrix(esc / K, esc / K), alpha=False,
                            clip=pymupdf.Rect(*[v * K for v in rec]))
        im = Image.frombytes("RGB", (px.width, px.height), px.samples)
    else:
        im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
        rec = fig.get("recorte") or [0, 0, im.width, im.height]
        im = im.crop([int(v) for v in rec])
        esc = ancho / (im.width if giro in (0, 180) else im.height)
        im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    return im.rotate(-giro, expand=True), rec, esc, giro


def girar(caja, rec, esc, giro):
    """mm de la página -> px de la figura girada (giro en sentido horario)."""
    W, H = (rec[2] - rec[0]) * esc, (rec[3] - rec[1]) * esc
    pts = []
    for x, y in ((caja[0], caja[1]), (caja[2], caja[3])):
        x, y = (x - rec[0]) * esc, (y - rec[1]) * esc
        pts.append({0: (x, y), 90: (H - y, x), 180: (W - x, H - y), 270: (y, W - x)}[giro])
    xs, ys = zip(*pts)
    return [min(xs), min(ys), max(xs), max(ys)]


def discontinua(d, r, col, lw, t=14):
    for y in (r[1], r[3]):
        x = r[0]
        while x < r[2]:
            d.line((x, y, min(x + t, r[2]), y), fill=col, width=lw); x += 2 * t
    for x in (r[0], r[2]):
        y = r[1]
        while y < r[3]:
            d.line((x, y, x, min(y + t, r[3])), fill=col, width=lw); y += 2 * t


def dibujar(fig, carpeta):
    im, rec, esc, giro = cargar(fig)
    fs = fig.get("letra", 32)
    lw, pad, m = max(3, fs // 8), fs * .15, int(fs * 1.8)
    c = Image.new("RGB", (im.width + 2 * m, im.height + 2 * m), "white")
    c.paste(im, (m, m))
    d, F, etiquetas = ImageDraw.Draw(c), fuente(fs), []
    for k in fig["marcas"]:
        q = girar(k["caja"], rec, esc, giro)
        if q[2] < 0 or q[3] < 0 or q[0] > im.width or q[1] > im.height:
            print(f"AVISO {fig['salida']}: la marca {k['n']} queda fuera del recorte")
        r = [m + q[0] - pad, m + q[1] - pad, m + q[2] + pad, m + q[3] + pad]
        col = COL[k.get("sev", "importante")]
        discontinua(d, r, col, lw) if k.get("falta") else d.rectangle(r, outline=col, width=lw)
        txt = str(k["n"]) + (" · " + k["texto"] if k.get("texto") else "")
        w, h, p = d.textlength(txt, font=F) + fs * .6, fs * 1.25, k.get("pos", "tl")
        if len(p) == 1:
            X = {"l": r[0] - w, "r": r[2]}.get(p, (r[0] + r[2] - w) / 2)
            Y = {"t": r[1] - h, "b": r[3]}.get(p, (r[1] + r[3] - h) / 2)
        else:
            Y = r[1] - h if p[0] == "t" else r[3]
            X = r[0] if p[1] == "l" else r[2] - w
        X, Y = min(max(X, 0), c.width - w), min(max(Y, 0), c.height - h)
        etiquetas.append((txt, col, (X, Y, X + w, Y + h)))
    for i, (txt, col, b) in enumerate(etiquetas):      # los números, encima de todos los marcos
        d.rounded_rectangle(b, radius=fs * .25, fill=col, outline="white", width=2)
        d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), txt, font=F, fill="white", anchor="mm")
        for t2, _, b2 in etiquetas[:i]:
            if b[0] < b2[2] and b2[0] < b[2] and b[1] < b2[3] and b2[1] < b[3]:
                print(f"AVISO {fig['salida']}: se pisan los números {t2} y {txt}; cambia pos o amplía la zona")
    ruta = os.path.join(carpeta, fig["salida"])
    c.save(ruta, quality=90)
    print(f"{ruta} {c.width}x{c.height}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("json"); a.add_argument("-o", "--salida", default=".")
    a.add_argument("--hallazgos", help="todos los números de la tabla, separados por comas")
    a = a.parse_args()
    figs = json.load(open(a.json, encoding="utf8"))["figuras"]
    os.makedirs(a.salida, exist_ok=True)
    for f in figs:
        dibujar(f, a.salida)
    if a.hallazgos:
        tabla = {x.strip() for x in a.hallazgos.split(",") if x.strip()}
        vistos = {str(k["n"]) for f in figs for k in f["marcas"] if k.get("sev") not in ("ref", "hueco")}
        print("Sin señalar:", ", ".join(sorted(tabla - vistos)) or "ninguno")
        if vistos - tabla:
            print("AVISO: marcados pero no están en la tabla:", ", ".join(sorted(vistos - tabla)))


if __name__ == "__main__":
    main()
