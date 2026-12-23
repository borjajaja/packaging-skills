---
name: packaging-auditoria
description: "Skill base de packaging: diseñar, auditar, corregir y medir cajas, etiquetas, manuales y envases de cualquier producto, con normativa común de la UE, ES, IT, FR, PT y DE, códigos de barras, preimpresión e informe con los errores señalados sobre el arte. Se usa siempre en tareas de packaging, junto con la skill packaging-* del sector."
---

# Packaging: método base

`DIR` = la carpeta de esta skill. Los scripts están en `DIR/scripts` y las referencias en `DIR/references`.
La primera vez en cada sesión hay que ejecutar `bash DIR/scripts/instalar.sh`.

## 0. Identificar la tarea
Se identifica la **pieza** (envase, manual, etiqueta de producto, caja máster o envío) y la **acción**.
Según la acción, se ejecutan estos pasos:

| Acción | Pasos |
|---|---|
| Analizar | 1 → 2 |
| Auditar | 1 → 2 → 3 → 6 (con las figuras de 7) |
| Corregir | 1 → 2 → 3 → 4 → 6 (con las figuras de 7) |
| Crear un envase | Skill `packaging-crear` |
| Crear un manual u otro documento | Skill `packaging-documentos` |
| Generar piezas sueltas (etiquetas, códigos) | 1 → 5 (y 2 sobre lo generado) |

Antes de nada se lee siempre `references/empresa.md`: tiene los datos y reglas fijas de la empresa. Si sigue siendo la plantilla (contiene `[RELLENAR]`), se piden al usuario la razón social, la dirección postal y el email que deben aparecer en el envase, y se sigue con esos datos. Nunca se inventan.

**Identidad de marca.** Antes de crear o auditar se busca, en los archivos del proyecto, en la carpeta del producto y en los adjuntos, el **manual de marca** y los **packagings de referencia** de la empresa. Si están, se siguen al pie de la letra:
- Del manual: logo y su zona de respeto, colores (Pantone y CMYK), tipografías, tono e iconografía.
- De los packagings de referencia: estructura, retícula, jerarquía, orden de los paneles, posición del bloque legal y acabados.
- Si se contradicen, manda el manual, salvo que el usuario diga otra cosa, y se avisa.
- **La ley manda sobre los dos.** Un packaging de referencia puede llevar errores (Punto Verde, símbolos pequeños, textos ilegibles): se copia el diseño, nunca el fallo, y se dice qué se ha cambiado y por qué.
- En una auditoría, lo que se aparta del manual es un hallazgo más, con «Manual de marca, pág. X» como base. Suele ser IMPORTANTE o MEJORA.
- Si no hay manual ni ejemplos y se pide un diseño nuevo, se piden una vez. Si el usuario no los tiene, se sigue y se dice qué se ha decidido por él.

## 0 bis. Elegir el sector
1. Si el usuario dice qué tipo de packaging es, manda lo que diga. Si no, se deduce del arte o del nombre del producto.
2. Se carga la skill del sector. Si toca más de una, se cargan todas y gana la regla más estricta.
3. En la primera respuesta se dice qué sector se aplica, para que el usuario pueda corregirlo.
4. Solo se pregunta si la duda cambia la norma: ¿cosmético o medicamento?, ¿juguete o decoración?

| Producto | Skill |
|---|---|
| Electrónica y aparatos eléctricos | `packaging-electronica` |
| Alimentación y complementos alimenticios | `packaging-alimentacion` |
| Bebidas | `packaging-bebidas` |
| Cosmética, perfumería e higiene | `packaging-cosmetica` |
| Juguetes y productos infantiles | `packaging-juguetes-infantil` |
| Ropa, textil, calzado y complementos | `packaging-textil-calzado` |
| Limpieza, químicos, velas y pinturas | `packaging-hogar-quimicos` |
| Salud: sanitarios, medicamentos y protección | `packaging-salud` |
| Alimento y productos para mascotas | `packaging-mascotas` |
| Otros productos de consumo y packs | `packaging-otros` |

