# Etiquetas de producto, de caja máster y de envío

El contenido legal está en `normativa.md` y en la skill del sector; aquí no se repite.
Este archivo cubre qué lleva cada tipo de etiqueta y las especificaciones de los códigos.

## 1. Qué lleva cada etiqueta

| Tipo | Contenido mínimo | Código |
|---|---|---|
| **Producto** (rating label, pegatina en el producto) | Marca y P/N interno (nunca el modelo del fabricante, ver `empresa.md`); lote o nº de serie; fabricante o importador UE (normativa §1, filas 1–3); país de origen; y lo que pida la skill del sector (en electrónica: valores eléctricos, CE, RAEE y pilas). | EAN-13 opcional; QR si lleva batería, desde el 18-2-2027 |
| **Envase de venta** | Normativa §1 y §2 completas | EAN-13: no lo exige la ley, pero sí las tiendas |
| **Caja máster / bulto** | Referencia, cantidad, EAN de la unidad, peso, dimensiones, lote y origen | GS1-128 con (02) GTIN de la unidad + (37) cantidad, o (01) GTIN-14 de la caja |
| **Envío (palé o bulto logístico, GS1)** | Remitente, destinatario, referencia de pedido y SSCC | GS1-128 con (00) SSCC, siempre en la parte inferior de la etiqueta |

La etiqueta de transportista (MRW, SEUR…) la genera el transportista. No se diseña, solo se deja sitio para ella.

## 2. Especificaciones de los códigos (GS1)

### EAN-13
- Módulo X = 0,33 mm al 100 %. Magnificación permitida: 80–200 %.
- Símbolo al 100 %: 37,29 × 25,93 mm. No se recortan las barras en altura.
- Zonas de silencio: 11X a la izquierda y 7X a la derecha.
- Colores: barras oscuras sobre fondo claro. Nada de barras rojas o en una tinta clara.
- El último dígito es de control: `codigos.py control`.

### GS1-128 (SSCC y otros AIs)
- Logística: X entre 0,495 y 1,016 mm, altura de barras ≥ 31,75 mm, zonas de silencio de 10X.
- Los AIs de longitud variable, como (10) lote o (21) serie, van al final.

### QR
- Lado ≥ 15 mm para que se lea en el envase, con 4 módulos de zona de silencio.
- La URL tiene que ser permanente. QR de batería: lleva a la página de producto con la información de la batería (decisión de la empresa).

### Comprobación obligatoria
Antes de entregar, leer cada código del arte final con `codigos.py verificar`. Debe coincidir el contenido, ser correcto el dígito de control y estar la magnificación en rango.

### Formatos no soportados por los scripts
ITF-14 y DataMatrix. Si se piden, se dice y se propone una alternativa (GS1-128 o QR).

## 3. Formatos de etiqueta habituales
- Envío logístico GS1: 100 × 150 mm (A6 aprox.) o A5.
- Producto: depende de la superficie. Se mide con `medir.py` sobre el plano del producto.
