[![Portada: encuentra los errores antes que la imprenta](web/portada.png)](https://borjajaja.github.io/packaging-skills/)

# Skills de packaging para Claude

**[Ver la página](https://borjajaja.github.io/packaging-skills/)** con un ejemplo interactivo y todas las descargas.

Para diseñadores de packaging de cualquier sector. Sirven para tres cosas:

- **Auditar los packagings que ya tienes.** Le das el arte final y devuelve un informe en Word con cada error **señalado sobre el diseño**, numerado y con su corrección.
- **Crear packagings nuevos desde cero:** troquel, diseño, textos legales, símbolos, códigos, PDF para imprenta y vista en 3D. Con tus datos, tu manual de marca y tus cajas anteriores como modelo.
- **Hacer lo que va dentro:** manual, información de seguridad, prospecto, garantía y declaraciones, según el tipo de producto y en varios idiomas.

![Etiqueta de miel inventada con los errores señalados](ejemplo/alimentacion/resultado.jpg)

*Marca y producto inventados.*

## Las skills

Hay una skill base, dos para crear y una por sector. **La base hace falta siempre.** De las demás, instala las que uses.

| Skill | Para |
|---|---|
| **`packaging-auditoria`** (base) | Método, medidas en mm, códigos de barras, preimpresión, reciclaje por país, claims e informe |
| **`packaging-crear`** | Generar el envase entero desde cero, hasta el PDF de imprenta |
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

**Claude elige la que toca** según el producto y te dice cuál usa. También puedes indicárselo tú: «es un cosmético» o «usa la de juguetes». Si un producto toca dos sectores, como un altavoz para niños, usa las dos.

Cubren la normativa de la UE, España, Italia, Francia, Portugal y Alemania.

## Instalación

**Claude (web o escritorio)**
1. Descarga de [`descargas/`](descargas) los ZIP de `packaging-auditoria`, `packaging-crear`, `packaging-documentos` y tus sectores.
2. Sube cada ZIP desde el apartado de skills de tu cuenta. Los pasos actuales están en la [ayuda de Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude). Hace falta tener activada la ejecución de código.

**Claude Code** (instala todas)
```
/plugin marketplace add borjajaja/packaging-skills
/plugin install packaging-skills@packaging
```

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

Así los tiene en todas las conversaciones del proyecto y no hay que adjuntarlos cada vez. En las instrucciones del proyecto puedes pegar esto:

```
Sigue al pie de la letra el manual de marca y los packagings de referencia
de los archivos del proyecto: logo, colores, tipografías, retícula, orden de
los paneles y posición del bloque legal. Si algo de ellos incumple la
normativa, corrígelo y dime qué has cambiado y por qué.
```

**Qué copia de cada uno:** del manual, el logo, los colores, las tipografías y el tono. De las cajas, la estructura, la jerarquía y la colocación. Si se contradicen, manda el manual.

**La única excepción es la ley.** Si una caja de ejemplo lleva un símbolo demasiado pequeño o un sello que ya no se puede usar, Claude copia el diseño, pero no el error.

## Cómo se usan

**Auditar un packaging que ya tienes**
> Audita esta etiqueta de mermelada. Se vende en España e Italia.

**Revisar también la marca**
> Audita esta caja y dime además qué se sale del manual de marca.

**Preparar uno nuevo**
> Prepara el packaging de una crema de manos de 50 ml siguiendo nuestro manual de marca y la caja de la crema facial. Se vende en España y Francia.

Para auditar, dale el **PDF a escala 1:1** o un `.ai` guardado con compatibilidad PDF. Con una imagen suelta, las medidas no son fiables.

**Hacer solo el manual**
> Haz el manual de este hervidor en español y portugués, en A6. Te paso los datos técnicos.

## Crear desde cero

![Caja de hervidor inventada, montada en 3D](ejemplo/crear/resultado/3d.jpg)

Este ejemplo está hecho entero con las skills. Mira el [PDF de la caja](ejemplo/crear/resultado/EJ-HV17-caja.pdf), el [manual](ejemplo/crear/resultado/EJ-HV17-manual.pdf) y los [archivos de partida](ejemplo/crear).

**Qué hace**
- **10 estructuras** a tu medida: estuche, caja de envío, tapa y fondo, faja, bote, etiqueta, etiqueta redonda, colgante, blíster y bolsa. También maqueta sobre el troquel de tu impresor.
- **PDF a escala 1:1** en CMYK y tintas planas, con texto vivo, sangrado y capas de arte, troquel y guías. Se abre en Illustrator.
- **Avisa de los fallos:** texto que no cabe, que pisa a otro o que sale del margen, letra y símbolos por debajo del mínimo, código de barras incorrecto, imágenes con poca resolución.
- **Decide qué documentos lleva cada producto** y cuáles no van en la caja, como la ficha de datos de seguridad.

**Qué no hace**
- No inventa datos técnicos, ensayos, certificados ni códigos EAN. Lo que falta queda como `[RELLENAR]` y el PDF sale marcado como borrador.
- No redibuja símbolos oficiales, salvo el CE. Los demás los pones tú en la carpeta `simbolos/`; dice de dónde sale cada uno.
- No sustituye al fabricante del envase: el troquel es de partida y hace falta una prueba en blanco.

## Hasta dónde llegan
Son una herramienta de revisión, **no asesoramiento jurídico**. Cada dato lleva su nivel de comprobación:

- **[V]** contrastado en el texto oficial
- **[S]** fuente secundaria u organismo público
- **[M]** o sin marca: sin verificar. Claude tiene que comprobarlo antes de darlo por obligatorio

Están revisadas a 23-12-2026 y la normativa cambia. Cada skill de sector termina con los enlaces a los textos oficiales. En alimentos, medicamentos, productos sanitarios, químicos y juguetes, el texto final lo valida siempre un responsable técnico. Las traducciones, un hablante nativo.

## Los scripts por separado
```
cd skills/packaging-auditoria/scripts
bash instalar.sh
python3 preflight.py ARTE.pdf
python3 medir.py ARTE.pdf --png mapa.png
python3 altura_x.py ARTE.pdf --min 1.2
python3 codigos.py verificar ARTE.pdf
python3 senalar.py figuras.json -o salida

cd ../../packaging-crear/scripts
python3 maquetar.py ../../../ejemplo/crear/packaging.json -o salida
python3 vista3d.py salida/EJ-HV17-caja.pdf -o salida/3d.png
python3 ../../packaging-documentos/scripts/manual.py ../../../ejemplo/crear/manual.json -o salida
```
En [`ejemplo/`](ejemplo) hay dos artes con errores y una caja con su manual para probarlos.

## Contribuir
- **Un error en la normativa:** abre un issue con el enlace a la fuente oficial.
- **Un sector nuevo:** copia una carpeta de `skills/`, cambia el contenido, añádela a la tabla de `packaging-auditoria` y ejecuta `python3 empaquetar.py`.
- No subas artes de clientes ni datos de empresa.

## Licencia
[MIT](LICENSE). La tipografía de la página, Archivo, lleva la SIL OFL. Las dependencias tienen la suya; en particular, PyMuPDF es AGPL o comercial.
