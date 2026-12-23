#!/usr/bin/env python3
"""Genera el arte final 1:1 de un envase a partir de un JSON: troquel + diseño + textos + símbolos + códigos.

  python3 maquetar.py packaging.json -o CARPETA [--borrador]

Salida: <ref>.pdf (CMYK y tintas planas, texto vivo, sangrado, TrimBox/BleedBox y capas «Arte», «Troquel» y «Guias»),
<ref>.png (vista del plano) y un JSON con errores, avisos y pendientes. Con errores termina en código 1.

{
 "ref": "REF-001", "nombre": "Hervidor 1,7 l", "version": "v1",
 "estructura": {"tipo": "estuche", "ancho": 80, "fondo": 40, "alto": 120},        ← troquel.py
 "colores": {"tinta": [0,0,0,100], "marca": {"plana": "PANTONE 485 C", "cmyk": [0,95,100,0]}},   CMYK en %
 "fuentes": {"texto": "Marca-Regular.ttf", "negrita": "Marca-Bold.otf", "titular": "Marca-Black.ttf"},
 "carpeta_simbolos": "simbolos",      SVG, PDF, AI o PNG oficiales: triman.svg, raee.svg…
 "fondo": {"todo": "marca", "frente": "blanco"},     color por panel; las solapas heredan de su cara
 "margen_seguridad": 3, "sangrado": 3,
 "paneles": {"frente": [ELEMENTOS], "lateral_dcho": [ELEMENTOS]}
}

ELEMENTOS. x, y en mm desde la esquina superior izquierda del panel, tal como se lee. Colores por nombre o [C,M,Y,K].
 {"tipo":"texto","x":5,"y":5,"ancho":60,"alto":20,"texto":"Línea 1\\n**negrita**","cuerpo":9,
    "fuente":"texto","color":"tinta","alinear":"izq|centro|dcha","interlinea":1.25,"legal":true,"x_min":1.2}
    cuerpo puede ser [min,max]: usa el mayor que quepa. "legal" exige ≥ 6 pt. "x_min" exige esa altura de la x en mm.
 {"tipo":"rect","x":0,"y":0,"ancho":80,"alto":30,"color":"marca","radio":0,"borde":"tinta","grosor":0.2,"decorativo":true}
 {"tipo":"linea","x":5,"y":40,"x2":75,"y2":40,"color":"tinta","grosor":0.2}
 {"tipo":"imagen","archivo":"foto.jpg","x":0,"y":0,"ancho":80,"alto":60,"decorativo":true}   recorta para llenar
 {"tipo":"vector","archivo":"logo.svg","x":5,"y":5,"ancho":30,"color":"tinta"}      SVG, PDF o AI; "color" lo pasa a una tinta
 {"tipo":"simbolo","nombre":"ce","x":5,"y":100,"alto":5,"color":"tinta"}
    Dibuja «ce». Los demás se cargan de carpeta_simbolos; si falta el archivo queda un hueco con su medida y cuenta como pendiente.
 {"tipo":"ean13","x":5,"y":80,"valor":"200000000001","mag":100,"alto_barras":22.85}
 {"tipo":"qr","x":5,"y":80,"valor":"https://…","lado":18}
 {"tipo":"tabla","x":5,"y":20,"ancho":60,"filas":[["","100 g"],["Energía","250 kJ"]],"columnas":[2,1],"cuerpo":7,"cabecera":true}
 {"tipo":"hueco","x":5,"y":90,"ancho":40,"alto":8,"texto":"Lote"}     zona blanca que se rellena en fábrica
 "decorativo": true en cualquiera → puede salir del margen, sangrar y quedar debajo de otros.
"""
import argparse, io, json, os, re, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from reportlab.lib.colors import CMYKColor, CMYKColorSep, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.pdfgen import canvas
from shapely.geometry import box
from shapely.ops import unary_union
import troquel as TQ

MM = 72 / 25.4
MIN_SIMBOLO = {"ce": 5, "raee": 7, "triman": 10, "sup": 14, "e": 3, "cargador": 7, "logo_ue_ecologico": 9, "clp": 10}
R = {"errores": [], "avisos": [], "pendientes": []}
err, avi = R["errores"].append, R["avisos"].append
def pend(s):
    if s not in R["pendientes"]: R["pendientes"].append(s)


