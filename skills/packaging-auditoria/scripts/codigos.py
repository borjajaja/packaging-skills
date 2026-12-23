#!/usr/bin/env python3
"""Genera y verifica códigos de barras y QR en vector (SVG editable en Illustrator).

Generar:
  python3 codigos.py ean13 841234567890 [--mag 100] -o ean.svg
      12 dígitos → calcula el dígito de control; 13 → lo valida.
  python3 codigos.py gs1128 "(00)384123450000000011" [--x-mm 0.495] [--alto-mm 31.75] -o sscc.svg
      AIs entre paréntesis. Los AIs de longitud variable (10, 21…) deben ir al final, uno solo.
  python3 codigos.py qr "https://ejemplo.com/p/REF-001" [--lado-mm 20] -o qr.svg
  python3 codigos.py control 84123456789          → calcula el dígito de control GS1 (GTIN/SSCC)
Verificar (lee lo impreso en el arte y comprueba contenido, dígito de control y tamaño):
  python3 codigos.py verificar arte.pdf [--pagina 1] [--dpi 600]
  python3 codigos.py verificar codigo.svg | codigo.png
"""
import argparse, json, re, sys

# ---------- dígito de control GS1 (mod 10) ----------

def digito_control(num: str) -> int:
    s = sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(num)))
    return (10 - s % 10) % 10


def valida_gs1(num: str) -> bool:
    return num.isdigit() and digito_control(num[:-1]) == int(num[-1])

# ---------- módulos ----------

def modulos_ean13(code: str):
    from barcode import EAN13
    code = re.sub(r"\D", "", code)
    if len(code) == 13 and not valida_gs1(code):
        raise SystemExit(f"EAN-13 {code}: dígito de control incorrecto (debería ser {digito_control(code[:12])})")
    if len(code) not in (12, 13):
        raise SystemExit("EAN-13 necesita 12 o 13 dígitos")
    e = EAN13(code[:12])
    bits = e.build()[0]
    guardas = set(range(0, 3)) | set(range(45, 50)) | set(range(92, 95))
    return e.get_fullcode(), bits, guardas


AI_FIJOS = {"00": 18, "01": 14, "02": 14, "11": 6, "13": 6, "15": 6, "17": 6, "20": 2}


def modulos_gs1128(texto: str):
    from barcode import Gs1_128
    partes = re.findall(r"\((\d{2,4})\)([^()]+)", texto)
    if not partes:
        raise SystemExit("Formato: (AI)valor(AI)valor…")
    for i, (ai, val) in enumerate(partes):
        if ai in AI_FIJOS:
            if len(val) != AI_FIJOS[ai]:
                raise SystemExit(f"AI ({ai}) requiere {AI_FIJOS[ai]} dígitos, tiene {len(val)}")
            if ai in ("00", "01", "02") and not valida_gs1(val):
                raise SystemExit(f"AI ({ai}) {val}: dígito de control incorrecto (debería ser {digito_control(val[:-1])})")
        elif i != len(partes) - 1:
            raise SystemExit(f"AI ({ai}) es de longitud variable: colócalo al final")
    datos = "".join(ai + v for ai, v in partes)
    b = Gs1_128(datos)
    hri = "".join(f"({ai}){v}" for ai, v in partes)
    return hri, b.build()[0]


def matriz_qr(datos: str):
    import segno
    q = segno.make(datos, error="m", micro=False)
    return [list(f) for f in q.matrix], q.version

# ---------- salida SVG ----------

def _svg(ancho, alto, cuerpo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho:.3f}mm" height="{alto:.3f}mm" '
            f'viewBox="0 0 {ancho:.3f} {alto:.3f}">\n<g fill="#000">\n{cuerpo}</g>\n</svg>\n')


def _barras(bits, x0, y0, X, h, guardas=(), ext=0):
    """Une módulos contiguos en una sola barra (un rect por barra, editable)."""
    rects, i = [], 0
    while i < len(bits):
        if bits[i] == "1":
            j = i
            while j < len(bits) and bits[j] == "1":
                j += 1
            hh = h + (ext if i in guardas else 0)
            rects.append((x0 + i * X, y0, (j - i) * X, hh))
            i = j
        else:
            i += 1
    return rects


def svg_ean13(code, mag=100):
    full, bits, guardas = modulos_ean13(code)
    X = 0.33 * mag / 100
    h = 22.85 * mag / 100
    qz_izq, qz_der = 11 * X, 7 * X
    ext = 5 * X
    fs = 9 * X  # ≈ 3 mm a 100 %
    rects = _barras(bits, qz_izq, 0, X, h, guardas, ext)
    c = "".join(f'<rect x="{x:.4f}" y="{y:.4f}" width="{w:.4f}" height="{hh:.4f}"/>\n' for x, y, w, hh in rects)
    ty = h + 0.3
    t = (f'<text font-family="OCR-B, OCRB, Helvetica, Arial" font-size="{fs:.3f}" y="{ty + fs*0.72:.3f}">'
         f'<tspan x="{qz_izq - 8.5*X:.3f}">{full[0]}</tspan>'
         f'<tspan x="{qz_izq + 3*X + 0.6*X:.3f}" textLength="{42*X - 1.2*X:.3f}">{full[1:7]}</tspan>'
         f'<tspan x="{qz_izq + 50*X + 0.6*X:.3f}" textLength="{42*X - 1.2*X:.3f}">{full[7:]}</tspan></text>\n')
    return _svg(qz_izq + 95 * X + qz_der, ty + fs, c + t), {"contenido": full, "x_mm": round(X, 3),
            "ancho_simbolo_mm": round(qz_izq + 95 * X + qz_der, 2), "magnificacion_%": mag}


