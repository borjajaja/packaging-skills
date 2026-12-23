[![Portada: encuentra los errores antes que la imprenta](web/portada.png)](https://borjajaja.github.io/packaging-skills/)

# Skills de packaging para Claude

Para diseñadores de packaging de cualquier sector. Hacen tres cosas:

| | Le das | Te devuelve |
|---|---|---|
| **[Auditar](#auditar)** | El arte final en PDF | Un informe en Word con cada error señalado sobre el diseño y su corrección |
| **[Crear](#crear-un-envase-desde-cero)** | El producto, sus medidas y los países | El troquel, el diseño, el PDF para imprenta y una vista en 3D |
| **[Documentar](#manuales-y-documentos)** | Los datos del producto | El manual y los papeles que van dentro de la caja |

Cubren la normativa de la UE, España, Italia, Francia, Portugal y Alemania.

**[Ver la página](https://borjajaja.github.io/packaging-skills/)**, con un ejemplo interactivo y todas las descargas.

**En esta guía:** [Instalar](#instalar) · [Las skills](#las-skills) · [Auditar](#auditar) · [Crear un envase](#crear-un-envase-desde-cero) · [Manuales](#manuales-y-documentos) · [Tu marca](#personalízalas-con-tu-empresa) · [Límites](#hasta-dónde-llegan) · [Dudas](#dudas-habituales) · [Scripts](#los-scripts-por-separado) · [Contribuir](#contribuir)

## Instalar

**Claude (web o escritorio)**
1. Descarga de [`descargas/`](descargas) los ZIP que necesites:

   | Si quieres | Descarga |
   |---|---|
   | Auditar | `packaging-auditoria` + tus sectores |
   | Crear envases | Lo anterior + `packaging-crear` |
   | Hacer manuales | `packaging-auditoria` + `packaging-documentos` + tus sectores |

2. Sube cada ZIP, sin descomprimir, desde el apartado de skills de tu cuenta. Los pasos actuales están en la [ayuda de Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
3. Activa la ejecución de código. Sin ella no puede medir ni generar los PDF.

**Claude Code** (instala todas)
```
/plugin marketplace add borjajaja/packaging-skills
/plugin install packaging-skills@packaging
```

Después no hay que aprender comandos: se lo pides con tus palabras.

## Las skills

**La base hace falta siempre.** De las demás, instala las que uses.

| Skill | Para |
|---|---|
| **`packaging-auditoria`** (base) | Método, medidas en mm, códigos de barras, preimpresión, reciclaje por país, claims e informe |
| **`packaging-crear`** | El envase entero desde cero, hasta el PDF de imprenta |
| **`packaging-documentos`** | Manuales, seguridad, prospectos, garantías y declaraciones |
| `packaging-electronica` | Aparatos, cargadores, audio, lámparas |
| `packaging-alimentacion` | Alimentos, complementos y envases en contacto con comida |
| `packaging-bebidas` | Vino, cerveza, licores, refrescos, agua |
| `packaging-cosmetica` | Cremas, maquillaje, perfumes, jabones, toallitas |
| `packaging-juguetes-infantil` | Juguetes, juegos, puericultura |
| `packaging-textil-calzado` | Ropa, zapatos, bolsos, etiquetas colgantes |
| `packaging-hogar-quimicos` | Limpieza, velas, ambientadores, pinturas, etiquetas CLP |
| `packaging-salud` | Productos sanitarios, medicamentos, protección |
| `packaging-mascotas` | Pienso, snacks, accesorios |
| `packaging-otros` | Menaje, muebles, bricolaje, joyería, packs, e-commerce |

**Claude elige la que toca** según el producto y te dice cuál usa. También puedes indicárselo tú: «es un cosmético» o «usa la de juguetes». Si un producto toca dos sectores, como un altavoz para niños, usa las dos y aplica la regla más estricta.

## Auditar

> Audita esta etiqueta de mermelada. Se vende en España e Italia.

> Audita esta caja y dime además qué se sale del manual de marca.

![Etiqueta de miel inventada con los errores señalados](ejemplo/alimentacion/resultado.jpg)

*Marca y producto inventados, con errores puestos a propósito.*

1. **Le das el arte** en PDF a escala 1:1, o en `.ai` guardado con compatibilidad PDF. Con una imagen suelta, las medidas no son fiables.
2. **Lo mide** con scripts: símbolos, altura de la letra, sangrado, tintas, resolución y códigos de barras.
3. **Lo compara** con la norma común a todos los envases, la de tu sector y la de cada país de venta.
4. **Te da un informe en Word** con el veredicto, la tabla de errores y cada uno numerado sobre el diseño, con el texto exacto de la corrección.

Los colores marcan la gravedad: rojo, crítico (no se debe imprimir así); naranja, importante; ocre, mejora. Tu archivo original no se toca.

## Crear un envase desde cero

> Crea desde cero la caja de este hervidor: 1,7 litros, 2200 W, para España y Portugal. Mide 20 × 17 × 24 cm.

![Caja de hervidor inventada, montada en 3D](ejemplo/crear/resultado/3d.jpg)

Esta caja está hecha entera con las skills. Puedes ver el [PDF para imprenta](ejemplo/crear/resultado/EJ-HV17-caja.pdf), el [manual](ejemplo/crear/resultado/EJ-HV17-manual.pdf) y los [archivos de partida](ejemplo/crear).

### Qué conviene darle
- Producto, medidas y peso, y qué más va dentro de la caja.
- Países de venta y canal: tienda, e-commerce o B2B.
- Razón social, dirección, email, modelo y EAN.
- Fotos o dibujos del producto.
- Manual de marca y alguna caja anterior.
- El troquel de tu impresor, si lo tienes.

Lo que falte te lo pregunta de una vez. Si no lo sabes todavía, sigue y deja un hueco `[RELLENAR]`.

### Cómo trabaja
1. **Elige la estructura** y la dibuja a tu medida, con el material y su código de reciclaje.
2. **Escribe todos los textos** antes de diseñar: qué es obligatorio en cada país, en qué panel va y a qué tamaño.
3. **Diseña el frontal.** Con manual de marca, lo sigue. Sin él, te propone dos direcciones en 3D para que elijas.
4. **Maqueta el resto** y genera el PDF.
5. **Audita su propio resultado** como si fuera de otro, y lo corrige.
6. **Te dice qué falta** antes de imprimir.

### Estructuras

| Nombre | Para |
|---|---|
| `estuche` | Caja con solapas: cosmética, electrónica, alimentos secos |
| `caja_envio` | Caja de cartón ondulado, máster, e-commerce |
| `bandeja` | Tapa y fondo de una caja de regalo (se hacen dos) |
| `faja` | Funda para packs, jabones, velas |
| `envolvente` | Etiqueta que rodea un bote o una botella |
| `etiqueta`, `redonda` | Etiquetas y tapas |
| `colgante` | Etiqueta colgante de ropa |
| `blister` | Cartón con agujero para gancho |
| `bolsa_pie` | Bolsa que se sostiene de pie |
| `propio` | El troquel de tu impresor, en PDF o SVG |

### El PDF que sale
- Escala 1:1, en CMYK y tintas planas, con 3 mm de sangrado.
- Texto editable y fuentes incrustadas.
- Tres capas: **Arte**, **Troquel** y **Guias**. El troquel y los hendidos van en sus propias tintas planas y en sobreimpresión.

### Los fallos que detecta solo
Texto que no cabe, que pisa a otro o que sale del margen. Letra legal y símbolos por debajo del mínimo. Dígito de control o tamaño del EAN incorrectos. QR pequeño. Imágenes con poca resolución. Caracteres que la fuente no tiene. Texto en la zona de sellado de una bolsa.

### Símbolos oficiales
Solo dibuja el **CE**. Los demás (contenedor tachado, Triman, pictogramas de peligro, logo ecológico…) no se redibujan: guarda los archivos oficiales en una carpeta `simbolos/` y los coloca a su tamaño. Si falta uno, deja un hueco rosa con su medida. En [`simbolos.md`](skills/packaging-crear/references/simbolos.md) está el nombre de cada archivo y de dónde sale.

## Manuales y documentos

> Haz el manual de este hervidor en español y portugués, en A6. Te paso los datos técnicos.

> ¿Qué documentos tiene que llevar dentro una mascarilla FFP2?

Primero te dice **qué papeles lleva tu producto** y luego los hace:

| Producto | Dentro de la caja |
|---|---|
| Electrónica | Manual con seguridad y reciclaje |
| Con Bluetooth o wifi | Además, frecuencias, potencia y declaración de conformidad, completa o simplificada |
| Con batería | Además, carga, uso y cómo quitarla |
| Juguetes | Instrucciones y advertencias; montaje si lo hace un adulto |
| Producto sanitario | Instrucciones de uso, salvo las clases I y IIa que se usan con seguridad sin ellas |
| Medicamento | El prospecto aprobado por la agencia, sin tocar una palabra |
| Protección (EPI) | Instrucciones y declaración de conformidad, o la web donde está |
| Cosmética | Prospecto solo si las precauciones o los ingredientes no caben en el envase |
| Limpieza y químicos | Normalmente nada: va en la etiqueta. La ficha de datos de seguridad no va en la caja |
| Alimentos y bebidas | Nada, salvo el modo de empleo si no va en el envase |
| Ropa | Nada suelto: composición y cuidado van en la etiqueta cosida |
| Muebles | Montaje, carga máxima y fijación antivuelco |

Es un resumen. La tabla completa, con la norma de cada caso, está en [`documentos.md`](skills/packaging-documentos/references/documentos.md).

- **Formatos:** librillo A4, A5, A6 o a medida, y desplegable de los paneles que quieras.
- **Idiomas:** español, portugués, italiano, francés, alemán e inglés, uno detrás de otro y con pestaña lateral.
- **También en Word**, para que lo revisen el laboratorio, el técnico o el traductor antes de maquetar.
- **Declaraciones de conformidad:** salen como borrador sin firmar. Las firma tu empresa cuando tiene los ensayos.
- **Avisos de seguridad:** los que no salgan de tus datos se marcan para que los valide un técnico.

**¿Vale con un QR?** Hoy no para la seguridad de un producto de consumo: va en papel. En diciembre de 2026 se aprobó en la UE que las instrucciones de muchos productos puedan ser digitales, pero aún no se aplica, y la información de seguridad para el consumidor seguirá en papel o en el producto.

## Personalízalas con tu empresa

Vienen en blanco. Con estos dos pasos, Claude trabaja con los datos y el estilo de tu marca.

### 1. Rellena los datos de tu empresa
Solo hay que hacerlo una vez, en la skill base. Abre [`empresa.md`](skills/packaging-auditoria/references/empresa.md) en **tu copia**, cambia cada `[RELLENAR]`, comprime la carpeta `packaging-auditoria` y súbela.

| Qué pones | Para qué lo usa Claude |
|---|---|
| Razón social, dirección y email | Escribe el bloque legal en los envases nuevos y comprueba que está bien en los que ya tienes |
| Marcas, y si son propias o de un tercero | Sabe quién tiene que figurar como fabricante y como importador |
| Colores, tipografías y tono | Diseña con tu identidad y detecta lo que se sale de ella |
| Reglas de la casa | Las aplica siempre, por ejemplo «el modelo de fábrica no aparece nunca» |

Si no quieres tocar el archivo, no pasa nada: Claude te pedirá los datos que necesite.

> No subas `empresa.md` relleno a un repositorio público.

### 2. Dale tu manual de marca y un par de cajas
Crea un **proyecto** en Claude y añade a sus archivos:

- **Tu manual de marca** en PDF.
- **Dos o tres packagings terminados** que te gusten, en PDF a escala 1:1. Mejor si son de la misma familia que lo que vas a diseñar.
- **Tus tipografías** (`.ttf` u `.otf`) y los símbolos oficiales en SVG, si vas a crear envases. Si el proyecto no los admite, adjúntalos en la conversación.

En las instrucciones del proyecto puedes pegar esto:

```
Sigue al pie de la letra el manual de marca y los packagings de referencia
de los archivos del proyecto: logo, colores, tipografías, retícula, orden de
los paneles y posición del bloque legal. Si algo de ellos incumple la
normativa, corrígelo y dime qué has cambiado y por qué.
```

**Qué copia de cada uno:** del manual, el logo, los colores, las tipografías y el tono. De las cajas, la estructura, la jerarquía y la colocación. Si se contradicen, manda el manual.

**La única excepción es la ley.** Si una caja de ejemplo lleva un símbolo demasiado pequeño o un sello que ya no se puede usar, Claude copia el diseño, pero no el error.

## Hasta dónde llegan

Son una herramienta de trabajo, **no asesoramiento jurídico**. Cada dato legal lleva su nivel de comprobación:

- **[V]** contrastado en el texto oficial
- **[S]** fuente secundaria u organismo público
- **[M]** o sin marca: sin verificar. Claude tiene que comprobarlo antes de darlo por obligatorio

Están revisadas a 23-12-2026 y la normativa cambia. Cada skill de sector termina con los enlaces a los textos oficiales.

**No inventan** datos técnicos, ensayos, certificados, códigos EAN ni direcciones. Mientras falte algo, el PDF sale marcado como «BORRADOR, no imprimir».

**Antes de imprimir siempre hace falta:**
- El troquel definitivo del fabricante del envase y una prueba en blanco con el producto dentro.
- El perfil de color y la prueba de tu imprenta.
- Un hablante nativo que revise cada idioma.
- En alimentos, medicamentos, productos sanitarios, químicos y juguetes, el visto bueno de un responsable técnico.

## Dudas habituales

**¿Tengo que instalarlas todas?** No. La base y las que uses.

**¿No usa la skill?** Comprueba que está activada y pídeselo por su nombre: «usa packaging-crear».

**¿Puedo editar el PDF en Illustrator?** Está preparado para ello: texto vivo, tintas planas y capas. Instala antes las fuentes. Ten en cuenta que los textos se abren línea a línea; la solución está en la siguiente pregunta. Para cambios de texto o medida es más rápido pedírselo a Claude, que lo genera de nuevo.

**¿Por qué los textos se abren línea a línea en Illustrator?** Es una limitación de los PDF que genera Claude: el formato guarda cada línea en su posición, no el párrafo entero. El texto sigue vivo, pero Illustrator crea un cuadro por línea. Con los SVG pasa lo mismo.

Se arregla conectando Claude Code al MCP de Illustrator, para que Claude trabaje dentro del documento abierto:

1. Instala Illustrator (Beta) desde Creative Cloud y Claude Code, los dos en el mismo ordenador.
2. En Illustrator (Beta), abre **MCP & Tools** en la barra superior. También está en Edición > Preferencias (Windows) o Illustrator > Ajustes (Mac). Si aparece la casilla para activar el servidor MCP, márcala.
3. Junto a Claude Code, copia el comando. Lleva tu clave personal: no la compartas.
4. Pégalo en la terminal y pulsa Intro. Solo se hace una vez.
5. Abre Claude Code en la terminal, con `claude`, o en la app Claude Desktop, en la pestaña Code con una sesión local. Las dos usan la misma configuración.
6. Con el PDF abierto en Illustrator, pídeselo:

```
En el documento que tengo abierto en Illustrator, los textos están partidos
línea a línea. Agrúpalos: un cuadro de texto de área por párrafo, con las
líneas unidas y sin saltos forzados. Mantén la posición, el ancho, la fuente,
el cuerpo, el interlineado y el color. No cambies ni una palabra y no toques
el troquel, los códigos ni los símbolos. Trabaja sobre una copia y, al
terminar, dime si algún texto no cabe en su cuadro.
```

Compara el resultado con el PDF original antes de imprimir. Tienes los pasos oficiales en la [ayuda de Adobe](https://helpx.adobe.com/illustrator/desktop/connect-with-other-apps-and-tools/connect-illustrator-to-ai-tools.html). Si no quieres usar la beta, hay un [MCP de código abierto](https://github.com/ie3jp/illustrator-mcp-server) para Illustrator 2024 o posterior; no es de Adobe.

**¿Por qué sale «BORRADOR»?** Porque falta un símbolo, un EAN o un dato. Claude te da la lista.

**¿Y si ya tengo troquel?** Pásaselo en PDF. Maqueta encima y comprueba que nada caiga en un pliegue.

**¿Sirve para vender fuera de la UE?** No. Reino Unido, Suiza o Estados Unidos tienen otras normas.

**¿Mis archivos se suben aquí?** No. Este repositorio solo tiene las instrucciones y los scripts. Trabajas en tu cuenta de Claude.

## Los scripts por separado

Se pueden usar sin Claude, con Python. El formato de cada JSON está en la cabecera de su script.

| Skill | Script | Qué hace |
|---|---|---|
| `packaging-auditoria` | `preflight.py` | Sangrado, fuentes, tintas, resolución, textos obligatorios y prohibidos |
| | `medir.py` | Mide en mm cada elemento y saca un mapa numerado |
| | `altura_x.py` | Altura de la x de cada texto |
| | `sangrado.py` | Sangrado y margen de seguridad a partir del troquel |
| | `codigos.py` | Crea y verifica EAN-13, GS1-128 y QR |
| | `etiquetas_lote.py` | Etiquetas en lote desde Excel o CSV |
| | `senalar.py` | Señala los errores sobre el arte |
| `packaging-crear` | `troquel.py` | Medidas y paneles de cada estructura |
| | `maquetar.py` | Genera el arte final |
| | `vista3d.py` | Monta el envase en 3D |
| `packaging-documentos` | `manual.py` | Maqueta manuales desde Markdown |

```
bash skills/packaging-auditoria/scripts/instalar.sh
bash skills/packaging-crear/scripts/instalar.sh

python3 skills/packaging-auditoria/scripts/preflight.py ARTE.pdf
python3 skills/packaging-crear/scripts/maquetar.py ejemplo/crear/packaging.json -o salida
python3 skills/packaging-crear/scripts/vista3d.py salida/EJ-HV17-caja.pdf -o salida/3d.png
python3 skills/packaging-documentos/scripts/manual.py ejemplo/crear/manual.json -o salida
```

## Qué hay en el repositorio

```
skills/       las 13 skills, cada una con sus instrucciones, referencias y scripts
descargas/    un ZIP por skill, listo para subir a Claude
ejemplo/      dos artes con errores, y una caja con su manual creados desde cero
index.html    la página
empaquetar.py rehace los ZIP después de un cambio
```

## Contribuir
- **Un error en la normativa:** abre un [issue](https://github.com/borjajaja/packaging-skills/issues) con el enlace a la fuente oficial.
- **Un sector nuevo:** copia una carpeta de `skills/`, cambia el contenido, añádela a la tabla de `packaging-auditoria` y ejecuta `python3 empaquetar.py`.
- **Una estructura nueva:** añade una función a `troquel.py` y apúntala en `estructuras.md`.
- No subas artes de clientes ni datos de empresa.

## Licencia
[MIT](LICENSE), de Borja Esteve. La tipografía incluida, Archivo, lleva la SIL OFL. Las dependencias tienen la suya; en particular, PyMuPDF es AGPL o comercial.
