# Elegir la estructura

Los nombres son los tipos de `troquel.py`. Las medidas son de partida: el fabricante del envase da el troquel definitivo.

| Producto | Tipo | Material habitual | Código |
|---|---|---|---|
| Hasta 1 kg: cosmética, electrónica pequeña, farmacia, alimentos secos | `estuche` | Cartoncillo 300–400 g/m², grosor 0,4–0,6 mm | PAP 21 |
| 1 a 5 kg: pequeño electrodoméstico, menaje | `estuche` con grosor 1,5 | Microcanal (canal E) | PAP 20 |
| Más de 5 kg, envío, caja máster | `caja_envio` | Canal B 3 mm, BC 6–7 mm | PAP 20 |
| Regalo, joyería, móvil | dos `bandeja`: tapa y fondo | Cartoncillo o cartón forrado | PAP 21 |
| Packs, jabones, velas, textil | `faja` | Cartoncillo o kraft | PAP 21 |
| Botes, latas, botellas | `envolvente` | Papel PAP 22 o PP 5 | según material |
| Tapas, precintos | `redonda` | Igual | según material |
| Ropa, bolsos, regalo | `colgante` | Cartoncillo 300 g/m² o más | PAP 21 |
| Cables, bricolaje, accesorios en gancho | `blister` | Cartoncillo; mejor sin burbuja de plástico | PAP 21 |
| Café, snacks, pienso, recargas | `bolsa_pie` | Monomaterial PE o PP antes que multicapa | LDPE 4 / PP 5 |
| Ya hay troquel | `propio` | El del impresor | — |

Un plastificado o una barrera de aluminio puede cambiar el código a C/PAP 81 a 84. Se pregunta antes de poner PAP.

## Holguras
- Cartoncillo: producto + 1 a 2 mm por lado. Microcanal: + 2 a 3 mm. Con cuna o acolchado, se suma su grosor.
- Tapa y fondo: la tapa mide por dentro el exterior del fondo + 1 mm.
- Manual dentro: sumar su grosor al fondo.
- `estuche` con `"cierre":"alterno"`: gasta menos cartón, pero deja una lengüeta en el frontal. `trasero` deja el frontal limpio.
- Fondo automático o de encaje para más de 500 g: lo aporta el impresor y se carga como `propio`.

## Troquel del impresor (`propio`)
Se mide el PDF con `medir.py` (`packaging-auditoria`) y se escribe cada panel con `x, y, w, h` en mm desde la esquina superior izquierda del plano, y `rot` según cómo se lee. Se comprueba el giro en el 3D o doblando un papel antes de maquetar.

## Reducir
Se propone siempre que haya margen: menos aire, un solo material, sin ventana ni imán, manual más corto, caja que cuadre con la máster y el palé (800 × 1200 mm).