# ---------- recursos ----------
class Recursos:
    def __init__(s, spec, base):
        s.base, s.simb = base, os.path.join(base, spec.get("carpeta_simbolos", "simbolos"))
        s.col = {"blanco": CMYKColor(0, 0, 0, 0), "negro": CMYKColor(0, 0, 0, 1)}
        s.planas = {}
        for n, v in spec.get("colores", {}).items():
            if isinstance(v, dict):
                s.col[n] = CMYKColorSep(*[c / 100 for c in v["cmyk"]], spotName=v["plana"], density=1); s.planas[v["plana"]] = v["cmyk"]
            else: s.col[n] = CMYKColor(*[c / 100 for c in v])
        s.col.setdefault("tinta", s.col["negro"])
        s.fu, s.met = {}, {}
        dflt = {"texto": "Archivo-Regular.ttf", "negrita": "Archivo-Bold.ttf", "titular": "Archivo-Expandida.ttf"}
        for n, f in {**dflt, **spec.get("fuentes", {})}.items():
            p = next((q for q in (os.path.join(base, f), os.path.join(AQUI, "..", "fuentes", f)) if os.path.exists(q)), None)
            if not p: raise SystemExit(f"No encuentro la fuente «{f}»")
            s.fu[n] = s.registrar(n, p)

    def registrar(s, n, p):
        from fontTools.ttLib import TTFont
        f = TTFont(p, fontNumber=0)
        if "CFF " in f or "CFF2" in f:                      # OTF: curvas cúbicas → cuadráticas, que es lo que se puede incrustar
            from fontTools.pens.cu2quPen import Cu2QuPen
            from fontTools.pens.ttGlyphPen import TTGlyphPen
            from fontTools.ttLib import newTable
            gs, orden = f.getGlyphSet(), f.getGlyphOrder(); gl = {}
            for g in orden:
                pen = TTGlyphPen(None); gs[g].draw(Cu2QuPen(pen, 1.0, reverse_direction=True)); gl[g] = pen.glyph()
            f["loca"] = newTable("loca"); f["glyf"] = t = newTable("glyf"); t.glyphOrder = orden; t.glyphs = gl
            for k in ("CFF ", "CFF2", "VORG"):
                if k in f: del f[k]
            m = f["maxp"]; m.tableVersion = 0x00010000
            for k in "maxZones maxTwilightPoints maxStorage maxFunctionDefs maxInstructionDefs maxStackElements maxSizeOfInstructions maxComponentElements maxPoints maxContours maxCompositePoints maxCompositeContours maxComponentDepth".split():
                setattr(m, k, 1 if k == "maxZones" else 0)
            f["post"].formatType = 3.0; f.sfntVersion = "\000\001\000\000"
            f["glyf"].compile(f); b = io.BytesIO(); f.save(b); b.seek(0); f = TTFont(b); b.seek(0); src = b
        else: src = p
        nom = f"F{n}"; pdfmetrics.registerFont(RLFont(nom, src))
        cm, gs, up = f.getBestCmap(), f.getGlyphSet(), f["head"].unitsPerEm
        from fontTools.pens.boundsPen import BoundsPen
        def alt(c):
            q = BoundsPen(gs); gs[cm[ord(c)]].draw(q); return q.bounds[3] / up
        s.met[nom] = dict(x=alt("x"), H=alt("H"), cm=set(cm)); return nom

    def color(s, c):
        if c is None: return None
        if isinstance(c, (list, tuple)): return CMYKColor(*[v / 100 for v in c])
        if c not in s.col: raise SystemExit(f"Color sin definir: «{c}»")
        return s.col[c]

    def archivo(s, f):
        for p in (os.path.join(s.base, f), f):
            if os.path.exists(p): return p
        return None

    def simbolo(s, n):
        for e in ("svg", "pdf", "ai", "png"):
            p = os.path.join(s.simb, f"{n}.{e}")
            if os.path.exists(p): return p


# ---------- texto ----------
def partir(texto, fn, fb, pt, ancho):
    """Devuelve líneas; cada línea es una lista de (texto, fuente)."""
    sw = pdfmetrics.stringWidth; out = []
    for par in texto.split("\n"):
        toks, neg = [], False
        for tr in re.split(r"(\*\*)", par):
            if tr == "**": neg = not neg; continue
            toks += [(w, fb if neg else fn) for w in re.findall(r"\s+|[^\s]+", tr)]
        # une trozos sin espacio entre ellos (p. ej. «**almendra**,») para no partirlos
        pal, grupos = [], []
        for w, f in toks:
            if w.isspace() and not "\u00a0" in w:
                if pal: grupos.append(pal); pal = []
                grupos.append(None)
            else: pal.append((w, f))
        if pal: grupos.append(pal)
        lin, anc, esp = [], 0, False
        for g in grupos:
            if g is None: esp = True; continue
            wg = sum(sw(w, f, pt) for w, f in g)
            we = sw(" ", fn, pt) if (esp and lin) else 0
            if lin and anc + we + wg > ancho + .01: out.append(lin); lin, anc, we = [], 0, 0
            if we: lin.append((" ", g[0][1])); anc += we
            if wg > ancho + .01: R["_ancho"] = "".join(w for w, _ in g)
            lin += g; anc += wg; esp = False
        out.append(lin)
    return out


