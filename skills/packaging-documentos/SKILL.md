---
name: packaging-documentos
description: "Generar lo que va dentro de la caja según el tipo de producto: manual de instrucciones, guía rápida, información de seguridad, prospecto, garantía, hoja de montaje, declaración de conformidad e instrucciones de reciclaje, en varios idiomas y en PDF para imprenta o en Word. Se usa cuando piden un manual, instrucciones, un prospecto o la documentación de un producto. Se usa junto con packaging-auditoria y la skill del sector."
---

# Packaging: manuales y documentación

`DIR` = la carpeta de esta skill. La primera vez en cada sesión: `bash DIR/scripts/instalar.sh`.

**Antes de seguir, carga `packaging-auditoria`** (datos de empresa y marca) **y la skill del sector.** Si es un producto nuevo, `packaging-crear` hace la caja.

## 1. Qué documentos lleva
Se mira `references/documentos.md` y se responde con una tabla corta: documento, si va en la caja, en qué formato, en qué idiomas, quién aporta los datos y la norma con su marca. Se separa siempre:
- **Dentro de la caja** (se genera aquí).
- **Lo guarda la empresa** o se publica en la web (se prepara borrador).
- **Lo hace otro**: ficha de datos de seguridad, prospecto de un medicamento, evaluación clínica, análisis de riesgos. No se redacta: se pide.

## 2. Reunir los datos
Se piden de una vez: funciones y mandos, datos técnicos, piezas incluidas, dibujos, análisis de riesgos, normas aplicadas en los ensayos, manual del fabricante si existe, países de venta.

**Lo que afecta a la seguridad no se inventa.** Los riesgos salen del análisis de riesgos, de la norma del producto o del manual del fabricante. Si solo hay conocimiento general, se redacta un borrador, se marca cada aviso como «por validar» en el mensaje y se dice quién tiene que aprobarlo. Un dato que falta se escribe `[RELLENAR dato]`.

El manual del fabricante sirve de fuente de datos, no de texto: se reescribe, se corrige y se quita su modelo si la empresa no lo quiere.

## 3. Escribir
Un archivo Markdown por idioma, según `references/manual.md`. Hay una base en `plantillas/manual.md`.
- Primero el español, o el idioma del usuario, completo y revisado. Después las traducciones.
- Mismos apartados, pasos, avisos y cifras en todos los idiomas. El script comprueba el número de apartados; el resto se repasa a mano.
- Los textos que fija la ley (declaración simplificada, frases CLP, advertencias de juguetes) se copian de la versión oficial de cada idioma. No se traducen.

## 4. Maquetar
Se escribe `manual.json` (formato en la cabecera del script) y se genera:

    python3 DIR/scripts/manual.py manual.json -o CARPETA

| Contenido | Formato |
|---|---|
| Hasta 2 páginas de texto por idioma y 1 o 2 idiomas | Desplegable |
| Más | Librillo A6 o A5, grapado, múltiplo de 4 |
| Montaje con dibujos | A4 o A3, casi sin texto |
| Garantía, aviso suelto, tarjeta | Una hoja A6 o A7 |

Se comprueba que cabe plegado en la caja y se suma su grosor. Se miran todas las páginas en imagen. Los errores se corrigen; los pendientes dejan el PDF en borrador.

**En Word:** `pandoc manual.es.md -o manual.es.docx`, o la skill `docx`. Es lo mejor para que lo revisen el laboratorio, el responsable técnico o el traductor antes de maquetar.

## 5. Comprobar
- `preflight.py` de `packaging-auditoria` sobre el PDF.
- Caja, manual, etiqueta y declaración dicen lo mismo: modelo, empresa, dirección, tensión, potencia, medidas y capacidad.
- Cada paso se puede seguir sin haber visto el producto. Cada aviso dice el peligro, la consecuencia y cómo evitarlo.
- La lista de `documentos.md` está completa para todos los países.

## 6. Entregar
PDF, los Markdown y los borradores aparte. En el mensaje, qué falta: datos, símbolos, validación técnica, traductor nativo y firma. Las declaraciones se entregan **sin firmar y como borrador**: las firma la empresa cuando tiene los ensayos.

El manual también es un residuo: cuenta como papel (PAP 22) en las instrucciones de reciclaje de la caja.
