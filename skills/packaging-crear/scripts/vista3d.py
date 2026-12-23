#!/usr/bin/env python3
"""Vista del envase montado a partir del resultado de maquetar.py. Sirve para ver el conjunto, no para imprimir.

  python3 vista3d.py CARPETA/REF.pdf -o vista.png [--lado dcho|izq] [--fondo F2F2F0]

Cajas y fajas en 3D; botes con etiqueta envolvente como cilindro; el resto, de frente.
Usa REF.plano.json, que maquetar.py deja junto al PDF.
"""
import argparse, json, math, re, sys
import numpy as np, pymupdf
from PIL import Image, ImageDraw, ImageFilter


def caras(pdf, pl, dpi):
    d = pymupdf.open(pdf); p = d[0]; k = 72 / 25.4; o = {}
    c = re.sub(rb"/OC /(Troquel|Guias) BDC.*?\nEMC", b"", p.read_contents(), flags=re.S)      # fuera troquel y guías
    d.update_stream(p.get_contents()[0], c); p = d.reload_page(p)
    ox, oy = pl["origen"]
    for n, q in pl["paneles"].items():
        if q["tipo"] != "cara": continue
        x, y = q["x"] - ox + pl["margen"], q["y"] - oy + pl["margen"]
        m = p.get_pixmap(dpi=dpi, clip=pymupdf.Rect(x * k, y * k, (x + q["w"]) * k, (y + q["h"]) * k))
        im = Image.frombytes("RGB", (m.width, m.height), m.samples)
        o[n] = im.rotate(q["rot"], expand=True) if q["rot"] else im
    return o


def perspectiva(im, dst, tam):
    w, h = im.size; src = [(2, 2), (w - 2, 2), (w - 2, h - 2), (2, h - 2)]; A = []; B = []
    for (X, Y), (x, y) in zip(dst, src): A += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; B += [x, y]
    k = np.linalg.solve(np.array(A, float), np.array(B, float))
    m = Image.new("L", tam, 0); ImageDraw.Draw(m).polygon(dst, fill=255)
    return im.transform(tam, Image.PERSPECTIVE, k, Image.BICUBIC), m