Si la skill del sector no está instalada, se avisa, se audita lo común y se deja lo demás como pendiente. No se aprueba un packaging sin haber revisado su sector.

## 1. Ficha del caso
Se pregunta solo lo que falte y no se pueda sacar del archivo:
- Producto y sector, y lo que pida la skill del sector en «Pedir».
- Países y canal: retail, e-commerce o B2B.
- Componentes del envase: material, gramaje y si se separan a mano.
- Quién figura como fabricante y como importador UE.
- P/N de la marca y **modelo del fabricante** (para comprobar que no aparece).
- Arte final en PDF o `.ai` guardado con compatibilidad PDF. Si el `.ai` no se abre, se pide que lo exporte a PDF. Si solo hay imagen, la auditoría es visual y no se pueden dar medidas fiables.

## 2. Análisis técnico (scripts)
1. **Preflight:**
   `preflight.py ARTE.pdf --prohibido "<modelo fabricante>" --requerido "<P/N>" "<calle de la empresa>" "<email de contacto>"`
   Comprueba cajas y sangrado, fuentes, texto vivo y cuerpo mínimo, ppi, RGB, tintas planas y sobreimpresión.
2. **Medidas:**
   `medir.py ARTE.pdf --png mapa.png` → se mira el mapa y se localizan los símbolos (CE, Triman, pictogramas, logos…) por su número de bloque.
   Para afinar una medida: `--region X0 Y0 X1 Y1` en mm. Para un texto vivo: `--texto "…"`.
3. **Troquel**, si lo hay: `sangrado.py ARTE.pdf --color "#hex del troquel" --comprobar` → elementos que invaden el margen de seguridad.
4. **Altura de letra:** `altura_x.py ARTE.pdf --min 1.2` → textos con la x por debajo del mínimo legal (alimentos, químicos).
5. **Códigos:** `codigos.py verificar ARTE.pdf` → contenido, dígito de control y magnificación.
6. **Revisión visual:** se renderiza cada página y se mira (ver `references/tecnico.md`). Los scripts no sustituyen esta revisión.

Para geometría que los scripts no cubren se escribe código puntual con las librerías ya instaladas: `skia-pathops` para booleanas entre trazados con curvas, `svgpathtools` para longitudes e intersecciones de curvas y `shapely` para áreas y distancias.

## 3. Auditoría
- **Legal del sector:** la skill `packaging-*` que toque.
- **Legal común:** `references/normativa.md` (antes del informe, hacer la búsqueda de estado normativo que indica ese archivo). Para el detalle (calendario PPWR, roles y RAP, documentación del envase, aduana): `references/guia-legal.md`.
- **Técnica:** `references/tecnico.md`.
- **Según la pieza:** `references/etiquetas.md` o `references/manuales.md`.

Cada hallazgo tiene que apoyarse en una medida, una salida de script o algo visto en el render. No se dan hallazgos supuestos.

## 4. Corrección
El archivo original no se modifica nunca. Se entrega:
- **Siempre:** la tabla del informe, con la corrección concreta y los textos listos para copiar.
- **Piezas listas para colocar:** códigos en SVG (`codigos.py`), guías de sangrado y seguridad (`sangrado.py`) y bloques de texto legal en PDF o SVG con texto vivo.
- **Solo si se pide una versión corregida:** una copia `_corregido.pdf` con cambios mínimos. Si un cambio necesita rediseño (mover bloques, rehacer una cara), no se fuerza: se describe en el informe para hacerlo en Illustrator.

