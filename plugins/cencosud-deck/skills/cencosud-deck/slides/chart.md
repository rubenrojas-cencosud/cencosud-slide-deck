---
type: chart
source: Template Corporativo slide 9; Prisma slides 17, 29, 30, 32
max_insights: 4
chart_types: [column, bar, line, donut, pie, stacked]
status: v1
---
# Gráfico

**Usar cuando:** una serie de datos es el mensaje. Gráfico nativo de PowerPoint (editable), con la paleta del DS en orden (`tokens.chart_series`).

**Contenido:** `chart` {type, categories, series:[{name, values, color?}], format? ("0%", "#,##0"), labels? (true), title?}; `insights` opcional (1–4 frases a la derecha, numeradas); `source` opcional (nota al pie).

**Reglas:** máx. 5 series; categorías ≤ 12 en column/line; donut ≤ 6 porciones; mes en el idioma del deck (i18n.months).

```json
{"type": "chart", "title": "Peso de los 5 problemas", "chart": {"type": "line", "categories": ["Ene","Feb","Mar"],
 "series": [{"name": "Lentitud", "values": [0.32, 0.30, 0.28]}], "format": "0%"},
 "insights": ["Lentitud lidera (~32%)…"], "source": "Fuente: App Store + Google Play"}
```

## Iteraciones
- v1.
