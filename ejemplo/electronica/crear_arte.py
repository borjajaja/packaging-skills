"""Crea arte-ejemplo.pdf: trasera inventada, a escala 1:1, con errores puestos a propósito."""
import os, sys
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "../../skills/packaging-auditoria/scripts"))
from codigos import modulos_ean13, digito_control

W, H = 180, 100
c = canvas.Canvas(os.path.join(AQUI, "arte-ejemplo.pdf"), pagesize=(W * mm, H * mm))
c.setTitle("Arte de ejemplo")
def t(x, y, s, pt, f="Helvetica", k=1):
    c.setFillColorCMYK(0, 0, 0, k); c.setFont(f, pt); c.drawString(x * mm, (H - y) * mm, s)
c.setFillColorCMYK(.08, .03, 0, 0); c.rect(0, 0, W * mm, H * mm, stroke=0, fill=1)
t(10, 18, "MARCA EJEMPLO", 20, "Helvetica-Bold")
t(10, 26, "Ratón óptico USB · 1200 DPI", 11)
t(10, 38, "Conexión USB 2.0. Cable de 1.5m. Compatible con Windows y macOS.", 8)
t(10, 44, "Embalaje ecológico y respetuoso con el medio ambiente", 8, "Helvetica-Bold")
t(10, 60, "Imported by Empresa Ejemplo S.L.", 7)
t(10, 64, "www.ejemplo.com", 7)
t(10, 80, "SCATOLA PAP 21 - RACOLTA CARTA", 3)
c.setStrokeColorCMYK(0, 0, 0, 1); c.setLineWidth(.8); c.rect(60 * mm, (H - 82) * mm, 7 * mm, 7 * mm)
t(60.8, 78, "RECICLA", 3.2, "Helvetica-Bold"); t(60.8, 80, "AL AZUL", 2.6)
ean = "200000000001"; ean += str(digito_control(ean))
c.setFillColorCMYK(0, 0, 0, 0); c.rect(125 * mm, (H - 88) * mm, 42 * mm, 28 * mm, stroke=0, fill=1)
c.setFillColorCMYK(0, 0, 0, 1); x0, X = 130.5, .33
for i, b in enumerate(modulos_ean13(ean)[1]):
    if b == "1": c.rect((x0 + i * X) * mm, (H - 83) * mm, X * mm, 20 * mm, stroke=0, fill=1)
t(133, 86.5, ean, 8)
c.save()
