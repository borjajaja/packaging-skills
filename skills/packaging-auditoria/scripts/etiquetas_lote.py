#!/usr/bin/env python3
"""Genera etiquetas (de producto, de envío o de caja máster) en lote desde un CSV/XLSX y una plantilla JSON.

Salida: PDF vectorial con texto vivo (editable en Illustrator) y códigos en vector.
Una página por fila; con --por-archivo CAMPO, un PDF por fila nombrado con ese campo.

  python3 etiquetas_lote.py plantilla.json datos.csv -o etiquetas.pdf [--por-archivo pn]

Plantilla (coordenadas en mm desde la esquina superior izquierda del formato final):
{
  "ancho_mm": 100, "alto_mm": 150, "sangrado_mm": 0,
  "fuentes": {"Trebuchet": "/ruta/trebuc.ttf", "Trebuchet-Bold": "/ruta/trebucbd.ttf"},
  "elementos": [
    {"tipo": "texto", "texto": "{nombre}", "x": 5, "y": 10, "cuerpo": 12, "fuente": "Helvetica-Bold",
     "ancho_max": 90, "alinear": "izq|centro|der", "color_cmyk": [0,0,0,1]},
    {"tipo": "ean13",  "dato": "{ean}", "x": 5, "y": 20, "mag": 80},
    {"tipo": "gs1128", "dato": "(00){sscc}", "x": 5, "y": 60, "x_mm": 0.495, "alto_mm": 31.75},
    {"tipo": "qr",     "dato": "{url}", "x": 75, "y": 20, "lado": 20},
    {"tipo": "imagen", "ruta": "logo.svg", "x": 5, "y": 2, "ancho": 30},
    {"tipo": "rect",   "x": 0, "y": 0, "ancho": 100, "alto": 150, "grosor_pt": 0.5}
  ]
}
- En "texto", y es la LÍNEA BASE de la primera línea. En códigos, imágenes y rects, y es el borde SUPERIOR.
- {campo} se sustituye por la columna del mismo nombre. Si un SSCC o GTIN llega sin dígito de control
  (17 o 13 dígitos), se calcula y se añade.
- Fuentes no estándar: indicar el .ttf en "fuentes"; si no hay archivo, usar Helvetica y cambiarla en Illustrator.
"""
import argparse, csv, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codigos import modulos_ean13, modulos_gs1128, matriz_qr, digito_control  # noqa: E402

from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit


def leer_datos(ruta):
    if ruta.lower().endswith((".xlsx", ".xlsm")):
        import openpyxl
        ws = openpyxl.load_workbook(ruta, data_only=True).active
        filas = list(ws.iter_rows(values_only=True))
        cab = [str(c).strip() for c in filas[0]]
        return [{k: ("" if v is None else str(v)) for k, v in zip(cab, f)} for f in filas[1:] if any(f)]
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        muestra = f.read(4096); f.seek(0)
        dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t")
        return list(csv.DictReader(f, dialect=dialecto))


def completar_control(texto):
    def fix(m):
        ai, v = m.group(1), m.group(2)
        if ai == "00" and len(v) == 17 or ai in ("01", "02") and len(v) == 13:
            v += str(digito_control(v))
        return f"({ai}){v}"
    return re.sub(r"\((00|01|02)\)(\d+)", fix, texto)


class Lienzo:
    def __init__(self, c, alto_total, s):
        self.c, self.H, self.s = c, alto_total, s  # s = sangrado (mm)

    def X(self, x):
        return (x + self.s) * mm

    def Y(self, y):  # de "mm desde arriba" a puntos desde abajo
        return (self.H - self.s - y) * mm

    def barras(self, bits, x, y, X, h, guardas=(), ext=0):
        c = self.c
        i = 0
        while i < len(bits):
            if bits[i] == "1":
                j = i
                while j < len(bits) and bits[j] == "1":
                    j += 1
                hh = h + (ext if i in guardas else 0)
                c.rect(self.X(x + i * X), self.Y(y + hh), (j - i) * X * mm, hh * mm, stroke=0, fill=1)
                i = j
            else:
                i += 1