def svg_gs1128(texto, X=0.495, h=31.75):
    hri, bits = modulos_gs1128(texto)
    qz = 10 * X
    fs = max(2.5, X * 6)
    rects = _barras(bits, qz, 0, X, h)
    c = "".join(f'<rect x="{x:.4f}" y="{y:.4f}" width="{w:.4f}" height="{hh:.4f}"/>\n' for x, y, w, hh in rects)
    ancho = 2 * qz + len(bits) * X
    t = (f'<text font-family="Helvetica, Arial" font-size="{fs:.3f}" text-anchor="middle" '
         f'x="{ancho/2:.3f}" y="{h + 1 + fs:.3f}">{hri}</text>\n')
    return _svg(ancho, h + 1.5 + fs, c + t), {"contenido": hri, "x_mm": X, "alto_barras_mm": h,
            "ancho_simbolo_mm": round(ancho, 2)}


def svg_qr(datos, lado=20.0):
    m, ver = matriz_qr(datos)
    n = len(m)
    mod = lado / (n + 8)  # 4 módulos de zona de silencio por lado
    c = ""
    for y, fila in enumerate(m):
        x = 0
        while x < n:
            if fila[x]:
                x2 = x
                while x2 < n and fila[x2]:
                    x2 += 1
                c += f'<rect x="{(x+4)*mod:.4f}" y="{(y+4)*mod:.4f}" width="{(x2-x)*mod:.4f}" height="{mod:.4f}"/>\n'
                x = x2
            else:
                x += 1
    return _svg(lado, lado, c), {"contenido": datos, "version": ver, "modulo_mm": round(mod, 3), "lado_mm": lado}

# ---------- verificación ----------

def verificar(ruta, pagina=1, dpi=600):
    import pymupdf, zxingcpp
    from PIL import Image
    doc = pymupdf.open(ruta)
    page = doc[pagina - 1]
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    px2mm = 25.4 / dpi
    out = []
    for r in zxingcpp.read_barcodes(img):
        pos = r.position
        xs = [pos.top_left.x, pos.top_right.x, pos.bottom_left.x, pos.bottom_right.x]
        ys = [pos.top_left.y, pos.top_right.y, pos.bottom_left.y, pos.bottom_right.y]
        fmt = re.sub(r"[^A-Za-z0-9]", "", str(r.format).split(".")[-1])
        item = {"formato": fmt, "contenido": r.text,
                "ancho_barras_mm": round((max(xs) - min(xs)) * px2mm, 2),
                "pos_mm": [round(min(xs) * px2mm, 1), round(min(ys) * px2mm, 1)]}
        digs = re.sub(r"\D", "", r.text)
        if item["formato"] in ("EAN13", "EAN8", "UPCA"):
            item["control_ok"] = valida_gs1(digs)
            item["x_aprox_mm"] = round(item["ancho_barras_mm"] / 95, 3) if item["formato"] == "EAN13" else None
            if item.get("x_aprox_mm"):
                item["magnificacion_aprox_%"] = round(item["x_aprox_mm"] / 0.33 * 100)
        if item["formato"] in ("Code128", "GS1128") or r.text.startswith("]C1"):
            item["gs1_fnc1"] = r.text.startswith("(") or r.text.startswith("]C1")
            m = re.match(r"(?:\]C1)?\(?00\)?(\d{18})", r.text)
            if m:
                item["sscc_control_ok"] = valida_gs1(m.group(1))
        out.append(item)
    if not out:
        out.append({"aviso": "No se ha leído ningún código. Puede estar mal formado, demasiado pequeño o con poco contraste."})
    return out

# ---------- CLI ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["ean13", "gs1128", "qr", "control", "verificar"])
    ap.add_argument("dato")
    ap.add_argument("-o", "--salida")
    ap.add_argument("--mag", type=float, default=100, help="EAN-13: magnificación 80–200 %%")
    ap.add_argument("--x-mm", type=float, default=0.495)
    ap.add_argument("--alto-mm", type=float, default=31.75)
    ap.add_argument("--lado-mm", type=float, default=20)
    ap.add_argument("--pagina", type=int, default=1)
    ap.add_argument("--dpi", type=int, default=600)
    a = ap.parse_args()

    if a.tipo == "control":
        print(json.dumps({"base": a.dato, "digito": digito_control(a.dato), "completo": a.dato + str(digito_control(a.dato))}))
        return
    if a.tipo == "verificar":
        print(json.dumps(verificar(a.dato, a.pagina, a.dpi), ensure_ascii=False, indent=1))
        return
    if a.tipo == "ean13":
        if not 80 <= a.mag <= 200:
            print("AVISO: GS1 admite magnificación 80–200 %", file=sys.stderr)
        s, meta = svg_ean13(a.dato, a.mag)
    elif a.tipo == "gs1128":
        s, meta = svg_gs1128(a.dato, a.x_mm, a.alto_mm)
    else:
        s, meta = svg_qr(a.dato, a.lado_mm)
    salida = a.salida or f"{a.tipo}.svg"
    open(salida, "w").write(s)
    meta["archivo"] = salida
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.exit(main())
