#!/usr/bin/env python3
"""A partir de un troquel (dieline), genera las líneas de sangrado y de margen de seguridad,
y comprueba qué elementos del arte invaden el margen de seguridad.

  python3 sangrado.py troquel.svg  [--color "#ff00ff"] [--sangrado 3] [--seguridad 3] -o guias.svg
  python3 sangrado.py arte.pdf --pagina 1 [--color "#ff00ff"] [...] -o guias.svg [--comprobar]

- Toma los trazados del color indicado (el de la capa de troquel); sin --color, usa la forma cerrada más grande.
- Une los trazados, desplaza el contorno hacia fuera (sangrado) y hacia dentro (seguridad) con pyclipper.
- Las curvas se aproximan con polilínea fina (tolerancia 0,01 mm): válido como guía, no como troquel de corte.
- --comprobar (solo PDF): lista los bloques de texto y gráficos que salen del margen de seguridad.
"""
import argparse, io, json, sys
import pyclipper
from svgelements import SVG, Shape, Color

ESC = 1000  # pyclipper trabaja en enteros: 1 unidad = 1/1000 mm


def poligonos_svg(fuente, ppi, color):
    doc = SVG.parse(fuente, ppi=ppi)
    k = 25.4 / ppi
    formas = []
    for e in doc.elements():
        if not isinstance(e, Shape):
            continue
        if color:
            trazo = e.stroke if e.stroke is not None and e.stroke.value is not None else None
            relleno = e.fill if e.fill is not None and e.fill.value is not None else None
            if not any(c is not None and Color(c).hex[:7].lower() == color.lower() for c in (trazo, relleno)):
                continue
        try:
            from svgelements import Path
            p = Path(e)
            L = p.length() * k
        except Exception:
            continue
        if L <= 0:
            continue
        n = max(16, int(L / 0.2))  # un punto cada 0,2 mm
        pts = [p.point(i / n) for i in range(n + 1)]
        formas.append([(int(q.x * k * ESC), int(q.y * k * ESC)) for q in pts])
    return formas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--pagina", type=int, default=1)
    ap.add_argument("--color", help="hex del trazado del troquel, p. ej. #ec008c")
    ap.add_argument("--sangrado", type=float, default=3.0)
    ap.add_argument("--seguridad", type=float, default=3.0)
    ap.add_argument("--ppi", type=float, default=96)
    ap.add_argument("--comprobar", action="store_true")
    ap.add_argument("-o", "--salida", default="guias.svg")
    a = ap.parse_args()

    es_pdf = not a.archivo.lower().endswith(".svg")
    if es_pdf:
        import pymupdf
        page = pymupdf.open(a.archivo)[a.pagina - 1]
        fuente, ppi = io.StringIO(page.get_svg_image(text_as_path=False)), 72
    else:
        fuente, ppi = a.archivo, a.ppi

    formas = poligonos_svg(fuente, ppi, a.color)
    if not formas:
        raise SystemExit("No se han encontrado trazados del troquel (revisa --color).")
    if not a.color:
        formas = [max(formas, key=lambda f: abs(pyclipper.Area(f)))]

    pc = pyclipper.Pyclipper()
    pc.AddPaths(formas, pyclipper.PT_SUBJECT, True)
    union = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    def offset(d):
        co = pyclipper.PyclipperOffset(arc_tolerance=0.01 * ESC)
        co.AddPaths(union, pyclipper.JT_MITER, pyclipper.ET_CLOSEDPOLYGON)
        return pyclipper.CleanPolygons(co.Execute(d * ESC))

    capas = {"troquel": union, "sangrado": offset(a.sangrado), "seguridad": offset(-a.seguridad)}
    xs = [x for p in capas["sangrado"] for x, _ in p]; ys = [y for p in capas["sangrado"] for _, y in p]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)

    def d(polys):
        return " ".join("M" + " L".join(f"{(x - x0)/ESC:.3f},{(y - y0)/ESC:.3f}" for x, y in p) + " Z" for p in polys)

    colores = {"troquel": "#EC008C", "sangrado": "#00AEEF", "seguridad": "#00A651"}
    w, h = (x1 - x0) / ESC, (y1 - y0) / ESC
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.3f}mm" height="{h:.3f}mm" viewBox="0 0 {w:.3f} {h:.3f}">']
    for n, polys in capas.items():
        svg.append(f'<g id="{n}"><path d="{d(polys)}" fill="none" stroke="{colores[n]}" stroke-width="0.25"/></g>')
    svg.append("</svg>")
    open(a.salida, "w").write("\n".join(svg))

    res = {"salida": a.salida, "tam_con_sangrado_mm": [round(w, 2), round(h, 2)],
           "area_troquel_cm2": round(sum(abs(pyclipper.Area(p)) for p in union) / ESC**2 / 100, 2),
           "nota": "Origen del SVG = esquina superior izquierda de la caja de sangrado."}

    if es_pdf and a.comprobar:
        import pymupdf
        seg = capas["seguridad"]
        fuera = []
        k = 72 / 25.4
        def dentro(xm, ym):
            return any(pyclipper.PointInPolygon((int(xm * ESC), int(ym * ESC)), p) != 0 for p in seg)
        elems = [("texto", b["bbox"], " ".join(s["text"] for l in b.get("lines", []) for s in l["spans"])[:50])
                 for b in page.get_text("dict")["blocks"] if b.get("type") == 0]
        tb = page.trimbox
        dib = [d for d in page.get_drawings() if d["rect"].width * d["rect"].height <= 0.4 * tb.width * tb.height]
        if dib:
            elems += [("gráfico", tuple(r), "") for r in page.cluster_drawings(drawings=dib)]
        for tipo, bb, txt in elems:
            r = pymupdf.Rect(bb)
            esquinas = [(r.x0 / k, r.y0 / k), (r.x1 / k, r.y0 / k), (r.x0 / k, r.y1 / k), (r.x1 / k, r.y1 / k)]
            if not all(dentro(*e) for e in esquinas):
                # descarta los propios trazados del troquel y fondos que deben sangrar
                fuera.append({"tipo": tipo, "texto": txt, "caja_mm": [round(v, 1) for v in (r.x0/k, r.y0/k, r.x1/k, r.y1/k)]})
        res["fuera_de_margen_seguridad"] = fuera
        res["nota_comprobar"] = "Coordenadas de la página PDF. Ignorar fondos que deben sangrar y el propio troquel."
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.exit(main())