def luz(im, f): return im.point(lambda v: int(v * f))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf"); ap.add_argument("-o", required=True); ap.add_argument("--lado", default="dcho", choices=["dcho", "izq"]); ap.add_argument("--fondo", default="ECEDEE"); a = ap.parse_args()
    pl = json.load(open(a.pdf[:-4] + ".plano.json")); P = pl["paneles"]; S = 2; L = 1500 * S; bg = tuple(int(a.fondo[i:i + 2], 16) for i in (0, 2, 4))
    if "lateral_dcho" in P:
        W, D, H = P["frente"]["w"], P["lateral_dcho"]["w"], P["frente"]["h"]; sg = 1 if a.lado == "dcho" else -1
        an, inc, dist = math.radians(32) * sg, math.radians(17), 4.2 * max(W, D, H)
        def pr(x, y, z):                       # x dcha, y arriba, z hacia el observador; origen en el centro
            X, Z = x * math.cos(an) - z * math.sin(an), x * math.sin(an) + z * math.cos(an)
            Y, Z = y * math.cos(inc) - Z * math.sin(inc), y * math.sin(inc) + Z * math.cos(inc); f = dist / (dist - Z); return X * f, -Y * f
        w, h, d = W / 2, H / 2, D / 2; x = w * sg
        # lateral dcho: su borde izquierdo toca el frente; lateral izq: lo toca su borde derecho
        F = {"frente": [(-w, h, d), (w, h, d), (w, -h, d), (-w, -h, d)],
             "lateral": [(w, h, d), (w, h, -d), (w, -h, -d), (w, -h, d)] if sg > 0 else [(-w, h, -d), (-w, h, d), (-w, -h, d), (-w, -h, -d)],
             "tapa": [(-w, h, -d), (w, h, -d), (w, h, d), (-w, h, d)]}
        q = {k: [pr(*v) for v in vs] for k, vs in F.items()}; xs = [p[0] for v in q.values() for p in v]; ys = [p[1] for v in q.values() for p in v]
        k = L * .78 / max(max(xs) - min(xs), max(ys) - min(ys)); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        q = {n: [((p[0] - cx) * k + L / 2, (p[1] - cy) * k + L / 2) for p in v] for n, v in q.items()}
        im = Image.new("RGB", (L, L), bg); sm = Image.new("L", (L, L), 0)
        suelo = [((X - cx) * k + L / 2, (Y - cy) * k + L / 2) for X, Y in (pr(-w, -h, d), pr(w, -h, d), pr(w + d * .5 * sg, -h, -d), pr(-w + d * .5 * sg, -h, -d))]
        ImageDraw.Draw(sm).polygon(suelo, fill=130); sm = sm.resize((L // 4, L // 4)).filter(ImageFilter.GaussianBlur(L // 160)).resize((L, L)); im.paste(tuple(int(v * .62) for v in bg), (0, 0), sm)
        C = caras(a.pdf, pl, min(400, int(L * .8 / max(W, D, H) * 25.4)))
        C["lateral"] = C["lateral_dcho" if sg > 0 else "lateral_izq"]
        for n, f in (("tapa", 1), ("lateral", .84), ("frente", .97)):
            if n in C: g, m = perspectiva(luz(C[n], f), q[n], (L, L)); im.paste(g, (0, 0), m)
            elif n == "tapa": ImageDraw.Draw(im).polygon(q[n], fill=tuple(int(v * .5) for v in bg))
    elif pl["tipo"] == "envolvente":
        C = caras(a.pdf, pl, 300); ps = [C[n] for n in ("dorso_izq", "frente", "dorso_dcho")]; h = ps[0].height; T = Image.new("RGB", (sum(p.width for p in ps), h)); x = 0
        for p in ps: T.paste(p, (x, 0)); x += p.width
        Rp = T.width / (2 * math.pi); esc = L * .6 / max(2 * Rp, h * 1.25); R2, H2 = int(Rp * esc), int(h * esc); A = np.asarray(T.resize((int(T.width * esc), H2)), float); n = A.shape[1]; v = np.arange(-R2, R2); th = np.arcsin(np.clip(v / R2, -1, 1))
        G = A[:, ((n / 2 + th * R2).astype(int)) % n] * (.55 + .45 * np.cos(th))[None, :, None]; im = Image.new("RGB", (L, L), bg); dr = ImageDraw.Draw(im); c0 = L // 2; e = int(R2 * .16); y = (L - H2) // 2; b = int(H2 * .1)
        dr.rectangle([c0 - R2, y - b, c0 + R2, y + H2 + b], fill=(205, 208, 210)); dr.ellipse([c0 - R2, y + H2 + b - e, c0 + R2, y + H2 + b + e], fill=(190, 193, 196)); dr.ellipse([c0 - R2, y - b - e, c0 + R2, y - b + e], fill=(228, 230, 232))
        g = Image.fromarray(G.astype("uint8"))
        for i in range(2 * R2): dy = int(e * math.sqrt(max(0, 1 - ((i - R2) / R2) ** 2))); im.paste(g.crop((i, 0, i + 1, H2)), (c0 - R2 + i, y + dy))
    else:
        C = caras(a.pdf, pl, 300); g = C.get("cara") or C.get("frente") or next(iter(C.values())); k = L * .72 / max(g.size); g = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS); im = Image.new("RGB", (L, L), bg); p = ((L - g.width) // 2, (L - g.height) // 2)
        sm = Image.new("L", (L, L), 0); z = ImageDraw.Draw(sm); (z.ellipse if pl["tipo"] == "redonda" else z.rectangle)([p[0] + 20, p[1] + 30, p[0] + g.width + 20, p[1] + g.height + 30], fill=90); im.paste(tuple(int(v * .6) for v in bg), (0, 0), sm.resize((L // 4, L // 4)).filter(ImageFilter.GaussianBlur(12)).resize((L, L)))
        m = Image.new("L", g.size, 255)
        if pl["tipo"] == "redonda": m = Image.new("L", g.size, 0); ImageDraw.Draw(m).ellipse([0, 0, *g.size], fill=255)
        im.paste(g, p, m)
    im.resize((L // S, L // S), Image.LANCZOS).save(a.o); print(a.o)


if __name__ == "__main__": main()
