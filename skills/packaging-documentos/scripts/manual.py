#!/usr/bin/env python3
"""Maqueta manuales, guías rápidas, prospectos y hojas de seguridad en PDF listo para imprenta, desde Markdown.

  python3 manual.py manual.json -o CARPETA [--borrador]

{
 "ref": "REF-001-manual", "titulo": {"es": "Manual de instrucciones", "pt": "Manual de instruções"},
 "producto": "Hervidor 1,7 l", "marca": "MARCA", "version": "v1, 12/2026",
 "formato": "A6",                       A4, A5, A6, [ancho, alto] en mm, o un desplegable:
                                         {"desplegable": true, "ancho_panel": 70, "alto": 148, "paneles": 4}   (por cara)
 "idiomas": [["es", "manual.es.md"], ["pt", "manual.pt.md"]],
 "colores": {"tinta": [0,0,0,100], "marca": [0,80,90,0]},        CMYK en %
 "fuentes": {"texto": "x.ttf", "negrita": "y.ttf", "titular": "z.ttf"},      sin esto usa Archivo, incluida
 "cuerpo": 8, "portada": {"imagen": "dibujo.svg", "logo": "logo.svg"},
 "contraportada": "Razón social\\nDirección\\nEmail",
 "carpeta_simbolos": "simbolos", "simbolos_contraportada": ["ce", "raee"]
}

Markdown que entiende: # título (solo uno, se ignora: va en portada) · ## apartado · ### subapartado · párrafos ·
- viñetas · 1. pasos numerados · **negrita** · tablas | a | b | · ![pie](dibujo.svg){ancho=60} · --- salto de página ·
avisos:   > [!PELIGRO] texto     también ADVERTENCIA, ATENCION y NOTA (el título sale traducido)

Librillo: portada, índice, un bloque por idioma, contraportada y total múltiplo de 4, en páginas sueltas (la imprenta impone).
Desplegable: el texto corre de panel en panel, dos caras.
"""
import argparse, json, os, re, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
from reportlab.lib.colors import CMYKColor
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, FrameBreak, NextPageTemplate, KeepTogether, Flowable, CondPageBreak, ListFlowable, ListItem
MM = 72 / 25.4
R = {"errores": [], "avisos": [], "pendientes": []}
def pend(s): s in R["pendientes"] or R["pendientes"].append(s)
AV = {"PELIGRO": dict(es="PELIGRO", pt="PERIGO", it="PERICOLO", fr="DANGER", de="GEFAHR", en="DANGER"),
      "ADVERTENCIA": dict(es="ADVERTENCIA", pt="ADVERTÊNCIA", it="AVVERTENZA", fr="AVERTISSEMENT", de="WARNUNG", en="WARNING"),
      "ATENCION": dict(es="ATENCIÓN", pt="ATENÇÃO", it="ATTENZIONE", fr="ATTENTION", de="VORSICHT", en="CAUTION"),
      "NOTA": dict(es="Nota", pt="Nota", it="Nota", fr="Remarque", de="Hinweis", en="Note")}
CAV = {"PELIGRO": (0, 1, 1, .1), "ADVERTENCIA": (0, .6, 1, 0), "ATENCION": (0, .2, 1, 0), "NOTA": (0, 0, 0, .12)}
IDI = dict(es="Español", pt="Português", it="Italiano", fr="Français", de="Deutsch", en="English")
IND = dict(es="Índice", pt="Índice", it="Indice", fr="Sommaire", de="Inhalt", en="Contents")


class Triangulo(Flowable):
    def __init__(s, l, c, f): s.width = s.height = l; s.c, s.f = c, f
    def wrap(s, *a): return s.width, s.height * .9
    def draw(s):
        c, l = s.canv, s.width; c.setFillColor(s.c); c.setStrokeColor(s.c); c.setLineJoin(1); c.setLineWidth(l * .08); p = c.beginPath()
        p.moveTo(l * .06, l * .06); p.lineTo(l * .94, l * .06); p.lineTo(l * .5, l * .84); p.close(); c.drawPath(p, stroke=1, fill=0)
        c.setLineWidth(l * .1); c.setLineCap(1); c.line(l * .5, l * .56, l * .5, l * .33); c.circle(l * .5, l * .18, l * .055, stroke=0, fill=1)


