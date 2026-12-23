---
name: packaging-otros
description: "Diseñar, auditar o corregir packaging y etiquetas de menaje, muebles, decoración, bricolaje, deporte, papelería, joyería, tabaco y vapeo, plantas, packs de regalo, cajas de suscripción y envíos de e-commerce. Normativa de la UE, España, Italia, Francia, Portugal y Alemania. Se usa junto con packaging-auditoria."
---

# Packaging: Otros productos de consumo y packs

**Antes de seguir, carga la skill `packaging-auditoria`.** Tiene los datos de la empresa, la normativa común (reciclaje por país, claims, tamaños mínimos), los scripts de medida y el formato del informe. Esta skill solo añade lo propio del sector. Si no está instalada, dilo, trabaja con lo que hay aquí y avisa de que faltan las medidas, los errores señalados y la normativa común.

- Si el producto encaja en varios sectores (un altavoz para niños, un pack de regalo), carga también las otras skills y aplica la regla más estricta.
- Datos revisados a 23-12-2026. **[V]** texto oficial · **[S]** fuente secundaria u organismo público · **[M]** sin verificar: se comprueba antes de presentarlo como obligación. Los apartados marcados en el título valen para todo su contenido, salvo que una línea diga otra cosa. Lo que no lleva marca se trata como [M].
- Antes del informe, busca si han cambiado las fechas próximas que se citan aquí.

Todo producto sin norma propia cumple al menos el **GPSR** (Reg. 2023/988) [M]: fabricante e importador con dirección y contacto electrónico, tipo o lote, y advertencias en la lengua del país. **CE solo si una norma lo exige**: ponerlo donde no toca es ilegal.

| Producto | Qué mirar [M] |
|---|---|
| **Menaje, tuppers, botellas** | Contacto con alimentos (copa y tenedor), temperatura, lavavajillas. Cerámica: declaración de plomo y cadmio |
| **Muebles y decoración** | GPSR, montaje, anclaje antivuelco, peso máximo. España: materiales y acabado. Francia: Triman e Info-tri de mueble |
| **Bombillas y lámparas** | Etiqueta energética impresa en el envase, lúmenes, vatios, casquillo. Más la skill `packaging-electronica` |
| **Bricolaje y herramientas** | Eléctricas: CE y manual. Reglamento de máquinas 2023/1230 desde 20-1-2027. Hojas: aviso de corte |
| **Construcción** | CE y declaración de prestaciones si hay norma armonizada |
| **Deporte y aire libre** | Peso máximo, montaje. Cascos y protecciones: EPI (la skill `packaging-salud`). Flotadores: juguete, EPI o EN 13138 según el uso |
| **Papelería y manualidades** | Colas, rotuladores y pinturas: CLP. Para niños: puede ser juguete |
| **Joyería y bisutería** | Contraste de metales preciosos, níquel, plomo y cadmio. «Chapado», no «oro» |
| **Relojes, gafas** | Reloj con pila: RAEE y pilas. Gafas de sol: EPI |
| **Tabaco, vapeo, nicotina** | Muy regulado: advertencias por superficie, textos literales, colores y mensajes prohibidos. Cambia por país. No diseñar sin asesor |
| **Plantas, semillas, abonos** | Pasaporte fitosanitario, variedad, lote. Abono: Reg. 2019/1009 |
| **Encendedores, petardos** | Norma propia de seguridad y edad |
| **Productos de adultos** | GPSR y materiales. Con motor: la skill `packaging-electronica`. Envase exterior discreto |
| **Bolsas de compra** | Marcado de espesor y reciclado según país |
| **Libros, música, papelería impresa** | Sin norma de etiquetado propia; el film y la caja sí son envase |
| **Imitaciones de alimentos** | Prohibido lo que un niño pueda confundir con comida y llevarse a la boca (Dir. 87/357) |

## Packs, regalos y cajas de suscripción
- Cada producto cumple **su** norma. El exterior muestra lo obligatorio de lo que no se ve: alérgenos, advertencias, edad, peligros, grado.
- Fecha del pack: la más próxima.
- Vela + chocolate + juguete = tres skills de sector.

## Comercio electrónico
- La caja de envío también es envase: material (Italia), reciclaje y espacio vacío (≤ 50 % desde 2030, PPWR 24(1) [V]).
- La ficha web muestra antes de comprar las advertencias, la edad, los alérgenos y los datos del responsable.

## Si el producto no aparece aquí
1. Decir que no hay skill para ese producto.
2. Buscar en EUR-Lex y en la autoridad nacional qué norma le toca.
3. Aplicar la normativa común y el GPSR, y marcar el resto como pendiente. No aprobar por analogía.

## Dónde comprobarlo
Textos oficiales, siempre en su versión consolidada:
- Seguridad general de los productos: https://eur-lex.europa.eu/eli/reg/2023/988/oj
- Imitaciones de alimentos: https://eur-lex.europa.eu/eli/dir/1987/357/oj
- Máquinas: https://eur-lex.europa.eu/eli/reg/2023/1230/oj