class Lienzo:
    def __init__(s, c, rec, spec): s.c, s.r, s.spec = c, rec, spec

    def texto(s, e, donde):
        fn = s.r.fu.get(e.get("fuente", "texto")) or sys.exit(f"{donde}: fuente «{e['fuente']}» sin definir"); fb = s.r.fu["negrita"] if e.get("fuente", "texto") == "texto" else fn
        t = str(e["texto"]); m = s.r.met[fn]
        falta = sorted({ch for ch in t if ch not in "\n*\u00a0" and ord(ch) not in m["cm"]})
        if falta: err(f"{donde}: la fuente no tiene {' '.join(falta)}. Usa otra fuente o cambia el carácter")
        if "[RELLENAR" in t: pend(f"{donde}: {re.search(r'.RELLENAR[^]]*]?', t).group(0)}")
        il = e.get("interlinea", 1.25); A = e["ancho"] * MM; cu = e.get("cuerpo", 8)
        ch = m["H"]
        alto = lambda n, pt: (ch * pt + (n - 1) * pt * il + .22 * pt) / MM
        if isinstance(cu, list):
            pt = cu[1]
            while pt > cu[0]:
                R.pop("_ancho", None); L = partir(t, fn, fb, pt, A)
                if "_ancho" not in R and alto(len(L), pt) <= e["alto"]: break
                pt = max(cu[0], pt - .25)
        else: pt = cu
        R.pop("_ancho", None); L = partir(t, fn, fb, pt, A)
        if "_ancho" in R: err(f"{donde}: «{R.pop('_ancho')}» no cabe en {e['ancho']} mm a {pt} pt")
        h = alto(len(L), pt)
        if "alto" in e and h > e["alto"] + .05: err(f"{donde}: el texto ocupa {h:.1f} mm y el hueco es de {e['alto']} mm (a {pt} pt)")
        if e.get("legal") and pt < 6: err(f"{donde}: texto legal a {pt} pt; mínimo 6")
        elif pt < 5: err(f"{donde}: texto a {pt} pt; ilegible")
        x = m["x"] * pt / MM
        if e.get("x_min") and x < e["x_min"] - .005:
            err(f"{donde}: altura de la x {x:.2f} mm; mínimo {e['x_min']}. Sube a {e['x_min'] * MM / m['x']:.1f} pt")
        c = s.c; o = c.beginText(); o.setFillColor(s.r.color(e.get("color", "tinta")))
        al = e.get("alinear", "izq"); y = -(e["y"] * MM + ch * pt); mx = 0
        for ln in L:
            w = sum(pdfmetrics.stringWidth(a, f, pt) for a, f in ln); mx = max(mx, w)
            o.setTextOrigin(e["x"] * MM + (0 if al == "izq" else (A - w) / (2 if al == "centro" else 1)), y)
            i = 0
            while i < len(ln):
                j, f = i, ln[i][1]; tr = ""
                while j < len(ln) and ln[j][1] == f: tr += ln[j][0]; j += 1
                o.setFont(f, pt); o.textOut(tr); i = j
            y -= pt * il
        c.drawText(o)
        e["_pt"] = round(pt, 2)
        x0 = e["x"] + (0 if al == "izq" else (e["ancho"] - mx / MM) / (2 if al == "centro" else 1))
        return (x0, e["y"], mx / MM, h)

    def rect(s, e, donde):
        c = s.c; f, b = s.r.color(e.get("color")), s.r.color(e.get("borde"))
        if f: c.setFillColor(f)
        if b: c.setStrokeColor(b); c.setLineWidth(e.get("grosor", .2) * MM)
        a = (e["x"] * MM, -(e["y"] + e["alto"]) * MM, e["ancho"] * MM, e["alto"] * MM); k = dict(stroke=int(bool(b)), fill=int(bool(f)))
        c.roundRect(*a, e["radio"] * MM, **k) if e.get("radio") else c.rect(*a, **k)
        return (e["x"], e["y"], e["ancho"], e["alto"])

    def linea(s, e, donde):
        g = e.get("grosor", .2)
        if g < .09: err(f"{donde}: línea de {g} mm; mínimo 0,09 (0,25 pt)")
        s.c.setStrokeColor(s.r.color(e.get("color", "tinta"))); s.c.setLineWidth(g * MM)
        s.c.line(e["x"] * MM, -e["y"] * MM, e["x2"] * MM, -e["y2"] * MM)
        e["decorativo"] = True

    def imagen(s, e, donde):
        from PIL import Image
        p = s.r.archivo(e["archivo"])
        if not p:
            pend(f"{donde}: falta la imagen «{e['archivo']}»"); return s._hueco(e["x"], e["y"], e["ancho"], e["alto"], e["archivo"])
        im = Image.open(p); W, H = im.size; w, h = e["ancho"], e["alto"]; k = max(w / W, h / H)
        a, b = w / k, h / k; im = im.crop((int((W - a) / 2), int((H - b) / 2), int((W + a) / 2), int((H + b) / 2)))
        ppi = 25.4 / k
        if ppi < 299: (err if ppi < 200 else avi)(f"{donde}: imagen a {ppi:.0f} ppi; mínimo 300")
        if im.mode in ("RGBA", "LA", "P"):
            avi(f"{donde}: imagen con transparencia, queda en RGB. Dale un fondo y pásala a CMYK")
            from reportlab.lib.utils import ImageReader
            src = ImageReader(im.convert("RGBA")); s.c.drawImage(src, e["x"] * MM, -(e["y"] + h) * MM, w * MM, h * MM, mask="auto")
        else:
            if im.mode != "CMYK":
                avi(f"{donde}: imagen pasada a CMYK sin perfil. Conviértela con el perfil de la imprenta"); im = im.convert("CMYK")
            t = os.path.join(s.spec["_tmp"], f"i{abs(hash((p, w, h)))}.jpg"); im.save(t, quality=95)
            s.c.drawImage(t, e["x"] * MM, -(e["y"] + h) * MM, w * MM, h * MM)
        return (e["x"], e["y"], w, h)

    def _svg(s, p, tinta, donde):
        from svglib.svglib import svg2rlg
        if p.lower().endswith((".pdf", ".ai")):
            import pymupdf
            q = os.path.join(s.spec["_tmp"], os.path.basename(p) + ".svg")
            open(q, "w").write(pymupdf.open(p)[0].get_svg_image(text_as_path=True)); p = q
        d = svg2rlg(p)
        if d is None: raise SystemExit(f"{donde}: no puedo leer {p}")
        rgb = [False]
        def paso(n):
            for k in ("fillColor", "strokeColor"):
                v = getattr(n, k, None)
                if isinstance(v, Color) and not isinstance(v, CMYKColor):
                    if tinta is not None:
                        if min(v.red, v.green, v.blue) < .9: setattr(n, k, tinta)
                        else: setattr(n, k, CMYKColor(0, 0, 0, 0))
                    else:
                        K = 1 - max(v.red, v.green, v.blue)
                        if v.red == v.green == v.blue: z = CMYKColor(0, 0, 0, K)
                        else: rgb[0] = True; z = CMYKColor(*[(1 - i - K) / (1 - K) for i in (v.red, v.green, v.blue)], K)
                        setattr(n, k, z)
            for h in getattr(n, "contents", []): paso(h)
        paso(d)
        if rgb[0]: avi(f"{donde}: colores RGB del vector pasados a CMYK sin perfil; revísalos")
        return d

    def vector(s, e, donde, p=None):
        p = p or s.r.archivo(e["archivo"])
        if not p:
            pend(f"{donde}: falta el archivo «{e['archivo']}»")
            return s._hueco(e["x"], e["y"], e.get("ancho", e.get("alto")), e.get("alto", e.get("ancho", 20) / 3), e["archivo"])
        from reportlab.graphics import renderPDF
        d = s._svg(p, s.r.color(e.get("color")), donde); b = d.getBounds() if e.get("ajustar") else (0, 0, d.width, d.height)
        W, H = b[2] - b[0], b[3] - b[1]
        k = min(x for x in (e.get("ancho") and e["ancho"] * MM / W, e.get("alto") and e["alto"] * MM / H) if x)
        c = s.c; c.saveState(); c.translate(e["x"] * MM, -e["y"] * MM - H * k); c.scale(k, k); renderPDF.draw(d, c, -b[0], -b[1]); c.restoreState()
        return (e["x"], e["y"], W * k / MM, H * k / MM)

    def _hueco(s, x, y, w, h, t):
        c = s.c; c.saveState(); m = CMYKColor(0, 1, 0, 0); c.setStrokeColor(m); c.setFillColor(CMYKColor(0, .12, 0, 0)); c.setLineWidth(.4); c.setDash(2, 1.5)
        c.rect(x * MM, -(y + h) * MM, w * MM, h * MM, fill=1); c.setFillColor(m)
        f = s.r.fu["negrita"]; t = f"{t} {h:g} mm"; pt = min(7, w * MM * .92 / max(1, pdfmetrics.stringWidth(t, f, 1)), h * MM * .6)
        c.setFont(f, pt); c.drawCentredString((x + w / 2) * MM, -(y + h / 2) * MM - pt * .35, t); c.restoreState()
        return (x, y, w, h)

    def simbolo(s, e, donde):
        n, h = e["nombre"], e["alto"]; mn = MIN_SIMBOLO.get(n.split("_")[0] if n not in MIN_SIMBOLO else n)
        if mn and h < mn: err(f"{donde}: «{n}» a {h} mm de alto; mínimo {mn}")
        p = s.r.simbolo(n)
        if p and p.endswith(".png"):
            avi(f"{donde}: «{n}» es una imagen; mejor en vector")
            from PIL import Image
            W, H = Image.open(p).size; return s.imagen({**e, "archivo": os.path.abspath(p), "ancho": h * W / H}, donde)
        if p: return s.vector({**e, "ajustar": True}, donde, p)
        if n == "ce":
            c = s.c; k = h * MM / 200; c.saveState(); c.translate(e["x"] * MM, -e["y"] * MM); c.scale(k, k); c.setFillColor(s.r.color(e.get("color", "tinta")))
            q = c.beginPath()                                    # proporciones del anexo II del Reg. 765/2008
            for cx in (100, 270):
                import math
                a1, a2 = math.acos(10 / 100), math.acos(10 / 70)
                P = lambda r, a: (cx + r * math.cos(a), -100 + r * math.sin(a))
                g1, g2 = math.degrees(a1), math.degrees(a2)
                q.moveTo(*P(100, a1)); q.arcTo(cx - 100, -200, cx + 100, 0, g1, 360 - 2 * g1)
                q.lineTo(*P(70, -a2)); 
                if cx == 100: q.arcTo(cx - 70, -170, cx + 70, -30, 360 - g2, -(360 - 2 * g2))
                else:
                    b = math.degrees(math.asin(15 / 70)); q.arcTo(cx - 70, -170, cx + 70, -30, 360 - g2, -(180 - g2 - b))
                    q.lineTo(cx - 10, -115); q.lineTo(cx - 10, -85); q.lineTo(*P(70, math.radians(180 - b)))
                    q.arcTo(cx - 70, -170, cx + 70, -30, 180 - b, -(180 - b - g2))
                q.close()
            c.drawPath(q, stroke=0, fill=1); c.restoreState(); return (e["x"], e["y"], h * 1.4, h)
        pend(f"Símbolo oficial «{n}» ({h:g} mm de alto): guarda el archivo en la carpeta de símbolos")
        return s._hueco(e["x"], e["y"], e.get("ancho", h * {"triman": 1, "infotri": 3, "sup": 2, "raee": .75}.get(n, 1)), h, n)

    def ean13(s, e, donde):
        from barcode import EAN13
        v = re.sub(r"\D", "", str(e["valor"])); k = e.get("mag", 100) / 100
        if len(v) not in (12, 13): err(f"{donde}: el EAN necesita 12 o 13 dígitos"); return
        b = EAN13(v[:12]); full = b.get_fullcode()
        if len(v) == 13 and v != full: err(f"{donde}: dígito de control del EAN incorrecto; sería {full}")
        if full[0] == "2": pend(f"{donde}: el EAN {full} es de uso interno. Pon el asignado por GS1")
        if not .8 <= k <= 2: err(f"{donde}: EAN al {k * 100:.0f} %; permitido 80–200")
        X, H = .33 * k, e.get("alto_barras", 22.85 * k); W, Ht = 113 * X, H + 3.1 * k
        if H < 22.85 * k * .8: avi(f"{donde}: barras del EAN recortadas a {H:.1f} mm; lo normal son {22.85 * k:.1f}")
        c = s.c; c.setFillColor(CMYKColor(0, 0, 0, 0)); c.rect(e["x"] * MM, -(e["y"] + Ht) * MM, W * MM, Ht * MM, stroke=0, fill=1)
        c.setFillColor(CMYKColor(0, 0, 0, 1)); bits, i = b.build()[0], 0
        while i < 95:
            if bits[i] == "1":
                j = i
                while j < 95 and bits[j] == "1": j += 1
                g = H + 1.65 * k if i in (0, 2, 46, 48, 92, 94) else H
                c.rect((e["x"] + (11 + i) * X) * MM, -(e["y"] + g) * MM, (j - i) * X * MM, g * MM, stroke=0, fill=1); i = j
            else: i += 1
        f = s.r.fu["texto"]; pt = 8.2 * k; y = -(e["y"] + H + 2.75 * k) * MM
        for t, a, w in ((full[0], 2, 8), (full[1:7], 14, 42), (full[7:], 61, 42)):
            o = c.beginText(); L = pdfmetrics.stringWidth(t, f, pt); w *= X * MM; cs = (w - L) / len(t) if len(t) > 1 else 0
            o.setFont(f, pt); o.setCharSpace(cs); o.setTextOrigin((e["x"] + a * X) * MM + cs / 2, y); o.textOut(t); o.setCharSpace(0); c.drawText(o)
        return (e["x"], e["y"], W, Ht)

    def qr(s, e, donde):
        import segno
        L = e.get("lado", 18); q = segno.make(e["valor"], error="m", micro=False); M = list(q.matrix); n = len(M); X = L / (n + 8)
        if L < 15: err(f"{donde}: QR de {L} mm; mínimo 15")
        if X < .4: avi(f"{donde}: módulos del QR de {X:.2f} mm; acorta la dirección o agranda el código")
        if "ejemplo" in e["valor"] or "example" in e["valor"]: pend(f"{donde}: el QR lleva una dirección de ejemplo")
        c = s.c; c.setFillColor(CMYKColor(0, 0, 0, 0)); c.rect(e["x"] * MM, -(e["y"] + L) * MM, L * MM, L * MM, stroke=0, fill=1); c.setFillColor(CMYKColor(0, 0, 0, 1))
        p = c.beginPath()
        for r, fila in enumerate(M):
            i = 0
            while i < n:
                if fila[i]:
                    j = i
                    while j < n and fila[j]: j += 1
                    p.rect((e["x"] + (4 + i) * X) * MM, -(e["y"] + (5 + r) * X) * MM, (j - i) * X * MM, X * MM * 1.01); i = j
                else: i += 1
        c.drawPath(p, stroke=0, fill=1); return (e["x"], e["y"], L, L)

    def tabla(s, e, donde):
        F = e["filas"]; col = e.get("columnas", [1] * len(F[0])); tot = sum(col); pt = e.get("cuerpo", 7); y = e["y"]; g = e.get("grosor", .15); pad = 1
        L = lambda yy, k=1: s.linea({"x": e["x"], "y": yy, "x2": e["x"] + e["ancho"], "y2": yy, "color": e.get("color", "tinta"), "grosor": g * k}, donde)
        L(y, 2)
        for i, f in enumerate(F):
            x, h = e["x"], 0
            for j, t in enumerate(f):
                w = e["ancho"] * col[j] / tot
                if str(t):
                    neg = i == 0 and e.get("cabecera"); t = f"**{t}**" if neg else str(t)
                    r = s.texto({**{k: e[k] for k in ("color", "legal", "x_min") if k in e}, "x": x + (pad if j else 0), "y": y + pad, "ancho": w - pad * (2 if j else 1), "texto": t, "cuerpo": pt,
                                 "interlinea": 1.15, "alinear": "izq" if j == 0 else "dcha"}, donde); h = max(h, r[3])
                x += w
            y += h + 2 * pad - .4; L(y, 2 if i in (0, len(F) - 1) else 1)
        return (e["x"], e["y"], e["ancho"], y - e["y"])

    def hueco(s, e, donde):
        s.rect({**e, "color": "blanco", "borde": e.get("borde")}, donde)
        if e.get("texto"): s.texto({"x": e["x"] + 1, "y": e["y"] + 1, "ancho": e["ancho"] - 2, "texto": e["texto"], "cuerpo": e.get("cuerpo", 6), "color": "negro"}, donde)
        return (e["x"], e["y"], e["ancho"], e["alto"])