def dibuja(lz, el, fila):
    c = lz.c
    sub = lambda t: t.format_map({k: (v or "").strip() for k, v in fila.items()})
    c.setFillColorCMYK(0, 0, 0, 1)
    c.setStrokeColorCMYK(0, 0, 0, 1)
    t = el["tipo"]
    if t == "texto":
        texto = sub(el["texto"])
        fuente, cuerpo = el.get("fuente", "Helvetica"), el.get("cuerpo", 8)
        if "color_cmyk" in el:
            c.setFillColorCMYK(*el["color_cmyk"])
        lineas = []
        for parrafo in texto.split("\n"):
            lineas += simpleSplit(parrafo, fuente, cuerpo, el["ancho_max"] * mm) if el.get("ancho_max") else [parrafo]
        to = c.beginText()
        to.setFont(fuente, cuerpo, leading=el.get("interlineado", 1.2) * cuerpo)
        alin = el.get("alinear", "izq")
        # un único objeto de texto por bloque (párrafo editable en Illustrator)
        for k, ln in enumerate(lineas):
            w = pdfmetrics.stringWidth(ln, fuente, cuerpo)
            x = el["x"] * mm
            if alin == "centro":
                x += ((el.get("ancho_max", 0) * mm) - w) / 2
            elif alin == "der":
                x += (el.get("ancho_max", 0) * mm) - w
            to.setTextOrigin(x + lz.s * mm, lz.Y(el["y"]) - k * el.get("interlineado", 1.2) * cuerpo)
            to.textOut(ln)
        c.drawText(to)
    elif t == "ean13":
        full, bits, guardas = modulos_ean13(completar_control_ean(sub(el["dato"])))
        X = 0.33 * el.get("mag", 100) / 100
        h = el.get("alto_mm", 22.85 * el.get("mag", 100) / 100)
        x0 = el["x"] + 11 * X
        lz.barras(bits, x0, el["y"], X, h, guardas, 5 * X)
        fs = 9 * X / 25.4 * 72  # mm → pt
        yb = el["y"] + h + 0.3 + 0.72 * 9 * X  # línea base: dígitos justo bajo las barras cortas
        c.setFont("Helvetica", fs)
        c.drawRightString(lz.X(x0 - 1.5 * X), lz.Y(yb), full[0])
        c.drawCentredString(lz.X(x0 + 24 * X), lz.Y(yb), full[1:7])
        c.drawCentredString(lz.X(x0 + 71 * X), lz.Y(yb), full[7:])
    elif t == "gs1128":
        hri, bits = modulos_gs1128(completar_control(sub(el["dato"])))
        X, h = el.get("x_mm", 0.495), el.get("alto_mm", 31.75)
        x0 = el["x"] + 10 * X
        lz.barras(bits, x0, el["y"], X, h)
        fs = el.get("cuerpo_hri", 9)
        c.setFont("Helvetica", fs)
        c.drawCentredString(lz.X(x0 + len(bits) * X / 2), lz.Y(el["y"] + h + 1) - fs, hri)
    elif t == "qr":
        m, _ = matriz_qr(sub(el["dato"]))
        n = len(m)
        mod = el.get("lado", 20) / (n + 8)
        for yy, f in enumerate(m):
            for xx, v in enumerate(f):
                if v:
                    c.rect(lz.X(el["x"] + (xx + 4) * mod), lz.Y(el["y"] + (yy + 5) * mod), mod * mm, mod * mm, stroke=0, fill=1)
    elif t == "imagen":
        ruta = sub(el["ruta"])
        if ruta.lower().endswith(".svg"):
            from svglib.svglib import svg2rlg
            from reportlab.graphics import renderPDF
            d = svg2rlg(ruta)
            k = el["ancho"] * mm / d.width
            d.scale(k, k)
            renderPDF.draw(d, c, lz.X(el["x"]), lz.Y(el["y"]) - d.height * k)
        else:
            from reportlab.lib.utils import ImageReader
            ir = ImageReader(ruta)
            iw, ih = ir.getSize()
            w = el["ancho"] * mm
            hgt = w * ih / iw
            c.drawImage(ir, lz.X(el["x"]), lz.Y(el["y"]) - hgt, w, hgt, mask="auto")
    elif t == "rect":
        c.setLineWidth(el.get("grosor_pt", 0.5))
        c.rect(lz.X(el["x"]), lz.Y(el["y"] + el["alto"]), el["ancho"] * mm, el["alto"] * mm, stroke=1, fill=0)
    else:
        raise SystemExit(f"Tipo de elemento desconocido: {t}")


def completar_control_ean(v):
    d = re.sub(r"\D", "", v)
    return d + str(digito_control(d)) if len(d) == 12 else d


def nueva_pagina(c, P):
    s = P.get("sangrado_mm", 0)
    W, H = P["ancho_mm"] + 2 * s, P["alto_mm"] + 2 * s
    c.setPageSize((W * mm, H * mm))
    if s:
        c.setTrimBox((s * mm, s * mm, (W - s) * mm, (H - s) * mm))
        c.setBleedBox((0, 0, W * mm, H * mm))
    return Lienzo(c, H, s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plantilla")
    ap.add_argument("datos")
    ap.add_argument("-o", "--salida", default="etiquetas.pdf")
    ap.add_argument("--por-archivo", metavar="CAMPO")
    a = ap.parse_args()
    P = json.load(open(a.plantilla, encoding="utf-8"))
    for nombre, ruta in P.get("fuentes", {}).items():
        pdfmetrics.registerFont(TTFont(nombre, ruta))
    filas = leer_datos(a.datos)

    def render(c, fila):
        lz = nueva_pagina(c, P)
        for el in P["elementos"]:
            dibuja(lz, el, fila)
        c.showPage()

    generados = []
    if a.por_archivo:
        os.makedirs(a.salida, exist_ok=True)
        for fila in filas:
            nombre = re.sub(r"[^\w.\- ]", "_", fila[a.por_archivo]) + ".pdf"
            ruta = os.path.join(a.salida, nombre)
            c = canvas.Canvas(ruta)
            render(c, fila); c.save(); generados.append(ruta)
    else:
        c = canvas.Canvas(a.salida)
        for fila in filas:
            render(c, fila)
        c.save(); generados.append(a.salida)
    print(json.dumps({"filas": len(filas), "archivos": generados}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