## 5. Creación y generación
- **Etiquetas en lote** desde CSV o Excel: `etiquetas_lote.py plantilla.json datos.csv -o salida.pdf [--por-archivo CAMPO]`. El formato de la plantilla está en la cabecera del script. Después: `codigos.py verificar` y `preflight.py` sobre el resultado.
- **Códigos sueltos:** `codigos.py ean13 | gs1128 | qr | control`.
- **Envases completos desde cero:** skill `packaging-crear` (troquel, diseño, arte final y 3D).
- **Manuales, prospectos, garantías y declaraciones:** skill `packaging-documentos`.
- Si no están instaladas, se dice, y se entregan los bloques sueltos: textos legales por idioma, símbolos con su medida, códigos y guías.

Todo se guarda en la carpeta del usuario, editable en Illustrator.

## 6. Informe (siempre con este formato)
Se entrega **siempre en Word (.docx), con los errores señalados sobre el arte**, y se guarda en la carpeta del producto. No hace falta que el usuario lo pida. El Word se hace en A4 apaisado, con la skill `docx` si está disponible y, si no, con `python-docx`.

1. **Cabecera:** producto, referencia/EAN, países, canal, archivo y versión revisados.
2. **Resumen:** nº de críticos / importantes / mejoras → **APTO** o **NO APTO PARA IMPRESIÓN**. Basta un CRÍTICO para que sea NO APTO.
3. **Tabla:** # | Severidad | Pieza | Problema (con la medida) | Corrección concreta (qué, dónde, tamaño, texto exacto) | Norma y artículo con su marca [V], [S] o [M] (o "Criterio técnico").
   - **CRÍTICO:** incumple una obligación vigente, o el arte no se puede imprimir. Si la base es [M], se comprueba antes de llamarlo crítico.
   - **IMPORTANTE:** obligación condicionada o que entra en vigor antes de que se agote la tirada; riesgo alto; o criterio técnico que afecta a la calidad.
   - **MEJORA:** el resto.
   - En la columna de la pieza se indica la figura: «Caja (FR) (Fig. 3)».
4. **Errores señalados sobre el arte** (§7), justo después de la tabla.
5. **Textos listos para copiar** en la lengua de cada país de venta (ES, IT, FR, PT, DE).
6. **Datos a confirmar con el proveedor.**
7. **Cambios normativos próximos** que afecten al diseño (skill del sector y calendario de `guia-legal.md`).
8. **Cierre:** "Revisión técnica, no asesoramiento jurídico."

## 7. Errores señalados sobre el arte (obligatorio en toda auditoría)
Cada hallazgo se marca sobre el arte con **el mismo número que en la tabla**. Se hace con `senalar.py figuras.json -o CARPETA --hallazgos 1,2,…,M1,…`; el formato del JSON está en la cabecera del script. Las cajas van en mm de la página, como en `medir.py`, y el script las gira con la figura.

**Código visual:** rojo = CRÍTICO, naranja = IMPORTANTE, ocre = MEJORA. Línea discontinua = falta algo, o es el sitio propuesto para añadirlo. Azul = remite a otra figura. Verde = hueco libre para recolocar.

**Figuras, en este orden y solo si la pieza existe:**
1. Caja desplegada completa, con recuadros azules que remiten a las demás figuras.
2. Cada panel con hallazgos, girado como se lee.
3. Bloque legal y de reciclaje, ampliado.
4. Etiqueta del producto.
5. Manual, un idioma por figura.
6. Caja máster.
7. Fotos o imágenes con problemas.

**Debajo de cada figura:** la lista de sus números con la corrección en pocas palabras.

**Reglas:**
- Todo hallazgo aparece en al menos una figura. Los que no se ven en el arte (documentación, nombres de archivo, web) se enumeran al final como «Sin ubicación en el arte». El script dice cuáles faltan.
- Un número no tapa el texto o símbolo que señala, ni a otro número. Si no cabe, se cambia `pos` o se añade un detalle ampliado.
- Se miran todas las figuras, y también las páginas del Word pasadas a PDF, antes de entregar.
- Si después cambia la tabla (se añade, quita o renumera un hallazgo), se rehacen las figuras.
