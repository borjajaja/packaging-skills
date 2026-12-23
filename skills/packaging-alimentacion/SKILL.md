---
name: packaging-alimentacion
description: "Diseñar, auditar o corregir packaging y etiquetas de snacks, conservas, dulces, miel, aceite, café, congelados, platos preparados, bio, sin gluten, vitaminas y suplementos, y envases en contacto con alimentos. Normativa de la UE, España, Italia, Francia, Portugal y Alemania. Se usa junto con packaging-auditoria."
---

# Packaging: Alimentación y complementos alimenticios

**Antes de seguir, carga la skill `packaging-auditoria`.** Tiene los datos de la empresa, la normativa común (reciclaje por país, claims, tamaños mínimos), los scripts de medida y el formato del informe. Esta skill solo añade lo propio del sector. Si no está instalada, dilo, trabaja con lo que hay aquí y avisa de que faltan las medidas, los errores señalados y la normativa común.

- Si el producto encaja en varios sectores (un altavoz para niños, un pack de regalo), carga también las otras skills y aplica la regla más estricta.
- Datos revisados a 23-12-2026. **[V]** texto oficial · **[S]** fuente secundaria u organismo público · **[M]** sin verificar: se comprueba antes de presentarlo como obligación. Los apartados marcados en el título valen para todo su contenido, salvo que una línea diga otra cosa. Lo que no lleva marca se trata como [M].
- Antes del informe, busca si han cambiado las fechas próximas que se citan aquí.

Bebidas alcohólicas y refrescos: además, la skill `packaging-bebidas`. Alimento para animales: la skill `packaging-mascotas`.

## 1. Datos obligatorios (Reg. 1169/2011, art. 9) [V]
1. Denominación del alimento (la legal, no la marca).
2. Lista de ingredientes, de mayor a menor peso.
3. **Alérgenos destacados** en la lista: negrita, fondo u otro estilo. Son 14 grupos (anexo II).
4. Cantidad de los ingredientes que se destacan en el nombre o en la foto (QUID).
5. Cantidad neta.
6. Fecha: «Consumir preferentemente antes del…» o «Fecha de caducidad».
7. Conservación y uso.
8. Nombre y dirección del operador de la UE o importador.
9. Origen, cuando la norma lo exige o su falta engaña.
10. Modo de empleo, si hace falta.
11. Grado alcohólico por encima del 1,2 %.
12. Información nutricional por 100 g o 100 ml, en este orden: energía (kJ/kcal), grasas, saturadas, hidratos, azúcares, proteínas, sal.

Aparte: lote (Dir. 2011/91) [M] y marca sanitaria ovalada en productos de origen animal (Reg. 853/2004) [M].

## 2. Colocación y tamaño [V]
- Altura de la x ≥ 1,2 mm, o 0,9 mm si la cara mayor mide menos de 80 cm². Se mide con `altura_x.py` (skill base).
- **Mismo campo visual:** denominación, cantidad neta y grado alcohólico.
- Cara mayor de menos de 10 cm²: en el envase bastan denominación, alérgenos, cantidad neta y fecha. El resto, por otro medio.
- Cara mayor de menos de 25 cm²: exento de información nutricional [M].
- Nada puede tapar ni interrumpir los datos obligatorios.

## 3. Menciones según el producto [M salvo indicación]
- «Con edulcorante(s)» junto a la denominación. «Contiene una fuente de fenilalanina» con aspartamo.
- «Envasado en atmósfera protectora».
- Colorantes azoicos: «puede tener efectos negativos sobre la actividad y la atención de los niños».
- Cafeína por encima de 150 mg/l: «Contenido elevado de cafeína…» y la cantidad.
- **Miel** [S]: desde el 14-6-2026, las mezclas indican cada país de origen con su porcentaje, en el campo visual principal. Ya no vale «mezcla de mieles UE y no UE».
- **Zumos, confituras y leche deshidratada** [S]: categorías y contenidos nuevos desde el 14-6-2026 (Dir. 2024/1438).
- **Alternativas vegetales** [S]: 31 términos cárnicos («pollo», «bacon», «steak»…) reservados a la carne desde el 19-8-2029 (Reg. 2026/1739). «Burger» y «salchicha» no están en la lista, pero hay enmiendas para añadirlas. Los términos lácteos («leche», «queso») ya están reservados.
- Aceite de oliva, huevos, carne, pescado, fruta, chocolate y arroz tienen norma propia: se busca antes de diseñar.
- Ingrediente principal de otro origen que el que sugiere el envase (bandera, mapa): hay que decirlo (Reg. 2018/775).

