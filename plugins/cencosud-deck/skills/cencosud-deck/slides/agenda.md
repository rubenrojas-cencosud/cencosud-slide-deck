---
type: agenda
source: Template Corporativo slide 3
min_items: 2
max_items: 6
if_more: "Más de 6 capítulos: agrupa capítulos o usa 'numbered'."
status: v1
---
# Agenda

**Usar cuando:** el deck tiene 2 o más capítulos. Va después de la portada.

**Contenido**
- `items`: un texto por capítulo, en el mismo orden y con el mismo nombre que los `chapter`. Máx. 3 palabras cada uno.
- `title`: opcional; por defecto "Agenda / Agenda / Pauta".

**Variantes por cantidad:** 2–4 items en una fila con gap 32pt; 5–6 items con gap 16pt (texto 16pt, baja hasta 12pt si no entra).

**No:** sub-ítems; números distintos a los capítulos.

```json
{"type": "agenda", "items": ["Roadmap regional", "Nuevos ingresos", "Status TFM", "Status Brasil"]}
```

## Iteraciones
- v1: fondo y forma del corporativo; items generados (2–6).
- v1.1 (2026-11-12): números sin wrap.
- v1.2 (2026-11-12): filete bajo cada número con el ancho del número, centrado.