# ---------- montaje ----------
def en_panel(c, p, a4):
    """Coloca el origen en la esquina superior izquierda del panel, tal como se lee. Devuelve ancho y alto leídos."""
    X, Y = a4(p["x"], p["y"]); w, h, r = p["w"] * MM, p["h"] * MM, p["rot"] % 360
    if r == 0: c.translate(X, Y)
    elif r == 90: c.translate(X + w, Y); c.rotate(-90)
    elif r == 180: c.translate(X + w, Y - h); c.rotate(180)
    else: c.translate(X, Y - h); c.rotate(90)
    return (p["h"], p["w"]) if r % 180 else (p["w"], p["h"])


def fondo_de(n, fondo):
    if n in fondo: return fondo[n]
    for k in ("lateral_izq", "lateral_dcho", "trasera", "frente", "tapa", "base"):
        if n in (f"lengueta_{k}",) or n.startswith(f"solapa_{k}"): return fondo.get(k, fondo.get("todo"))
    return fondo.get("todo")


def limpiar(pdf):
    """Quita lo que reportlab añade solo: negro en RGB y fuentes Helvetica o Times sin usar."""
    for p in pdf.pages:
        p.contents_coalesce(); b = p.Contents.read_bytes()
        b = re.sub(rb"(?<![\d.])0 0 0 (rg|RG)\b", lambda m: b"0 0 0 1 " + (b"k" if m.group(1) == b"rg" else b"K"), b)
        b = re.sub(rb"BT /F\d+ [\d.]+ Tf [\d.]+ TL ET", b"", b); F = p.Resources.get("/Font", {})
        for n in list(F.keys()):
            if not re.search(rb"/" + n[1:].encode().replace(b"+", rb"\+") + rb" [\d.]+ Tf[^T]*?(?:Tj|TJ|T\*|Tc)", b) and str(F[n].get("/Subtype")) == "/Type1": del F[n]
        p.Contents = pdf.make_stream(b)