## 4. Claims y sellos [M]
- Nutricionales y de salud: solo los autorizados y con su texto (Reg. 1924/2006). «Detox», «refuerza tus defensas» o «superalimento» sin claim autorizado: fuera.
- «Sin gluten»: ≤ 20 mg/kg (Reg. 828/2014).
- Ecológico (Reg. 2018/848) [V]: logo de la UE ≥ 13,5 × 9 mm, con código del organismo y «Agricultura UE / no UE» en el mismo campo visual. Requiere certificación.
- DOP, IGP y ETG: solo productos inscritos.
- Nutri-Score: voluntario y con registro previo.
- «Natural», «casero», «artesano»: comprobar la norma nacional.
- La foto no puede sugerir ingredientes que no están.

## 5. Envase en contacto con alimentos
- «Para contacto con alimentos» o símbolo de la copa y el tenedor en envases y menaje **vendidos vacíos**, salvo que sea evidente (Reg. 1935/2004 art. 15) [M].
- Bisfenol A prohibido: la transición general acabó el 20-7-2026. Prórroga hasta enero de 2028 en envases para conservas de fruta, verdura y pescado (Reg. 2024/3190) [S].
- PFAS limitados en envases alimentarios desde el 12-8-2026 (PPWR 5(5)) [V].
- Tintas en la cara externa y sin migración: declaración de conformidad del proveedor.
- Compostable: solo con certificado EN 13432.

## 6. Complementos alimenticios (Dir. 2002/46) [M salvo indicación]
- Denominación «Complemento alimenticio» [S].
- Categoría de nutrientes, dosis diaria y cantidades por dosis, con % de VRN.
- «No superar la dosis diaria expresamente recomendada.»
- «Los complementos alimenticios no deben utilizarse como sustitutos de una dieta variada y equilibrada.»
- «Mantener fuera del alcance de los niños más pequeños.»
- Nada de curar, tratar o prevenir enfermedades. Notificación previa en muchos países.

## 7. Errores típicos
- Alérgenos sin destacar, o destacados solo en un idioma.
- Texto a 5 pt en gris claro. Fecha y lote sin hueco reservado, o sobre un pliegue.
- Cantidad neta en otra cara que la denominación.
- Tabla nutricional en orden de Estados Unidos o solo por ración.
- Hueco de termosellado o del código impreso encima de datos obligatorios.

## 8. Pedir
Ficha técnica firmada (ingredientes, alérgenos, nutricional), registro sanitario, certificados de los sellos, declaración del material, medidas reales y zona de fechado.

## Dónde comprobarlo
Textos oficiales, siempre en su versión consolidada:
- Información alimentaria: https://eur-lex.europa.eu/eli/reg/2011/1169/oj
- Directivas del desayuno: https://eur-lex.europa.eu/eli/dir/2024/1438/oj
- Nombres cárnicos: https://eur-lex.europa.eu/eli/reg/2026/1739/oj
- Bisfenol A: https://eur-lex.europa.eu/eli/reg/2024/3190/oj
- Contacto con alimentos: https://eur-lex.europa.eu/eli/reg/2004/1935/oj
- Ecológico: https://eur-lex.europa.eu/eli/reg/2018/848/oj
- Complementos: https://eur-lex.europa.eu/eli/dir/2002/46/oj
