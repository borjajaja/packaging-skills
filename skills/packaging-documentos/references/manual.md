# Cómo se escribe un manual

La norma de referencia es EN IEC/IEEE 82079-1 [M]. Es voluntaria, pero ayuda a demostrar que las instrucciones son claras.

## Orden
1. **Antes de empezar:** leer y guardar, para qué sirve y para qué no.
2. **Seguridad**, siempre delante del uso.
3. **Contenido y partes**, con un dibujo numerado.
4. **Montaje y primer uso.**
5. **Uso**, en pasos.
6. **Limpieza y mantenimiento.**
7. **Problemas y soluciones**, en tabla.
8. **Datos técnicos.**
9. **Declaración de conformidad**, si el producto la lleva dentro.
10. **Garantía y contacto.**
11. **Reciclaje**: producto, batería y envase.

La guía rápida lleva solo 1, un resumen de 2, 4 y 5, y dice dónde está el manual completo. No quita ningún aviso obligatorio.

## Avisos

| En el Markdown | Cuándo |
|---|---|
| `> [!PELIGRO]` | Si no se evita, **causa** muerte o lesión grave |
| `> [!ADVERTENCIA]` | **Puede causar** muerte o lesión grave |
| `> [!ATENCION]` | Puede causar lesión leve o daños |
| `> [!NOTA]` | Consejo, sin riesgo |

- Tres partes: **peligro, consecuencia, qué hacer.** «El vapor quema. No abras la tapa mientras hierve.»
- El aviso va justo antes del paso peligroso, además de en Seguridad.
- Pocos y reales. Veinte avisos evidentes esconden el importante.
- No sirven para tapar un defecto: un riesgo que se puede quitar con el diseño se quita.

## Redacción
- Una acción por paso, en orden y empezando por el verbo. Primero la condición: «Si parpadea, desconéctalo».
- El mismo nombre para cada pieza en todo el manual, en los dibujos y en la caja.
- Frases cortas, sin siglas sin explicar. Tuteo o usted según la marca, y siempre igual.
- Cifras con coma decimal y espacio antes de la unidad: 1,7 l; 230 V~; 5 °C.
- Alemán: «Sie». Francés: espacio antes de : ; ! ?. Italiano: infinitivo o «Lei», sin mezclar.

## Dibujos
Línea limpia, sin fondo, numerados. Un dibujo por acción, con la flecha del movimiento. Si no hay, se deja `![pie](nombre.svg)`: el script reserva el hueco y lo apunta como pendiente. No se usa una foto de otro producto parecido.

## Textos por producto
**Con radio (RED, anexo VII) [V].** La declaración simplificada lleva este texto, en la versión oficial de cada idioma:

> Por la presente, [fabricante] declara que el tipo de equipo radioeléctrico [modelo] es conforme con la Directiva 2014/53/UE. El texto completo de la declaración UE de conformidad está disponible en la dirección Internet siguiente: [web exacta]

Con una tabla de **bandas de frecuencia y potencia máxima** de cada una (sale del ensayo).

**Aparatos eléctricos:** tensión, toma de tierra, agua, cable dañado, ventilación, uso interior. Aviso de niños y personas con capacidades reducidas según EN 60335-1 [M]: el literal se copia de la norma.

**Batería de litio:** no abrir, golpear, mojar ni calentar. Cargador que se debe usar. Qué hacer si se hincha. Temperatura de uso y de carga.

**Pilas de botón:** «Mantener fuera del alcance de los niños. Si se tragan, pueden causar quemaduras internas graves en dos horas. Acude a urgencias.» Comprobar el literal de su norma [M].

**Bolsas de plástico:** aviso de asfixia si hay niños cerca.

**RAEE:** qué significa el contenedor tachado y dónde llevarlo. Se quitan antes las pilas y lámparas que salgan fácilmente.

## Legibilidad
Cuerpo de 8 pt o más (criterio, no ley). Para personas mayores o productos sanitarios, 9 a 12. Negro sobre blanco. Un idioma detrás de otro, no en columnas mezcladas, con pestaña lateral.