class Vector(Flowable):
    def __init__(s, d, w):
        s.d = d; s.k = w / d.width; s.width, s.height = w, d.height * s.k
    def wrap(s, *a): return s.width, s.height
    def draw(s):
        from reportlab.graphics import renderPDF
        s.canv.saveState(); s.canv.scale(s.k, s.k); renderPDF.draw(s.d, s.canv, 0, 0); s.canv.restoreState()


class Hueco(Flowable):
    def __init__(s, w, h, t, f): s.width, s.height, s.t, s.f = w, h, t, f
    def wrap(s, *a): return s.width, s.height
    def draw(s):
        c = s.canv; m = CMYKColor(0, 1, 0, 0); c.setStrokeColor(m); c.setFillColor(m); c.setDash(2, 1.5); c.setLineWidth(.4); c.rect(0, 0, s.width, s.height)
        pt = min(6, s.width * .9 / max(1, pdfmetrics.stringWidth(s.t, s.f, 1))); c.setFont(s.f, pt); c.drawCentredString(s.width / 2, s.height / 2 - pt * .35, s.t)


def svg(p, cmyk=True):
    from svglib.svglib import svg2rlg
    d = svg2rlg(p)
    def paso(n):
        for k in ("fillColor", "strokeColor"):
            v = getattr(n, k, None)
            if v is not None and not isinstance(v, CMYKColor) and hasattr(v, "red"):
                K = 1 - max(v.red, v.green, v.blue); setattr(n, k, CMYKColor(0, 0, 0, K) if v.red == v.green == v.blue or K == 1 else CMYKColor(*[(1 - i - K) / (1 - K) for i in (v.red, v.green, v.blue)], K))
        for h in getattr(n, "contents", []): paso(h)
    paso(d); return d


def limpiar(pdf):
    """Quita lo que reportlab añade solo: negro en RGB y fuentes Helvetica o Times sin usar."""
    for p in pdf.pages:
        p.contents_coalesce(); b = p.Contents.read_bytes()
        b = re.sub(rb"(?<![\d.])0 0 0 (rg|RG)\b", lambda m: b"0 0 0 1 " + (b"k" if m.group(1) == b"rg" else b"K"), b)
        b = re.sub(rb"BT /F\d+ [\d.]+ Tf [\d.]+ TL ET", b"", b); F = p.Resources.get("/Font", {})
        for n in list(F.keys()):
            if not re.search(rb"/" + n[1:].encode().replace(b"+", rb"\+") + rb" [\d.]+ Tf[^T]*?(?:Tj|TJ|T\*|Tc)", b) and str(F[n].get("/Subtype")) == "/Type1": del F[n]
        p.Contents = pdf.make_stream(b)


