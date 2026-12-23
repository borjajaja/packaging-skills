#!/usr/bin/env python3
"""Troqueles paramétricos en mm. Lo usa maquetar.py; suelto, enseña los paneles y su tamaño.

  python3 troquel.py '{"tipo":"estuche","ancho":80,"fondo":40,"alto":120}'

Medidas INTERIORES. Tipos:
  estuche       ancho, fondo, alto, [grosor 0.5], [cierre "trasero"|"alterno"], [pegado 15]
                paneles: frente, lateral_dcho, trasera, lateral_izq, tapa, base (+ solapas)
  caja_envio    ancho, fondo, alto, [grosor 3]   caja de solapas (FEFCO 0201), los mismos paneles
  faja          ancho, fondo, alto, [grosor 0.4] funda abierta por arriba y abajo
  bandeja       ancho, fondo, alto, [grosor 0.5] media caja de tapa y fondo: panel "cara" + 4 paredes
  etiqueta      ancho, alto, [radio 0]           panel "cara"
  redonda       diametro                         panel "cara"
  envolvente    diametro, alto, [solape 8], [frente mm]   bote o botella: paneles frente, dorso_izq, dorso_dcho
  colgante      ancho, alto, [radio 2], [taladro 4], [caras 2]   paneles frente, dorso
  blister       ancho, alto, [radio 4]           cartón con euroagujero: paneles frente, dorso
  bolsa_pie     ancho, alto, fuelle, [sellado 8] bolsa que se sostiene: paneles frente, fuelle, dorso
  propio        archivo (PDF/SVG del impresor), ancho_total, alto_total, paneles {nombre:{x,y,w,h,rot}}

Es un troquel de partida para diseñar y presupuestar. El definitivo lo da el fabricante del envase:
si ya lo tienes, usa «propio».
"""
import json, math, sys
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union


class Troquel:
    def __init__(s):
        s.paneles, s.formas, s.radios, s.hendidos, s.cortes, s.agujeros, s.archivo = {}, [], {}, [], [], [], None

    def panel(s, n, x, y, w, h, rot=0, tipo="cara"):
        """rot = grados que se gira el contenido (sentido horario) respecto al plano."""
        s.paneles[n] = dict(x=x, y=y, w=w, h=h, rot=rot, tipo=tipo)
        s.formas.append(Polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]))

    def forma(s, pts, radios=()):
        s.formas.append(Polygon(pts))
        for i, r in radios:
            s.radios[(round(pts[i][0], 2), round(pts[i][1], 2))] = r

    def cerrar(s):
        u = unary_union([f.buffer(0.01, join_style=2) for f in s.formas]).buffer(-0.01, join_style=2)
        u = u.simplify(0.05)
        s.silueta = [u] if u.geom_type == "Polygon" else list(u.geoms)
        xs = [p.bounds for p in s.silueta]
        x0, y0 = min(b[0] for b in xs), min(b[1] for b in xs)
        s.origen = (x0, y0)
        s.W, s.H = max(b[2] for b in xs) - x0, max(b[3] for b in xs) - y0
        return s

    def contornos(s):
        """Lista de contornos; cada uno, lista de órdenes ('M'|'L',x,y) o ('C',x1,y1,x2,y2,x,y)."""
        out = []
        for p in s.silueta:
            pts = list(p.exterior.coords)[:-1]
            n = len(pts); seg = []
            for i, q in enumerate(pts):
                r = next((v for (a, b), v in s.radios.items() if abs(a - q[0]) < .15 and abs(b - q[1]) < .15), 0)
                a, b = pts[i - 1], pts[(i + 1) % n]
                da, db = math.dist(q, a), math.dist(q, b)
                r = min(r, da * .98, db * .98)
                o = "M" if not seg else "L"
                if r < .1:
                    seg.append((o, *q)); continue
                e = (q[0] + (a[0] - q[0]) * r / da, q[1] + (a[1] - q[1]) * r / da)
                f = (q[0] + (b[0] - q[0]) * r / db, q[1] + (b[1] - q[1]) * r / db)
                k = .5523
                seg.append((o, *e))
                seg.append(("C", e[0] + (q[0] - e[0]) * k, e[1] + (q[1] - e[1]) * k,
                            f[0] + (q[0] - f[0]) * k, f[1] + (q[1] - f[1]) * k, *f))
            out.append(seg)
        return out