def trazar(c, cont, a4):
    q = c.beginPath()
    for o in cont:
        if o[0] == "M": q.moveTo(*a4(*o[1:]))
        elif o[0] == "L": q.lineTo(*a4(*o[1:]))
        else: q.curveTo(*a4(o[1], o[2]), *a4(o[3], o[4]), *a4(o[5], o[6]))
    q.close(); return q


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("-o", default="."); ap.add_argument("--borrador", action="store_true", help="no falla aunque haya errores"); a = ap.parse_args()
    import tempfile
    spec = json.load(open(a.spec, encoding="utf8")); spec["_tmp"] = tempfile.mkdtemp(); os.makedirs(a.o, exist_ok=True)
    base = os.path.dirname(os.path.abspath(a.spec)); rec = Recursos(spec, base); t = TQ.crear(spec["estructura"])
    sg, ms, mar = spec.get("sangrado", 3), spec.get("margen_seguridad", 3), 14
    ref = re.sub(r"[^\w.-]+", "-", spec.get("ref", "packaging")); ruta = os.path.join(a.o, ref + ".pdf")
    PW, PH = t.W + 2 * mar, t.H + 2 * mar + 8; ox, oy = t.origen
    a4 = lambda x, y: ((x - ox + mar) * MM, (PH - (y - oy) - mar) * MM)
    c = canvas.Canvas(ruta, pagesize=(PW * MM, PH * MM), pageCompression=1); c.setTitle(f"{spec.get('nombre', ref)} {spec.get('version', '')}".strip()); c.setAuthor(""); c.setCreator("packaging-skills")
    capa = lambda n: c._code.append(f"/OC /{n} BDC"); fin = lambda: c._code.append("EMC")

    # fondo con sangrado, recortado a la silueta + sangrado
    capa("Arte"); fondo = spec.get("fondo", {}); c.saveState()
    for k in fondo:
        if k != "todo" and k not in t.paneles: err(f"fondo: el panel «{k}» no existe. Hay: {', '.join(t.paneles)}")
    sil = unary_union([p.buffer(sg, join_style=2) for p in t.silueta]); q = c.beginPath()
    for pol in ([sil] if sil.geom_type == "Polygon" else sil.geoms):
        pts = list(pol.exterior.coords); q.moveTo(*a4(*pts[0])); [q.lineTo(*a4(*z)) for z in pts[1:-1]]; q.close()
    c.clipPath(q, stroke=0, fill=0)
    for ex in (sg, 0):
        for orden in ("solapa", "cara"):
            for n, p in t.paneles.items():
                if (p["tipo"] == "cara") != (orden == "cara") or p["tipo"] == "pegado": continue
                f = fondo_de(n, fondo) or ("blanco" if fondo and not ex and p["tipo"] == "cara" else None)
                if f:
                    c.setFillColor(rec.color(f)); X, Y = a4(p["x"] - ex, p["y"] + p["h"] + ex); c.rect(X, Y, (p["w"] + 2 * ex) * MM, (p["h"] + 2 * ex) * MM, stroke=0, fill=1)
    # la zona de pegado va sin tinta, salvo 3 mm junto al hendido
    for n, p in t.paneles.items():
        if p["tipo"] == "pegado" and "lateral_izq" in t.paneles and fondo_de("lateral_izq", fondo):
            c.setFillColor(rec.color(fondo_de("lateral_izq", fondo))); X, Y = a4(p["x"] + p["w"] - 3, p["y"] + p["h"] + sg); c.rect(X, Y, 3 * MM, (p["h"] + 2 * sg) * MM, stroke=0, fill=1)

    # elementos
    LZ = Lienzo(c, rec, spec); sellos = getattr(t, "sellado", []); cuerpos = {}
    for n, els in spec.get("paneles", {}).items():
        if n not in t.paneles: err(f"El panel «{n}» no existe. Hay: {', '.join(t.paneles)}"); continue
        p = t.paneles[n]; cajas = []
        if p["tipo"] == "pegado" and els: err(f"{n}: es zona de pegado, no lleva arte")
        for i, e in enumerate(els):
            d = f"{n} #{i + 1} ({e.get('id') or e.get('nombre') or e.get('texto', e['tipo'])[:24]!s})".replace("\n", " ")
            fun = getattr(LZ, e["tipo"], None)
            if not fun: err(f"{d}: tipo «{e['tipo']}» desconocido"); continue
            c.saveState(); w, h = en_panel(c, p, a4)
            if e.get("decorativo") and e["tipo"] != "texto":      # puede sangrar, pero no invadir la cara vecina
                vec = lambda dx, dy: any(q2 is not p and q2["tipo"] == "cara" and q2["x"] < p["x"] + p["w"] / 2 + dx * p["w"] < q2["x"] + q2["w"] and q2["y"] < p["y"] + p["h"] / 2 + dy * p["h"] < q2["y"] + q2["h"] for q2 in t.paneles.values())
                L = {"izq": 0 if vec(-1, 0) else sg, "dcha": 0 if vec(1, 0) else sg, "arr": 0 if vec(0, -.51) else sg, "aba": 0 if vec(0, .51) else sg}
                orden = ["arr", "dcha", "aba", "izq"]; k = (p["rot"] % 360) // 90; g = {orden[z]: L[orden[(z + k) % 4]] for z in range(4)}
                q = c.beginPath(); q.rect(-g["izq"] * MM, -(h + g["aba"]) * MM, (w + g["izq"] + g["dcha"]) * MM, (h + g["arr"] + g["aba"]) * MM); c.clipPath(q, stroke=0, fill=0)
            r = fun(e, d); c.restoreState()
            if "_pt" in e: cuerpos[d] = e["_pt"]
            if not r or e.get("decorativo"): continue
            b = box(r[0], r[1], r[0] + r[2], r[1] + r[3]); seg = box(ms, ms, w - ms, h - ms).buffer(.05)
            if not seg.contains(b): err(f"{d}: se sale del margen de seguridad de {ms} mm (ocupa x {r[0]:.1f}–{r[0] + r[2]:.1f}, y {r[1]:.1f}–{r[1] + r[3]:.1f} en un panel de {w:.1f} × {h:.1f})")
            for db, bb in cajas:
                k = b.intersection(bb); 
                if k.area > .3 and min(k.bounds[2] - k.bounds[0], k.bounds[3] - k.bounds[1]) > .25: err(f"{d}: pisa a {db}")
            cajas.append((d, b))
            if sellos and p["rot"] == 0 and any(x.intersects(box(p["x"] + b.bounds[0], p["y"] + b.bounds[1], p["x"] + b.bounds[2], p["y"] + b.bounds[3])) for x in sellos): err(f"{d}: cae en la zona de sellado o cierre de la bolsa")
    c.restoreState(); fin()

    # troquel: tintas planas propias, en sobreimpresión
    capa("Troquel"); c.saveState(); c.setStrokeOverprint(True); c.setLineWidth(.5)
    corte, hend = CMYKColorSep(0, 1, 0, 0, spotName="Troquel", density=1), CMYKColorSep(1, 0, 0, 0, spotName="Hendido", density=1)
    c.setStrokeColor(corte)
    if t.archivo:
        d = LZ._svg(rec.archivo(t.archivo) or sys.exit(f"No encuentro {t.archivo}"), corte, "troquel"); from reportlab.graphics import renderPDF
        if abs(d.width / MM - t.W) > 1.5 or abs(d.height / MM - t.H) > 1.5: avi(f"El troquel mide {d.width / MM:.1f} × {d.height / MM:.1f} mm y has indicado {t.W} × {t.H}")
        X, Y = a4(0, t.H); renderPDF.draw(d, c, X, Y)
    else:
        for k in t.contornos(): c.drawPath(trazar(c, k, a4), stroke=1, fill=0)
        for k in t.cortes: c.line(*a4(*k[:2]), *a4(*k[2:]))
        for g in t.agujeros:
            if g[0] == "circulo": X, Y = a4(g[1], g[2]); c.circle(X, Y, g[3] * MM, stroke=1, fill=0)
            else:
                X, Y = a4(g[1], g[2]); q = c.beginPath()
                q.roundRect(X - 16 * MM, Y - 3 * MM, 32 * MM, 6 * MM, 3 * MM); q.circle(X, Y + 1.5 * MM, 5 * MM); c.drawPath(q, stroke=1, fill=0)
        c.setStrokeColor(hend); c.setDash(4, 2)
        for k in t.hendidos: c.line(*a4(*k[:2]), *a4(*k[2:]))
    c.restoreState(); fin()

    # guías y pie de imprenta
    capa("Guias"); c.saveState(); g = CMYKColor(.7, 0, .9, 0); c.setStrokeColor(g); c.setFillColor(g); c.setLineWidth(.25); c.setDash(1, 1.5)
    for n, p in t.paneles.items():
        if p["tipo"] != "cara": continue
        X, Y = a4(p["x"] + ms, p["y"] + p["h"] - ms); c.rect(X, Y, max(0, p["w"] - 2 * ms) * MM, max(0, p["h"] - 2 * ms) * MM)
    c.restoreState(); c.saveState(); c.setFillColor(CMYKColor(0, 0, 0, 1)); c.setFont(rec.fu["texto"], 7)
    usadas = ["CMYK"] + list(rec.planas); est = "BORRADOR, no imprimir" if (R["errores"] or R["pendientes"]) else "Listo para revisar"
    lin = f"{ref}   {spec.get('nombre', '')}   {spec.get('version', '')}   Escala 1:1   Plano {t.W:.1f} × {t.H:.1f} mm   Tintas: {', '.join(usadas)}   Troquel y Hendido no se imprimen   {est}"
    while pdfmetrics.stringWidth(lin, rec.fu["texto"], 7) > (PW - 2 * mar) * MM and "   " in lin: lin = lin.rsplit("   ", 2)[0] + "   " + est if lin.count("   ") > 2 else ref
    c.drawString(mar * MM, 6 * MM, lin); c.restoreState(); fin(); c.save()

    # capas y cajas del PDF
    import pikepdf
    from pikepdf import Name, Dictionary, Array, String
    with pikepdf.open(ruta, allow_overwriting_input=True) as pdf:
        limpiar(pdf); pg = pdf.pages[0]; oc = {}
        for n in ("Arte", "Troquel", "Guias"):
            D = Dictionary(Type=Name.OCG, Name=String(n))
            if n == "Guias": D.Usage = Dictionary(Print=Dictionary(PrintState=Name.OFF), View=Dictionary(ViewState=Name.ON))
            oc[n] = pdf.make_indirect(D)
        if "/Properties" not in pg.Resources: pg.Resources.Properties = Dictionary()
        for n, o in oc.items(): pg.Resources.Properties[Name("/" + n)] = o
        pdf.Root.OCProperties = Dictionary(OCGs=Array(oc.values()), D=Dictionary(Order=Array(oc.values()), ON=Array(oc.values()), AS=Array([Dictionary(Event=Name.Print, Category=Array([Name.Print]), OCGs=Array([oc["Guias"]]))])))
        x0, y0 = mar * MM, (PH - mar - t.H) * MM; tr = [x0, y0, x0 + t.W * MM, y0 + t.H * MM]; s2 = sg * MM
        pg.TrimBox = Array([round(v, 3) for v in tr]); pg.BleedBox = Array([round(v, 3) for v in (tr[0] - s2, tr[1] - s2, tr[2] + s2, tr[3] + s2)]); pdf.save(ruta)
    import pymupdf
    dpi = min(300, int(2400 / (max(PW, PH) / 25.4))); pymupdf.open(ruta)[0].get_pixmap(dpi=max(72, dpi)).save(os.path.join(a.o, ref + ".png"))
    json.dump({"paneles": t.paneles, "origen": t.origen, "margen": mar, "alto_pagina": PH, "tipo": spec["estructura"]["tipo"], "estructura": spec["estructura"]}, open(os.path.join(a.o, ref + ".plano.json"), "w"))
    print(json.dumps({"pdf": ruta, "plano_mm": [round(t.W, 1), round(t.H, 1)], "tintas": usadas, "estado": est, **{k: v for k, v in R.items() if not k.startswith("_")}, "cuerpos_pt": cuerpos}, ensure_ascii=False, indent=1))
    if R["errores"] and not a.borrador: sys.exit(1)


if __name__ == "__main__": main()
