#!/usr/bin/env python3
"""Mide elementos de un PDF/.ai (compatible PDF) o SVG en milímetros.

PDF:
  python3 medir.py arte.pdf [--pagina 1] [--min-mm 2] [--png mapa.png] [--texto "CE"]
    - Agrupa los trazados en bloques (símbolos, logos, textos trazados) y da ancho × alto en mm
      y posición (x, y desde la esquina superior izquierda de la TrimBox).
    - --png genera un mapa con cada bloque numerado para identificarlo visualmente.
    - --texto localiza un texto vivo y mide su caja y su altura de mayúscula aproximada.
  python3 medir.py arte.pdf --region X0 Y0 X1 Y1   (mm, desde la esquina sup. izq. de la TrimBox)
    - Mide la caja exacta de todo lo que cae dentro de la región.
SVG:
  python3 medir.py icono.svg [--ppi 96]
    - Caja de cada elemento en mm y longitud de trazado.
"""
import argparse, json, sys

PT2MM = 25.4 / 72


def r_mm(r, o):
    return {"x": round((r.x0 - o.x0) * PT2MM, 2), "y": round((r.y0 - o.y0) * PT2MM, 2),
            "ancho": round(r.width * PT2MM, 2), "alto": round(r.height * PT2MM, 2)}


def pdf(a):
    import pymupdf
    doc = pymupdf.open(a.archivo)
    page = doc[a.pagina - 1]
    origen = page.trimbox
    res = {"archivo": a.archivo, "pagina": a.pagina, "trim_mm": r_mm(origen, origen)}
    # Los fondos (trazados que ocupan más del 40 % de la TrimBox) se apartan: si no, lo engloban todo.
    area_trim = origen.width * origen.height
    todos = page.get_drawings()
    fondos = [d for d in todos if d["rect"].width * d["rect"].height > 0.4 * area_trim]
    dibujos = [d for d in todos if d not in fondos]
    res["fondos_ignorados"] = [r_mm(d["rect"], origen) for d in fondos]

    if a.region:
        x0, y0, x1, y1 = [v / PT2MM for v in a.region]
        reg = pymupdf.Rect(origen.x0 + x0, origen.y0 + y0, origen.x0 + x1, origen.y0 + y1)
        caja = pymupdf.Rect()
        for d in dibujos:
            if d["rect"].intersects(reg):
                caja |= d["rect"] & reg if not reg.contains(d["rect"]) else d["rect"]
        for b in page.get_text("dict")["blocks"]:
            if pymupdf.Rect(b["bbox"]).intersects(reg):
                caja |= pymupdf.Rect(b["bbox"]) & reg
        res["region"] = r_mm(caja, origen) if not caja.is_empty else None
    elif a.texto:
        hallados = []
        for r in page.search_for(a.texto):
            # altura de mayúscula ≈ 0,7 del cuerpo; se da el cuerpo real del span
            cuerpo = None
            for b in page.get_text("dict", clip=r)["blocks"]:
                for l in b.get("lines", []):
                    for s in l["spans"]:
                        if a.texto.lower() in s["text"].lower():
                            cuerpo = round(s["size"], 2)
            hallados.append({**r_mm(r, origen), "cuerpo_pt": cuerpo})
        res["texto"] = {"buscado": a.texto, "apariciones": hallados}
    else:
        bloques = []
        for i, r in enumerate(page.cluster_drawings(drawings=dibujos, x_tolerance=a.tol / PT2MM, y_tolerance=a.tol / PT2MM)):
            m = r_mm(r, origen)
            if max(m["ancho"], m["alto"]) >= a.min_mm:
                bloques.append({"id": len(bloques) + 1, **m})
        res["bloques"] = bloques
        if a.png:
            pix_page = page
            for b in bloques:
                rr = pymupdf.Rect(origen.x0 + b["x"] / PT2MM, origen.y0 + b["y"] / PT2MM,
                                  origen.x0 + (b["x"] + b["ancho"]) / PT2MM, origen.y0 + (b["y"] + b["alto"]) / PT2MM)
                pix_page.draw_rect(rr, color=(1, 0, 0), width=0.4)
                pix_page.insert_text(rr.tl + (0, -1), str(b["id"]), fontsize=6, color=(1, 0, 0))
            pix_page.get_pixmap(dpi=a.dpi).save(a.png)
            res["mapa"] = a.png
    print(json.dumps(res, ensure_ascii=False, indent=1))


def svg(a):
    from svgelements import SVG, Shape, Text
    doc = SVG.parse(a.archivo, ppi=a.ppi)
    k = 25.4 / a.ppi
    out = []
    for e in doc.elements():
        if isinstance(e, (Shape, Text)):
            bb = e.bbox()
            if not bb:
                continue
            x0, y0, x1, y1 = bb
            item = {"id": e.id, "tipo": type(e).__name__, "x": round(x0 * k, 2), "y": round(y0 * k, 2),
                    "ancho": round((x1 - x0) * k, 2), "alto": round((y1 - y0) * k, 2)}
            if isinstance(e, Shape):
                try:
                    item["longitud_mm"] = round(e.length() * k, 2)
                except Exception:
                    pass
                item["relleno"] = e.fill.hex if e.fill is not None and e.fill.value is not None else None
                item["trazo"] = e.stroke.hex if e.stroke is not None and e.stroke.value is not None else None
            out.append(item)
    total = None
    if out:
        x0 = min(i["x"] for i in out); y0 = min(i["y"] for i in out)
        x1 = max(i["x"] + i["ancho"] for i in out); y1 = max(i["y"] + i["alto"] for i in out)
        total = {"x": x0, "y": y0, "ancho": round(x1 - x0, 2), "alto": round(y1 - y0, 2)}
    lista = out if a.detalle else out[:30]
    print(json.dumps({"archivo": a.archivo, "caja_total_mm": total, "n_elementos": len(out),
                      "elementos": lista}, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--pagina", type=int, default=1)
    ap.add_argument("--min-mm", type=float, default=2.0)
    ap.add_argument("--tol", type=float, default=0.5, help="separación (mm) para agrupar trazados en un bloque")
    ap.add_argument("--png")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--texto")
    ap.add_argument("--region", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--ppi", type=float, default=96)
    ap.add_argument("--detalle", action="store_true", help="SVG: listar todos los elementos (por defecto, los 30 primeros)")
    a = ap.parse_args()
    (svg if a.archivo.lower().endswith(".svg") else pdf)(a)


if __name__ == "__main__":
    sys.exit(main())
