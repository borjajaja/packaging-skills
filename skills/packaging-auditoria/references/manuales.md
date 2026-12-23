# Auditar un manual

Para crearlo, la skill `packaging-documentos`: ahí está qué documentos lleva cada tipo de producto.

Lo que coincide con el envase (fabricante, importador, CE, RAEE, idioma…) está en `normativa.md` y en la skill del sector. Aquí solo va lo propio del manual.

## 1. Contenido obligatorio

Las filas de radio, RAEE, pilas y cargador son solo para electrónica.

| Requisito | Norma | Detalle |
|---|---|---|
| Instrucciones e información de seguridad | GPSR art. 9.7 | En el idioma de cada país de venta (ES RD 1468/1988, IT Codice del Consumo, FR, PT). |
| Equipos radio | RED art. 10.8 | Bandas de frecuencia y potencia máxima de radiofrecuencia transmitida. |
| Declaración UE simplificada | RED art. 10.9 y anexo VII | Texto exacto, ver §2. |
| Restricciones de uso por país | RED art. 10.10 | Si existen. |
| RAEE | — | Contenedor tachado (si no va en el producto) + información al usuario sobre la recogida separada. |
| Pilas y baterías | Reg. 2023/1542 | Contenedor tachado e información de recogida. Si el usuario puede extraer la batería: instrucciones para hacerlo con seguridad. |
| Cargador común | — | Potencia mín–máx en W y si es compatible con USB PD, coherente con el envase. |
| Identificación | — | Marca + P/N interno. Nunca el modelo del fabricante (`empresa.md`). |

## 2. Texto de la declaración simplificada (RED, anexo VII)

> **ES:** Por la presente, [razón social] declara que el tipo de equipo radioeléctrico [P/N] es conforme con la Directiva 2014/53/UE. El texto completo de la declaración UE de conformidad está disponible en la dirección Internet siguiente: [URL]

Para IT, FR y PT se usa la versión oficial del anexo VII en cada idioma. Esas versiones se consultan; no se traducen a mano.

## 3. Formato de entrega
- **Manual maquetado** (librillo impreso): PDF con texto vivo, auditado con `preflight.py` igual que un envase. Cuerpo ≥ 6 pt.
- Si piden un .docx explícitamente: skill `docx`.
