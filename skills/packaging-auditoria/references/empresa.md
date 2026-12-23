# Datos y reglas de la empresa

**Plantilla.** Sustituye cada `[RELLENAR]` por los datos reales de tu empresa. No subas este archivo relleno a un repositorio público.

## Empresa
- **Razón social:** [RELLENAR]
- **NIF:** [RELLENAR]
- **Email de contacto para el envase:** [RELLENAR]
- **Dirección postal:** [RELLENAR]
- **Bloque de fabricante o importador** (texto exacto en envases y manuales; el país se adapta a cada idioma):

      [RELLENAR razón social]
      [RELLENAR calle y número]
      [RELLENAR código postal, ciudad, provincia (país)]
      [RELLENAR email]

  En el preflight se pasan siempre como `--requerido` la calle y el email.
- **Declaraciones de conformidad:** las firma [RELLENAR cargo].

## Marcas

| Marca | Relación | Notas de diseño |
|---|---|---|
| [RELLENAR] | Propia o de un tercero | Tipografía, logo, quién figura como fabricante y como importador |

## Identidad visual
Si tienes manual de marca, súbelo al proyecto y pon aquí solo el nombre del archivo: manda el manual.
- **Manual de marca:** [RELLENAR nombre del archivo, o «no hay»]
- **Packagings de referencia:** [RELLENAR nombres de los archivos, y qué hay que copiar de cada uno]
- **Colores:** [RELLENAR Pantone y CMYK]
- **Tipografías:** [RELLENAR]
- **Tono e idiomas del envase:** [RELLENAR]

## Reglas fijas
Borra o cambia las que no uses.
1. **Modelo del fabricante.** No aparece en ningún sitio (caja, manual, etiqueta, láser), solo el P/N de la marca. En el preflight se pasa como `--prohibido`.
2. **Archivos editables.** Los entregables tienen que poder editarse en Illustrator (`tecnico.md`).
3. **Marcado en el producto.** Se comprueba siempre en el producto, no solo en la caja. Si falta algo de esto, es CRÍTICO:
   - nombre y dirección de contacto del fabricante y del importador;
   - tipo, lote o serie;
   - CE;
   - contenedor tachado.