def _tubo(t, e, W, D, H, x0, y0, pegado):
    """Cuerpo de 4 caras: pegado | lateral_izq | frente | lateral_dcho | trasera."""
    x = x0 + pegado
    c = min(pegado * .5, 10)
    t.forma([(x0, y0 + c), (x, y0 + .5), (x, y0 + H - .5), (x0, y0 + H - c)])
    t.paneles["pegado"] = dict(x=x0, y=y0, w=pegado, h=H, rot=0, tipo="pegado")
    pos = {}
    for n, w in (("lateral_izq", D), ("frente", W), ("lateral_dcho", D), ("trasera", W - .5)):
        t.panel(n, x, y0, w, H); pos[n] = (x, w)
        t.hendidos.append((x, y0, x, y0 + H)); x += w
    return pos


def estuche(e):
    g = e.get("grosor", .5); W, D, H = e["ancho"] + g, e["fondo"] + g, e["alto"] + 2 * g
    t = Troquel(); peg = e.get("pegado", 15); leng = max(10, min(20, D * .4))
    y0 = D + leng; pos = _tubo(t, e, W, D, H, 0, y0, peg)
    sop = max(12, min(W / 2 - 1, D * .8, 60))
    alterno = e.get("cierre", "trasero") == "alterno"
    for arriba in (True, False):
        yb, s = (y0, -1) if arriba else (y0 + H, 1)
        cara = "trasera" if (arriba or not alterno) else "frente"
        x, w = pos[cara]; i = .5
        t.forma([(x + i, yb), (x + w - i, yb), (x + w - i, yb + s * D), (x + i, yb + s * D)])
        n = "tapa" if arriba else "base"
        rot = (180 if arriba else 0) if cara == "trasera" else (0 if arriba else 180)
        t.paneles[n] = dict(x=x + i, y=min(yb, yb + s * D), w=w - 2 * i, h=D, rot=rot, tipo="cara")
        j = i + .5
        t.forma([(x + j, yb + s * D), (x + w - j, yb + s * D), (x + w - j, yb + s * (D + leng)), (x + j, yb + s * (D + leng))],
                [(2, leng * .8), (3, leng * .8)])
        t.paneles["lengueta_" + n] = dict(x=x + j, y=min(yb + s * D, yb + s * (D + leng)), w=w - 2 * j, h=leng, rot=rot, tipo="solapa")
        t.hendidos += [(x + i, yb, x + w - i, yb), (x + j + 5, yb + s * D, x + w - j - 5, yb + s * D)]
        t.cortes += [(x + j, yb + s * D, x + j + 5, yb + s * D), (x + w - j - 5, yb + s * D, x + w - j, yb + s * D)]
        for lat in ("lateral_izq", "lateral_dcho"):
            x, w = pos[lat]
            t.forma([(x + .7, yb), (x + w - .7, yb), (x + w - 3, yb + s * sop), (x + 3, yb + s * sop)], [(2, 4), (3, 4)])
            t.paneles[f"solapa_{lat}_{n}"] = dict(x=x + .7, y=min(yb, yb + s * sop), w=w - 1.4, h=sop, rot=0, tipo="solapa")
            t.hendidos.append((x + .7, yb, x + w - .7, yb))
    return t.cerrar()


def caja_envio(e):
    g = e.get("grosor", 3); W, D, H = e["ancho"] + g, e["fondo"] + g, e["alto"] + 2 * g
    t = Troquel(); a = D / 2 + g / 2; y0 = a; r = max(3, g) / 2
    pos = _tubo(t, e, W, D, H, 0, y0, e.get("pegado", 35))
    for arriba in (True, False):
        yb, s = (y0, -1) if arriba else (y0 + H, 1)
        for n, (x, w) in pos.items():
            t.forma([(x + r, yb), (x + w - r, yb), (x + w - r, yb + s * a), (x + r, yb + s * a)])
            t.hendidos.append((x + r, yb, x + w - r, yb))
            t.paneles[f"solapa_{n}_{'tapa' if arriba else 'base'}"] = dict(x=x + r, y=min(yb, yb + s * a), w=w - 2 * r, h=a, rot=0, tipo="solapa")
    return t.cerrar()


def faja(e):
    g = e.get("grosor", .4); t = Troquel()
    _tubo(t, e, e["ancho"] + 2 * g + .5, e["fondo"] + 2 * g + .5, e["alto"], 0, 0, e.get("pegado", 15))
    return t.cerrar()


