# Criterios técnicos de arte final (preflight)

Son criterios de imprenta, no obligaciones legales. Los valores por defecto de `scripts/preflight.py` se pueden cambiar si la imprenta pide otros.
En el informe, sus fallos se clasifican como IMPORTANTE o MEJORA, nunca como CRÍTICO, salvo que impidan imprimir.

| Aspecto | Criterio por defecto | Cómo se comprueba |
|---|---|---|
| Sangrado | 3 mm por lado (TrimBox/BleedBox definidas) | preflight |
| Margen de seguridad | 3 mm hacia dentro del troquel o el corte | `sangrado.py --comprobar` |
| Imágenes | ≥ 300 ppi efectivos, en CMYK | preflight |
| Vectores | CMYK o tintas planas; nada en RGB | preflight (`vectores_por_modo`) |
| Fuentes | Incrustadas, o texto trazado. Nunca Type3 en texto legal | preflight |
| Cuerpo de texto | ≥ 6 pt (texto legal y advertencias) | preflight; si el texto está trazado, `medir.py --texto` o `--region` |
| Troquel | Tinta plana con nombre propio (p. ej. "Troquel"), en sobreimpresión y no imprimible | preflight (`espacios_definidos`, `sobreimpresion`) |
| Negro de texto pequeño | 100 K, sin negro enriquecido | revisión visual del render |
| Códigos de barras | Ver `etiquetas.md` §2 | `codigos.py verificar` |

## Entregables editables (regla de la casa)
Todo PDF o SVG que se entregue tiene que poder editarse en Illustrator:
- **Texto vivo**, un objeto por párrafo. Nunca un objeto por letra o por palabra.
- **Códigos y QR** en vector, con un rectángulo por barra o por fila de módulos.
- **El original no se toca.** Los cambios se entregan en un archivo nuevo `_corregido` o como piezas sueltas listas para colocar.

## Ver siempre el arte
Además de los scripts, hay que renderizar cada página y mirarla antes de concluir:

    python3 -c "import pymupdf; [p.get_pixmap(dpi=150).save(f'pag{i+1}.png') for i,p in enumerate(pymupdf.open('ARTE.pdf'))]"

Los scripts no detectan solapes visuales, textos cortados ni símbolos deformados.
