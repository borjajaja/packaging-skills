#!/usr/bin/env python3
"""Preflight técnico de un PDF (o .ai con compatibilidad PDF) de packaging, etiqueta o manual.

Informa por página: cajas (Media/Trim/Bleed) y sangrado en mm, fuentes (incrustadas o no),
texto vivo y su cuerpo mínimo, imágenes (ppi efectivos y espacio de color), espacios de color
usados en vectores (RGB/CMYK/gris/tintas planas), sobreimpresión, y textos prohibidos/obligatorios.

Uso:
  python3 preflight.py ARCHIVO.pdf [--min-pt 6] [--min-ppi 300] [--sangrado-mm 3]
                       [--prohibido TEXTO ...] [--requerido TEXTO ...] [--json salida.json]
"""
import argparse, json, re, sys
import pymupdf
import pikepdf

PT2MM = 25.4 / 72


def mm(v):
    return round(v * PT2MM, 2)


def cajas(page):
    mb = page.mediabox
    out = {"media_mm": [mm(mb.width), mm(mb.height)]}
    for nombre, attr in (("trim", "trimbox"), ("bleed", "bleedbox")):
        r = getattr(page, attr)
        out[f"{nombre}_mm"] = [mm(r.width), mm(r.height)]
    t, b = page.trimbox, page.bleedbox
    if t != page.mediabox or b != page.mediabox:
        out["sangrado_mm"] = {
            "izq": mm(t.x0 - b.x0), "der": mm(b.x1 - t.x1),
            "sup": mm(t.y0 - b.y0), "inf": mm(b.y1 - t.y1),
        }
    else:
        out["sangrado_mm"] = None  # sin TrimBox/BleedBox definidos
    return out


def textos(page):
    tamanos, spans_peq, texto = [], [], []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if not s["text"].strip():
                    continue
                tamanos.append(s["size"])
                texto.append(s["text"])
                spans_peq.append((round(s["size"], 2), s["font"], s["text"][:60]))
    return tamanos, spans_peq, " ".join(texto)


def imagenes(page):
    out = []
    for info in page.get_image_info(xrefs=True):
        bb = pymupdf.Rect(info["bbox"])
        if bb.is_empty or bb.width == 0:
            continue
        ppi_x = info["width"] / (bb.width / 72)
        ppi_y = info["height"] / (bb.height / 72)
        out.append({
            "xref": info.get("xref"),
            "px": [info["width"], info["height"]],
            "tam_mm": [mm(bb.width), mm(bb.height)],
            "ppi_efectivo": round(min(ppi_x, ppi_y)),
            "espacio_color": {1: "Gris", 3: "RGB", 4: "CMYK"}.get(info.get("colorspace"), str(info.get("colorspace"))),
        })
    return out


OPS = {"rg": "RGB", "RG": "RGB", "k": "CMYK", "K": "CMYK", "g": "Gris", "G": "Gris"}


def _recorre_contenido(obj, recursos, acc, vistos):
    try:
        instr = pikepdf.parse_content_stream(obj)
    except Exception:
        return
    for operandos, op in instr:
        o = str(op)
        if o in OPS:
            acc["operadores"][OPS[o]] = acc["operadores"].get(OPS[o], 0) + 1
        elif o in ("cs", "CS") and operandos:
            acc["espacios_nombrados"].add(str(operandos[0]))
        elif o == "Do" and operandos and recursos is not None:
            xobjs = recursos.get("/XObject", {})
            x = xobjs.get(operandos[0])
            if x is not None and x.get("/Subtype") == "/Form" and x.objgen not in vistos:
                vistos.add(x.objgen)
                _colores_recursos(x.get("/Resources"), acc)
                _recorre_contenido(x, x.get("/Resources", recursos), acc, vistos)


def _describe_cs(cs):
    if isinstance(cs, pikepdf.Array) and len(cs):
        tipo = str(cs[0])
        if tipo == "/Separation":
            return f"Tinta plana: {str(cs[1]).lstrip('/')}"
        if tipo == "/DeviceN":
            return "DeviceN: " + ", ".join(str(n).lstrip("/") for n in cs[1])
        if tipo == "/ICCBased":
            n = int(cs[1].get("/N", 0))
            return {1: "ICC Gris", 3: "ICC RGB", 4: "ICC CMYK"}.get(n, "ICC")
        return tipo.lstrip("/")
    return str(cs).lstrip("/")