class Doc(BaseDocTemplate):
    def afterFlowable(s, f):
        if hasattr(f, "_toc"): s.toc.append((f._toc[0], f._toc[1], s.page))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("-o", default="."); ap.add_argument("--borrador", action="store_true"); a = ap.parse_args()
    S = json.load(open(a.spec, encoding="utf8")); base = os.path.dirname(os.path.abspath(a.spec)); os.makedirs(a.o, exist_ok=True)
    ref = re.sub(r"[^\w.-]+", "-", S.get("ref", "manual")); ruta = os.path.join(a.o, ref + ".pdf")
    # fuentes
    dirs = [base, os.path.join(AQUI, "../fuentes")]
    F = {}
    for n, f in {**{"texto": "Archivo-Regular.ttf", "negrita": "Archivo-Bold.ttf", "titular": "Archivo-Expandida.ttf"}, **S.get("fuentes", {})}.items():
        p = next((os.path.join(d, f) for d in dirs if os.path.exists(os.path.join(d, f))), None)
        if not p: raise SystemExit(f"No encuentro la fuente «{f}»")
        F[n] = f"M{n}"
        try: pdfmetrics.registerFont(RLFont(F[n], p))
        except Exception as e: raise SystemExit(f"No puedo incrustar «{f}» ({e}). Pásala a TTF")
    pdfmetrics.registerFontFamily(F["texto"], normal=F["texto"], bold=F["negrita"], italic=F["texto"], boldItalic=F["negrita"])
    cm = pdfmetrics.getFont(F["texto"]).face.charToGlyph
    C = {k: CMYKColor(*[x / 100 for x in v]) for k, v in {"tinta": [0, 0, 0, 100], "marca": [0, 0, 0, 100], **S.get("colores", {})}.items()}
    cu = S.get("cuerpo", 8); fm = S.get("formato", "A6"); des = isinstance(fm, dict)
    if cu < 7: R["errores"].append(f"Cuerpo de {cu} pt: poco para un manual. Mínimo 7; mejor 8 o 9")
    W, H = (fm["ancho_panel"] * fm["paneles"], fm["alto"]) if des else {"A4": (210, 297), "A5": (148, 210), "A6": (105, 148)}.get(fm, fm if isinstance(fm, list) else None) or sys.exit(f"Formato «{fm}» desconocido")
    sg = 3; PW, PH = (W + 2 * sg) * MM, (H + 2 * sg) * MM; mg = 7 if W < 130 or des else 14; Wc = (fm["ancho_panel"] if des else W) - 2 * mg
    st = dict(p=PS("p", fontName=F["texto"], fontSize=cu, leading=cu * 1.35, textColor=C["tinta"], spaceAfter=cu * .55, alignment=TA_LEFT))
    st["h2"] = PS("h2", st["p"], fontName=F["titular"], fontSize=cu * 1.6, leading=cu * 1.8, textColor=C["marca"], spaceBefore=cu * 1.1, spaceAfter=cu * .6, keepWithNext=1)
    st["h3"] = PS("h3", st["p"], fontName=F["negrita"], fontSize=cu * 1.1, leading=cu * 1.4, spaceBefore=cu * .5, spaceAfter=cu * .3, keepWithNext=1)
    st["li"] = PS("li", st["p"], spaceAfter=cu * .28); st["td"] = PS("td", st["p"], fontSize=cu * .94, leading=cu * 1.2, spaceAfter=0); st["pie"] = PS("pie", st["td"], spaceAfter=cu * .7, spaceBefore=2)

    def inl(t, donde):
        falta = sorted({ch for ch in t if ord(ch) not in cm and ch not in "\n\t"})
        if falta: R["errores"].append(f"{donde}: la fuente no tiene {' '.join(falta)}")
        for x in re.findall(r"\[RELLENAR[^\]]*\]", t): pend(f"{donde}: {x}")
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"); return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)

    def aviso(tipo, txt, lang, donde):
        k = CMYKColor(*CAV[tipo]); L = [Paragraph(inl(x, donde), PS("av", st["p"], spaceAfter=2)) for x in txt.split("\n") if x.strip()]
        cab = Paragraph(f"<b>{AV[tipo].get(lang, tipo)}</b>", st["p"]); tri = Triangulo(cu * 1.7, C["tinta"], None) if tipo != "NOTA" else ""
        t = Table([[tri, [cab] + L]], colWidths=[cu * 2.4 if tri else 4, None], hAlign="LEFT")
        t._argW[1] = Wc * MM - t._argW[0]
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEABOVE", (0, 0), (-1, 0), 3, k), ("BOX", (0, 0), (-1, -1), .6, k), ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        return [Spacer(1, cu * .3), t, Spacer(1, cu * .7)]

    def md(f, lang):
        O = []; ls = open(os.path.join(base, f), encoding="utf8").read().split("\n"); i = 0; donde = os.path.basename(f); n2 = 0; seg = False
        while i < len(ls):
            l = ls[i].rstrip()
            if not l or l.startswith("# "): i += 1; continue
            if l == "---": O.append(FrameBreak() if des else PageBreak()); i += 1; continue
            if l.startswith("### "): O.append(Paragraph(inl(l[4:], donde), st["h3"])); i += 1; continue
            if l.startswith("## "):
                n2 += 1; h = Paragraph(inl(l[3:], donde), st["h2"]); h._toc = (lang, l[3:]); O += [CondPageBreak(cu * 7), h]; i += 1; continue
            m = re.match(r"> ?\[!(\w+)\] ?(.*)", l)
            if m:
                tp = m.group(1).upper().replace("Ó", "O"); tx = [m.group(2)]; i += 1
                if tp not in AV: raise SystemExit(f"{donde}: aviso «{tp}» desconocido")
                while i < len(ls) and ls[i].startswith(">"): tx.append(ls[i][1:].strip()); i += 1
                seg = seg or tp != "NOTA"; O += aviso(tp, "\n".join(tx), lang, donde); continue
            m = re.match(r"!\[(.*?)\]\((.+?)\)(?:\{ancho=([\d.]+)\})?", l)
            if m:
                w = min(float(m.group(3) or Wc), Wc) * MM; p = os.path.join(base, m.group(2)); i += 1
                if not os.path.exists(p): pend(f"{donde}: falta el dibujo «{m.group(2)}»"); g = Hueco(w, w * .5, m.group(2), F["negrita"])
                elif p.endswith(".svg"): g = Vector(svg(p), w)
                else:
                    from reportlab.platypus import Image as RI
                    from PIL import Image
                    a_, b_ = Image.open(p).size; g = RI(p, w, w * b_ / a_)
                    if a_ / (w / 72) < 299: R["avisos"].append(f"{donde}: «{m.group(2)}» a {a_ / (w / 72):.0f} ppi")
                O.append(KeepTogether([g] + ([Paragraph(inl(m.group(1), donde), st["pie"])] if m.group(1) else [Spacer(1, cu)]))); continue
            if l.startswith("|"):
                T = []
                while i < len(ls) and ls[i].startswith("|"):
                    z = [x.strip() for x in ls[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r":?-+:?", x) for x in z): T.append([Paragraph(inl(f"**{x}**" if not T and x else x, donde), st["td"]) for x in z])
                    i += 1
                nc = len(T[0]); t = Table(T, colWidths=[Wc * MM / nc] * nc, repeatRows=1); t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .3, C["tinta"]), ("LINEABOVE", (0, 0), (-1, 0), .8, C["tinta"]), ("LEFTPADDING", (0, 0), (0, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)])); O += [t, Spacer(1, cu)]; continue
            m = re.match(r"(-|\d+\.) ", l)
            if m:
                num = m.group(1) != "-"; it = []
                while i < len(ls) and (re.match(r"\d+\. " if num else r"- ", ls[i]) or (ls[i].startswith("  ") and it)):
                    if ls[i].startswith("  "): it[-1] += " " + ls[i].strip()
                    else: it.append(re.sub(r"^(-|\d+\.) ", "", ls[i]))
                    i += 1
                O += [ListFlowable([ListItem(Paragraph(inl(x, donde), st["li"])) for x in it], bulletType="1" if num else "bullet", start=None if num else "•", bulletFontName=F["negrita"] if num else F["texto"], bulletFontSize=cu, bulletColor=C["marca"] if num else C["tinta"], leftIndent=cu * 1.6, bulletFormat="%s" if num else None), Spacer(1, cu * .4)]; continue
            tx = [l]; i += 1
            while i < len(ls) and ls[i].strip() and not re.match(r"(#|>|\||!\[|- |\d+\. |---)", ls[i]): tx.append(ls[i].strip()); i += 1
            O.append(Paragraph(inl(" ".join(tx), donde), st["p"]))
        if not seg: R["avisos"].append(f"{donde}: no hay ningún aviso de seguridad")
        return O, n2

    simb = os.path.join(base, S.get("carpeta_simbolos", "simbolos"))
    def dibujar_simbolos(c, x, y, alto):
        for n in S.get("simbolos_contraportada", []):
            p = os.path.join(simb, n + ".svg"); alto2 = {"ce": 5, "raee": 9}.get(n, alto) * MM
            if os.path.exists(p):
                from reportlab.graphics import renderPDF
                d = svg(p); k = alto2 / d.height; c.saveState(); c.translate(x, y); c.scale(k, k); renderPDF.draw(d, c, 0, 0); c.restoreState(); x += d.width * k + 4 * MM
            else: pend(f"Símbolo oficial «{n}»: guarda {n}.svg en la carpeta de símbolos"); c.saveState(); c.translate(x, y); Hueco(12 * MM, alto2, n, F["negrita"]).drawOn(c, 0, 0); c.restoreState(); x += 16 * MM

    def bloque(c, t, x, y, w, f, pt, col, ld=1.3):
        p = Paragraph(inl(t, "portada").replace("\n", "<br/>"), PS("b", fontName=f, fontSize=pt, leading=pt * ld, textColor=col)); _, h = p.wrap(w, 1e5); p.drawOn(c, x, y - h); return y - h

    T = S.get("titulo", "Manual de instrucciones"); T = T if isinstance(T, dict) else {S["idiomas"][0][0]: T}; po = S.get("portada", {})
    def portada(c, d, x0=0, ancho=W):
        x, w = (sg + x0 + mg) * MM, (ancho - 2 * mg) * MM; y = PH - (sg + mg) * MM; bl = CMYKColor(0, 0, 0, 0)
        c.setFillColor(C["marca"]); c.rect((x0 + (sg if x0 else 0)) * MM, 0, (ancho + (sg if x0 else sg) + (sg if x0 + ancho >= W else 0)) * MM, PH, stroke=0, fill=1)
        lg = po.get("logo") and os.path.join(base, po["logo"])
        if lg and os.path.exists(lg):
            g = Vector(svg(lg), min(w * .45, 40 * MM)); g.drawOn(c, x, y - g.height); y -= g.height
        else: y = bloque(c, S.get("marca", ""), x, y, w, F["negrita"], cu * 1.5, bl)
        y = bloque(c, S.get("producto", ""), x, y - 5 * MM, w, F["titular"], min(26, w / 8.5), bl, 1.05)
        im = po.get("imagen") and os.path.join(base, po["imagen"]); yb = (sg + mg) * MM + len(T) * cu * 1.6 + 5 * MM
        if im and os.path.exists(im):
            dd = svg(im); k = min(w / dd.width, (y - yb - 6 * MM) / dd.height); g = Vector(dd, dd.width * k); g.drawOn(c, x + (w - g.width) / 2, yb + 2 * MM + max(0, (y - yb - 6 * MM - g.height) / 2))
        elif po.get("imagen"): pend(f"Falta la imagen de portada «{po['imagen']}»")
        bloque(c, "\n".join(f"**{k.upper()}**  {v}" for k, v in T.items()), x, yb - 4 * MM, w, F["texto"], cu, bl, 1.5)
    def contra(c, d, x0=0, ancho=W):
        x, w = (sg + x0 + mg) * MM, (ancho - 2 * mg) * MM; dibujar_simbolos(c, x, (sg + mg + 32) * MM, 7)
        bloque(c, S.get("contraportada", "[RELLENAR razón social y dirección]") + f"\n\n{S.get('ref', '')}  {S.get('version', '')}", x, (sg + mg + 28) * MM, w, F["texto"], cu * .94, C["tinta"])

    def cabecera(lang):
        def f(c, d):
            par = d.page % 2 == 0; x0, x1 = (sg + mg) * MM, PW - (sg + mg) * MM; y = (sg + mg - 3) * MM; c.setFillColor(C["tinta"]); c.setFont(F["negrita"], cu)
            (c.drawString if par else c.drawRightString)(x0 if par else x1, y, str(d.page)); c.setFont(F["texto"], cu * .85); (c.drawRightString if par else c.drawString)(x1 if par else x0, y, T.get(lang, ""))
            c.setFillColor(C["marca"]); i = [z[0] for z in S["idiomas"]].index(lang); h = 11 * MM; yy = PH - (sg + mg + 4 + i * 13) * MM - h; c.rect(0 if par else PW - (sg + 4) * MM, yy, (sg + 4) * MM, h, stroke=0, fill=1)
            c.setFillColor(CMYKColor(0, 0, 0, 0)); c.setFont(F["negrita"], 6); c.drawCentredString((sg + 2) * MM if par else PW - (sg + 2) * MM, yy + h / 2 - 2, lang.upper())
        return f

    conteo = {}
    def historia(toc):
        conteo.clear(); O = []
        if des:
            for i, (lg, f) in enumerate(S["idiomas"]):
                if i: O.append(FrameBreak())
                if len(S["idiomas"]) > 1: O.append(Paragraph(IDI.get(lg, lg), st["h3"]))
                o, conteo[lg] = md(f, lg); O += o
            return O
        O += [NextPageTemplate("ind"), PageBreak()]
        for lg, _ in S["idiomas"]:
            O.append(Paragraph(f"{IDI.get(lg, lg)}", st["h2"]))
            F_ = [[Paragraph(inl(t, "índice"), st["td"]), Paragraph(str(pg), PS("n", st["td"], alignment=2))] for l, t, pg in toc if l == lg] or [["", ""]]
            t = Table(F_, colWidths=[(Wc - 10) * MM, 10 * MM]); t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (-1, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5), ("LINEBELOW", (0, 0), (-1, -1), .2, C["tinta"])])); O.append(t)
        for lg, f in S["idiomas"]: o, conteo[lg] = md(f, lg); O += [NextPageTemplate(lg), PageBreak()] + o
        return O

    def construir(toc, extra):
        d = Doc(ruta, pagesize=(PW, PH), title=f"{S.get('producto', '')} {list(T.values())[0]}", author="", creator="packaging-skills"); d.toc = []; fr = lambda x=0, w=W, k="f": Frame((sg + x + mg) * MM, (sg + mg + 3) * MM, (w - 2 * mg) * MM, (H - 2 * mg - 3) * MM, 0, 0, 0, 0, id=k); nada = lambda c, dd: None
        if des:
            n, aw = fm["paneles"], fm["ancho_panel"]
            def plieg(c, dd):
                c.saveState(); c.setStrokeColor(CMYKColor(1, 0, 0, 0)); c.setLineWidth(.3)
                for i in range(1, n): [c.line((sg + i * aw) * MM, a_, (sg + i * aw) * MM, b_) for a_, b_ in ((0, 2 * MM), (PH - 2 * MM, PH))]
                c.restoreState()
            def c1(c, dd): portada(c, dd, (n - 1) * aw, aw); contra(c, dd, (n - 2) * aw, aw) if n > 2 else None; plieg(c, dd)
            d.addPageTemplates([PageTemplate("c1", [fr(i * aw, aw, f"a{i}") for i in range(max(1, n - 2))], onPage=c1, autoNextPageTemplate="c2"), PageTemplate("c2", [fr(i * aw, aw, f"b{i}") for i in range(n)], onPage=plieg)])
        else:
            d.addPageTemplates([PageTemplate("por", [fr()], onPage=portada), PageTemplate("ind", [fr()], onPage=nada)] + [PageTemplate(l, [fr()], onPage=cabecera(l)) for l, _ in S["idiomas"]] + [PageTemplate("bl", [fr()], onPage=nada), PageTemplate("con", [fr()], onPage=contra)])
        O = ([] if des else [Spacer(1, 1)]) + historia(toc)
        if not des:
            for _ in range(extra): O += [NextPageTemplate("bl"), PageBreak(), Spacer(1, 1)]
            O += [NextPageTemplate("con"), PageBreak(), Spacer(1, 1)]
        d.build(O); return d.toc, d.page
    toc, n = construir([], 0)
    if not des:
        for _ in range(3): t2, n = construir(toc, 0); ok = t2 == toc; toc = t2; 
        extra = -n % 4; toc, n = construir(toc, extra)
        if extra: R["avisos"].append(f"{extra} página(s) en blanco para llegar a múltiplo de 4: aprovéchalas para notas o ajusta el texto")
        if n > 64: R["avisos"].append("Más de 64 páginas: consulta si admite grapa o hace falta fresado")
    elif n > 2: R["errores"].append(f"El texto no cabe en un desplegable de dos caras (ocupa {n}). Añade paneles, baja el cuerpo o pasa a librillo")
    if len(set(conteo.values())) > 1: R["errores"].append(f"Los idiomas no tienen los mismos apartados: {conteo}")
    import pikepdf
    with pikepdf.open(ruta, allow_overwriting_input=True) as pdf:
        limpiar(pdf)
        for p in pdf.pages: p.TrimBox = pikepdf.Array([sg * MM, sg * MM, PW - sg * MM, PH - sg * MM]); p.BleedBox = pikepdf.Array([0, 0, PW, PH])
        pdf.save(ruta)
    for k in R: R[k] = list(dict.fromkeys(R[k]))
    print(json.dumps({"pdf": ruta, "paginas": n, "formato_mm": [W, H], "estado": "BORRADOR, no imprimir" if R["errores"] or R["pendientes"] else "Listo para revisar", **R}, ensure_ascii=False, indent=1))
    if R["errores"] and not a.borrador: sys.exit(1)


if __name__ == "__main__": main()
