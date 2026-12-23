---
name: packaging-crear
description: "Generar un packaging completo desde cero: estructura y troquel, diseño, textos legales, símbolos, códigos de barras, arte final en PDF para imprenta y vista en 3D. Se usa cuando piden crear, diseñar o maquetar una caja, etiqueta, bolsa, blíster, colgante o faja de cualquier producto. Se usa junto con packaging-auditoria y la skill del sector."
---

# Packaging: crear desde cero

Lleva un producto de la idea al arte final en PDF a escala 1:1. `DIR` = la carpeta de esta skill.
La primera vez en cada sesión: `bash DIR/scripts/instalar.sh`.

**Antes de seguir, carga `packaging-auditoria`** (datos de empresa, marca, normativa común) **y la skill del sector.** Dicen qué tiene que llevar el envase; esta, cómo se construye. Si falta alguna, avisa y deja ese contenido como pendiente.

Si el producto lleva papeles dentro (manual, prospecto, seguridad, garantía), carga también `packaging-documentos`.

## 1. Brief
Saca lo que puedas de los archivos del proyecto y pregunta el resto **en una sola tanda**:
- Producto: qué es, medidas, peso, fragilidad, qué va dentro. Fotos o dibujos.
- Países y canal (tienda, e-commerce, B2B). Cantidad y presupuesto, si importan.
- Manual de marca y packagings de referencia. Cómo se usan: `packaging-auditoria` §0.
- Datos legales: razón social, dirección, email, modelo, EAN, origen, y los que pida la skill del sector.
- Troquel del impresor, si lo hay. Manda sobre cualquier otro.

Lo que falte y no bloquee el diseño se escribe en el arte como `[RELLENAR dato]`. **No se inventan datos técnicos, certificados, ensayos, EAN, direcciones ni resultados.** Si el usuario no está, se sigue con lo razonable y se dice qué se ha supuesto.

## 2. Estructura
Se elige con `references/estructuras.md`. Medida interior = producto + protección + holgura. Se comprueba con:

    python3 DIR/scripts/troquel.py '{"tipo":"estuche","ancho":80,"fondo":40,"alto":120}'

Se busca el mínimo espacio vacío y el menor número de materiales. Se dice qué código de material le toca a cada pieza.

## 3. Contenido antes que diseño
Se escribe la lista de todo lo que lleva el envase, con panel, texto exacto por idioma, tamaño mínimo y norma con su marca [V], [S] o [M]. Sale de la skill del sector, de `normativa.md` y del brief. Si no cabe, se resuelve aquí (estructura mayor, prospecto, etiqueta multipágina), no bajando la letra.

## 4. Diseño
Se sigue `references/diseno.md`. Con manual de marca se aplica tal cual. Sin él, se proponen **dos direcciones distintas** del frontal, montadas en 3D, y se deja elegir antes de maquetar el resto. Si el usuario pide ir directo, se hace una.

## 5. Arte final
Se escribe `packaging.json` (formato en la cabecera de `maquetar.py`) y se genera:

    python3 DIR/scripts/maquetar.py packaging.json -o CARPETA
    python3 DIR/scripts/vista3d.py CARPETA/REF.pdf -o CARPETA/REF-3d.png

- Los **errores** se corrigen todos. No se entrega con errores.
- Los **avisos** se miran uno a uno y se cuentan los que queden.
- Los **pendientes** (símbolos oficiales, EAN, datos) no impiden entregar un borrador, pero el PDF sale marcado como «BORRADOR, no imprimir».
- Símbolos: `references/simbolos.md`. Solo se dibuja el CE. **Los demás no se redibujan ni se imitan:** se carga el archivo oficial.
- Se miran **siempre** el plano y el 3D, y se amplía cada panel. Los scripts no ven un diseño feo, un texto confuso ni un dibujo mal colocado.

## 6. Auditoría del resultado
Se pasa el método de `packaging-auditoria` (§2 y §3) sobre el PDF generado, como si fuera de otro: `preflight.py`, `codigos.py verificar`, `altura_x.py` si hay mínimo legal, y la lista del paso 3 punto por punto. Se corrige lo que salga antes de entregar. El informe en Word solo se hace si lo piden.

## 7. Entrega
Una carpeta con:

    01-arte/         REF.pdf (1:1, capas Arte, Troquel y Guias), packaging.json
    02-documentos/   manual y lo que toque (packaging-documentos)
    03-vistas/       3D y plano en PNG

En el mensaje: qué se ha hecho, qué se ha decidido por el usuario y **qué falta antes de imprimir**, en una lista corta. Siempre incluye:
- Troquel definitivo del fabricante y prueba en blanco con el producto dentro.
- Perfil de color y prueba de imprenta.
- Traducciones revisadas por un nativo.
- En alimentos, salud, químicos y juguetes: visto bueno del responsable técnico.

No se dice «listo para imprimir» si queda algún pendiente.

## Editar en Illustrator
El PDF se abre con el texto vivo, las tintas planas y las capas. Las líneas de cada párrafo pueden salir como objetos separados: se unen con «Área de texto» o se cambia el JSON y se vuelve a generar, que es más rápido. Hace falta tener instaladas las fuentes.
