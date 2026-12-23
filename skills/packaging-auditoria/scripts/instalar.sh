#!/usr/bin/env bash
# Instala las dependencias (entorno de Claude). Tarda ~1 min la primera vez.
# skia-pathops, svgpathtools y shapely no los usan los scripts: son para geometría puntual (ver SKILL.md §2).
pip install --break-system-packages -q pymupdf pikepdf svgelements svgpathtools pyclipper skia-pathops \
  shapely segno python-barcode zxing-cpp reportlab svglib openpyxl pillow fonttools 2>&1 | grep -v -i "warning" || true
python3 -c "import pymupdf, pikepdf, svgelements, pyclipper, segno, barcode, zxingcpp, reportlab, svglib; print('dependencias OK')"