def bandeja(e):
    g = e.get("grosor", .5); W, D, H = e["ancho"] + g, e["fondo"] + g, e["alto"] + g
    t = Troquel(); ps = max(8, min(15, H * .8))
    t.panel("cara", H, H, W, D)
    t.panel("pared_superior", H, 0, W, H, 180); t.panel("pared_inferior", H, H + D, W, H, 0)
    t.panel("pared_izq", 0, H, H, D, 90); t.panel("pared_dcha", H + W, H, H, D, 270)
    t.hendidos += [(H, H, H + W, H), (H, H + D, H + W, H + D), (H, H, H, H + D), (H + W, H, H + W, H + D)]
    for x, s in ((H, -1), (H + W, 1)):
        for y in (0, H + D):
            t.forma([(x, y + .5), (x + s * ps, y + 2.5), (x + s * ps, y + H - 2.5), (x, y + H - .5)])
            t.hendidos.append((x, y + .5, x, y + H - .5))
            t.paneles[f"pegado_{'i' if s < 0 else 'd'}{'s' if y == 0 else 'i'}"] = dict(x=min(x, x + s * ps), y=y, w=ps, h=H, rot=0, tipo="pegado")
    return t.cerrar()


def etiqueta(e):
    t = Troquel(); W, H, r = e["ancho"], e["alto"], e.get("radio", 0); t.panel("cara", 0, 0, W, H)
    t.radios = {(a, b): r for a in (0, W) for b in (0, H)}
    return t.cerrar()


def redonda(e):
    t = Troquel(); d = e["diametro"]; t.panel("cara", 0, 0, d, d); t.cerrar()
    t.radios = {(a, b): d / 2 for a in (0, d) for b in (0, d)}
    return t


def envolvente(e):
    t = Troquel(); L, H, s = math.pi * e["diametro"], e["alto"], e.get("solape", 8)
    f = e.get("frente", round(L * .36, 1)); l = (L - f) / 2
    t.panel("dorso_izq", 0, 0, l, H); t.panel("frente", l, 0, f, H); t.panel("dorso_dcho", l + f, 0, l, H)
    if s: t.panel("solape", L, 0, s, H, tipo="pegado")
    return t.cerrar()


def _dos_caras(e, r, agujero):
    t = Troquel(); W, H = e["ancho"], e["alto"]
    for i, n in enumerate(("frente", "dorso")[:e.get("caras", 2)]):
        x = i * (W + 15); t.panel(n, x, 0, W, H)
        for a in (x, x + W):
            for b in (0, H): t.radios[(round(a, 2), round(b, 2))] = r
        t.agujeros.append(agujero(x + W / 2))
    return t.cerrar()


def colgante(e):
    d = e.get("taladro", 4)
    return _dos_caras(e, e.get("radio", 2), lambda x: ("circulo", x, 3 + d, d / 2))


def blister(e):
    # euroagujero simplificado: 32 x 6 mm con ensanche central de 10 mm
    return _dos_caras(e, e.get("radio", 4), lambda x: ("euro", x, 10))


def bolsa_pie(e):
    t = Troquel(); W, H, F, s = e["ancho"], e["alto"], e["fuelle"], e.get("sellado", 8)
    t.panel("dorso", 0, 0, W, H, 180); t.panel("fuelle", 0, H, W, F, 0, "solapa"); t.panel("frente", 0, H + F, W, H)
    t.hendidos += [(0, H, W, H), (0, H + F / 2, W, H + F / 2), (0, H + F, W, H + F)]
    t.sellado = [box(0, 0, s, 2 * H + F), box(W - s, 0, W, 2 * H + F), box(0, 0, W, s + 25), box(0, 2 * H + F - s - 25, W, 2 * H + F)]
    return t.cerrar()


def propio(e):
    t = Troquel()
    for n, p in e["paneles"].items(): t.panel(n, p["x"], p["y"], p["w"], p["h"], p.get("rot", 0), p.get("tipo", "cara"))
    t.cerrar(); t.origen = (0, 0); t.W, t.H = e["ancho_total"], e["alto_total"]; t.archivo = e["archivo"]
    return t


TIPOS = dict(estuche=estuche, caja_envio=caja_envio, faja=faja, bandeja=bandeja, etiqueta=etiqueta, redonda=redonda,
             envolvente=envolvente, colgante=colgante, blister=blister, bolsa_pie=bolsa_pie, propio=propio)


def crear(e):
    if e.get("tipo") not in TIPOS: raise SystemExit(f"Tipo desconocido: {e.get('tipo')}. Hay: {', '.join(TIPOS)}")
    try: return TIPOS[e["tipo"]](e)
    except KeyError as k: raise SystemExit(f"Falta la medida {k} para «{e['tipo']}»")


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    t = crear(json.loads(sys.argv[1]))
    print(json.dumps({"plano_mm": [round(t.W, 1), round(t.H, 1)], "area_material_cm2": round(sum(p.area for p in t.silueta) / 100),
                      "paneles": {n: {"ancho": round(p["h"] if p["rot"] % 180 else p["w"], 1), "alto": round(p["w"] if p["rot"] % 180 else p["h"], 1), "tipo": p["tipo"]}
                                  for n, p in t.paneles.items()}}, ensure_ascii=False, indent=1))
