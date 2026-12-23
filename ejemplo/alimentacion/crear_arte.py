"""Crea arte-ejemplo.pdf: etiqueta de miel inventada, a escala 1:1, con errores puestos a propósito."""
import os
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
W, H = 180, 80
c = canvas.Canvas(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arte-ejemplo.pdf"), pagesize=(W * mm, H * mm))
c.setTitle("Etiqueta de ejemplo")
def t(x, y, s, pt, f="Helvetica"):
    c.setFillColorCMYK(0, .3, .6, .85); c.setFont(f, pt); c.drawString(x * mm, (H - y) * mm, s)
c.setFillColorCMYK(0, .12, .45, 0); c.rect(0, 0, W * mm, H * mm, stroke=0, fill=1)
c.setStrokeColorCMYK(0, .3, .6, .5); c.setLineWidth(.4); c.line(92 * mm, 6 * mm, 92 * mm, 74 * mm)
t(10, 24, "MARCA EJEMPLO", 20, "Helvetica-Bold")
t(10, 34, "Miel con almendras", 14)
t(10, 50, "100 % natural. Refuerza tus defensas", 9, "Helvetica-Bold")
t(98, 14, "Ingredientes: miel (90 %), almendras (10 %).", 7)
t(98, 34, "Consumir preferentemente antes del fin de: ver tapa", 4.5)
t(98, 37, "Conservar en lugar fresco y seco. Lote: ver tapa", 4.5)
t(98, 52, "Peso neto: 250 g", 7)
t(98, 62, "Empresa Ejemplo S.L., Calle Inventada 1, 00000 Ciudad", 7)
c.save()
