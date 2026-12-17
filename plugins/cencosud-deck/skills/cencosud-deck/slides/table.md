---
type: table
source: Prisma slides 27 (riesgos), 28 (status operacional); Corporativo 24 (KPI/OKR)
min_items: 1
max_items: 12
if_more: "Más de 12 filas: divide en varias slides con el mismo título y '(1/2)'."
short_col_max: 150
status: v1
---
# Tabla

**Usar cuando:** registros comparables (riesgos, issues, owners, fechas, OKRs).

**Contenido:** `columns` (encabezados en el idioma del deck), `rows` (listas de strings), `status_columns` (índices de columnas cuyo valor es un estado: todo/in_progress/done/late/discovery → celda de color con la palabra), `header_color` (`blue-600` por defecto; `teal` para tablas operacionales).

**Reglas duras de ancho de columna** (las aplica el builder, no se negocian):
1. **Encabezados siempre en una línea.** Si un encabezado no entra ("Owner", "Criticidad"), se ensancha la columna; nunca se parte.
2. **Ninguna palabra se corta.** Una columna se adapta a su palabra más larga ("Cencosud", "Instacart").
3. **Columnas cortas** (todas sus celdas entran en una línea de ≤ 150pt: nombres, owners, fechas, criticidad, estado) se dimensionan a su celda más larga y no hacen wrap.
4. **Columnas de párrafo** (descripción, mitigación, detalle) son la variable de ajuste: reparten el ancho restante en proporción a su texto y pueden ir en varias líneas.
5. La tabla nunca supera el área de contenido (864pt). Si con las reglas 1–3 no entra, el lint falla: acortar encabezados, quitar columnas o dividir la tabla.

**Otras reglas:** primera columna en negrita; celdas ≤ 120 caracteres; filas alternas surface-alt.

## Iteraciones
- v1.
- v1.1 (2026-11-12): reglas duras de ancho — encabezado en una línea, palabras sin cortar, columnas cortas al ancho de su contenido, párrafos como variable de ajuste. Motivo: "Owner" se partía en dos filas en el deck de prueba.
