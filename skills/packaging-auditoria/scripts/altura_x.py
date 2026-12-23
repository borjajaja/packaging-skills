#!/usr/bin/env python3
"""Mide la altura de la x (x-height) del texto vivo de un PDF, en mm.

  python3 altura_x.py ARTE.pdf [--min 1.2] [--pagina 1]

La ley fija la altura de la x, no el cuerpo: 1,2 mm en alimentos (0,9 mm si la cara mayor mide
menos de 80 cm²). La toma de la fuente incrustada; si no puede leerla, usa 0,5 × cuerpo y lo marca
como estimado. El texto trazado no se puede leer: se mide con medir.py --region sobre una x.
"""
import argparse, io, json
import pymupdf

PT = 25.4 / 72


def proporciones(doc, pag):
    """nombre de fuente -> altura de la x / cuerpo."""
    out = {}
    for f in pag.get_fonts(full=True):
        nombre, buf = f[3].split("+")[-1], None
        try:
            buf = doc.extract_font(f[0])[3]
        except Exception:
            pass
        if not buf:
            continue
        try:
            from fontTools.ttLib import TTFont
            h = TTFont(io.BytesIO(buf), lazy=True)
            v = getattr(h["OS/2"], "sxHeight", 0) / h["head"].unitsPerEm if "OS/2" in h else 0
            if .3 < v < .75:
                out[nombre] = v
                continue
        except Exception:
            pass
        try:
            v = pymupdf.Font(fontbuffer=buf).glyph_bbox(ord("x")).y1
            if .3 < v < .75:
                out[nombre] = v
        except Exception:
            pass
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pdf"); a.add_argument("--min", type=float, default=1.2); a.add_argument("--pagina", type=int)
    a = a.parse_args()
    doc = pymupdf.open(a.pdf, filetype="pdf")
    res = []
    for i, p in enumerate(doc, 1):
        if a.pagina and i != a.pagina:
            continue
        prop, vivos = proporciones(doc, p), 0
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if not s["text"].strip():
                        continue
                    vivos += 1
                    # Helvetica y Arial sin incrustar: 0,523
                    k = prop.get(s["font"]) or (.523 if any(n in s["font"] for n in ("Helvetica", "Arial")) else None)
                    x = (k or .5) * s["size"] * PT
                    if x < a.min - .005:
                        res.append({"pagina": i, "x_mm": round(x, 2), "cuerpo_pt": round(s["size"], 1),
                                    "cuerpo_necesario_pt": round(a.min / PT / (k or .5), 1),
                                    "estimado": k is None, "texto": s["text"].strip()[:60],
                                    "pos_mm": [round(v * PT, 1) for v in s["bbox"][:2]]})
        if not vivos:
            print(f"AVISO p{i}: sin texto vivo (trazado). Mide una x con medir.py --region")
    print(json.dumps({"minimo_mm": a.min, "por_debajo": res}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