def _colores_recursos(res, acc):
    if res is None:
        return
    for _, cs in (res.get("/ColorSpace") or {}).items():
        acc["espacios"].add(_describe_cs(cs))
    for _, gs in (res.get("/ExtGState") or {}).items():
        if gs.get("/OP") is True or gs.get("/op") is True:
            acc["sobreimpresion"] = True


def colores(pdf, i):
    pg = pdf.pages[i]
    acc = {"operadores": {}, "espacios": set(), "espacios_nombrados": set(), "sobreimpresion": False}
    _colores_recursos(pg.obj.get("/Resources"), acc)
    _recorre_contenido(pg, pg.obj.get("/Resources"), acc, set())
    return {
        "vectores_por_modo": acc["operadores"],
        "espacios_definidos": sorted(acc["espacios"]),
        "sobreimpresion": acc["sobreimpresion"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--min-pt", type=float, default=6.0, help="cuerpo mínimo de texto aceptable (pt)")
    ap.add_argument("--min-ppi", type=int, default=300)
    ap.add_argument("--sangrado-mm", type=float, default=3.0)
    ap.add_argument("--prohibido", nargs="*", default=[], help="textos que NO deben aparecer (p. ej. modelo de fábrica)")
    ap.add_argument("--requerido", nargs="*", default=[], help="textos que DEBEN aparecer")
    ap.add_argument("--json")
    a = ap.parse_args()

    doc = pymupdf.open(a.archivo)
    pdf = pikepdf.open(a.archivo)
    informe = {"archivo": a.archivo, "paginas": [], "avisos": []}
    texto_total = ""

    for i, page in enumerate(doc):
        p = {"pagina": i + 1, **cajas(page)}
        tam, spans, texto = textos(page)
        texto_total += " " + texto
        fuentes = []
        for f in page.get_fonts(full=True):
            fuentes.append({"nombre": f[3], "tipo": f[2], "incrustada": bool(f[1])})
            if not f[1]:
                informe["avisos"].append(f"p{i+1}: fuente NO incrustada: {f[3]}")
            if f[2] == "Type3":
                informe["avisos"].append(f"p{i+1}: fuente Type3 (posible texto mal exportado): {f[3]}")
        p["fuentes"] = fuentes
        p["texto_vivo"] = bool(tam)
        if tam:
            p["cuerpo_min_pt"] = round(min(tam), 2)
            peq = sorted({s for s in spans if s[0] < a.min_pt})
            p["textos_bajo_minimo"] = peq[:40]
            if peq:
                informe["avisos"].append(f"p{i+1}: {len(peq)} textos por debajo de {a.min_pt} pt")
        else:
            n_draw = len(page.get_drawings())
            p["nota_texto"] = f"sin texto vivo ({n_draw} trazados): texto trazado o rasterizado; el cuerpo se mide con medir.py"
        p["imagenes"] = imagenes(page)
        for im in p["imagenes"]:
            if im["ppi_efectivo"] < a.min_ppi:
                informe["avisos"].append(f"p{i+1}: imagen xref {im['xref']} a {im['ppi_efectivo']} ppi (< {a.min_ppi})")
            if im["espacio_color"] == "RGB":
                informe["avisos"].append(f"p{i+1}: imagen xref {im['xref']} en RGB")
        p["color"] = colores(pdf, i)
        if p["color"]["vectores_por_modo"].get("RGB"):
            informe["avisos"].append(f"p{i+1}: hay vectores en RGB")
        if p["color"]["sobreimpresion"]:
            informe["avisos"].append(f"p{i+1}: hay sobreimpresión activada (revisar que sea intencionada)")
        s = p["sangrado_mm"]
        if s is None:
            informe["avisos"].append(f"p{i+1}: sin TrimBox/BleedBox: no se puede comprobar el sangrado")
        elif min(s.values()) < a.sangrado_mm - 0.05:
            informe["avisos"].append(f"p{i+1}: sangrado {s} menor de {a.sangrado_mm} mm")
        informe["paginas"].append(p)

    norm = re.sub(r"\s+", " ", texto_total).lower()
    for t in a.prohibido:
        if t.lower() in norm:
            informe["avisos"].append(f"TEXTO PROHIBIDO presente: «{t}»")
    for t in a.requerido:
        if t.lower() not in norm:
            informe["avisos"].append(f"Falta texto requerido: «{t}» (si el texto está trazado, comprobar visualmente)")

    salida = json.dumps(informe, ensure_ascii=False, indent=1)
    if a.json:
        open(a.json, "w").write(salida)
    print(salida)


if __name__ == "__main__":
    sys.exit(main())
