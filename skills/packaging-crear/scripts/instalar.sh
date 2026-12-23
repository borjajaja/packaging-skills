#!/usr/bin/env bash
# Dependencias de packaging-crear y packaging-documentos.
pip install --break-system-packages -q reportlab svglib fonttools pymupdf pikepdf shapely segno python-barcode pillow numpy 2>&1 | grep -v -i "warning" || true
python3 -c "import reportlab, svglib, fontTools, pymupdf, pikepdf, shapely, segno, barcode, PIL, numpy; print('dependencias OK')"
