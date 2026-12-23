---
name: packaging-cosmetica
description: "Diseñar, auditar o corregir packaging y etiquetas de cremas, champús, maquillaje, perfumes, protectores solares, jabones, toallitas y desodorantes. Normativa de la UE, España, Italia, Francia, Portugal y Alemania. Se usa junto con packaging-auditoria."
---

# Packaging: Cosmética, perfumería e higiene

**Antes de seguir, carga la skill `packaging-auditoria`.** Tiene los datos de la empresa, la normativa común (reciclaje por país, claims, tamaños mínimos), los scripts de medida y el formato del informe. Esta skill solo añade lo propio del sector. Si no está instalada, dilo, trabaja con lo que hay aquí y avisa de que faltan las medidas, los errores señalados y la normativa común.

- Si el producto encaja en varios sectores (un altavoz para niños, un pack de regalo), carga también las otras skills y aplica la regla más estricta.
- Datos revisados a 23-12-2026. **[V]** texto oficial · **[S]** fuente secundaria u organismo público · **[M]** sin verificar: se comprueba antes de presentarlo como obligación. Los apartados marcados en el título valen para todo su contenido, salvo que una línea diga otra cosa. Lo que no lleva marca se trata como [M].
- Antes del informe, busca si han cambiado las fechas próximas que se citan aquí.

Reg. (CE) 1223/2009, art. 19, contrastado en el texto oficial [V] salvo indicación. Geles hidroalcohólicos y repelentes: suelen ser biocidas (la skill `packaging-hogar-quimicos`).

## 1. Datos obligatorios
| Dato | Dónde | Notas |
|---|---|---|
| Persona responsable: nombre y dirección UE | Recipiente y envase | Si hay varias direcciones, se destaca la del expediente. País de origen si es importado |
| Contenido nominal en g o ml | Recipiente y envase | Exentos: menos de 5 g o ml, muestras gratuitas y monodosis |
| Fecha de duración mínima | Recipiente y envase | Hasta 30 meses: reloj de arena o «Utilícese preferentemente antes del final de» |
| PAO (tarro abierto + «12 M») | Recipiente y envase | Si dura más de 30 meses y el dato es pertinente |
| Precauciones de uso | Recipiente y envase | Incluidas las de los anexos III a VI |
| Lote | Recipiente y envase | Solo en el envase si el producto es muy pequeño |
| Función | Recipiente y envase | Salvo que sea evidente |
| Ingredientes (INCI) | Basta el envase | Encabezado «Ingredients». De mayor a menor; por debajo del 1 %, en cualquier orden. «(nano)» o «[nano]» detrás del nombre; colorantes con «CI 00000». Gamas de maquillaje: «puede contener» o «+/-» |

- Las precauciones y los ingredientes que no caben van en un prospecto, etiqueta o banda, con el símbolo de la **mano sobre el libro**.
- Idioma del país: contenido, fecha, precauciones y función. El INCI no se traduce.
- **No vale poner los ingredientes solo en digital** [S].

## 2. Alérgenos de perfume (Reg. 2023/1545) [S]
- Más de 80 sustancias, antes 26. Se nombran por encima del 0,001 % sin aclarado y del 0,01 % con aclarado.
- Desde el **31-7-2026** no se puede introducir un cosmético que no cumpla. Lo ya introducido se vende hasta el **31-7-2028**.
- La lista INCI crece mucho: prever etiqueta multipágina o estuche.

## 3. Claims (Reg. 655/2013) [M]
- Legales, veraces, probados, honestos y sin denigrar.
- «No testado en animales»: solo si ni el fabricante ni sus proveedores han hecho ni encargado pruebas, ni han usado ingredientes probados por otros (art. 20.3) [V].
- «Sin parabenos» y similares: denigran ingredientes legales. Evitar.
- «Hipoalergénico», «dermatológicamente testado»: con estudio.
- Nada de curar ni tratar: eso es un medicamento.
- Protección solar: categoría (baja, media, alta, muy alta), SPF normalizado, logo UVA en círculo y advertencias.

## 4. Casos especiales
- **Toallitas:** pictograma de plástico obligatorio (la normativa común §5).
- **Aerosoles, perfumes y quitaesmaltes:** inflamables. Los cosméticos acabados quedan fuera del CLP, pero no de la norma de aerosoles.
- **Kits infantiles de maquillaje:** pueden ser juguete y cosmético a la vez.
- **Tamaños de viaje y muestras:** la mayoría de los datos siguen siendo obligatorios.

## Errores típicos
PAO y fecha a la vez sin motivo. INCI a 4 pt en gris sobre blanco. Función solo en inglés. Lote sin hueco. Estuche correcto y frasco sin datos. Estuche con doble fondo que aparenta más producto.

## Pedir
INCI final con alérgenos, contenido, estudio de estabilidad (PAO), expediente (PIF), notificación CPNP y pruebas de los claims.

## Dónde comprobarlo
Textos oficiales, siempre en su versión consolidada:
- Cosméticos: https://eur-lex.europa.eu/eli/reg/2009/1223/oj
- Alérgenos de perfume: https://eur-lex.europa.eu/eli/reg/2023/1545/oj
- Reivindicaciones: https://eur-lex.europa.eu/eli/reg/2013/655/oj
