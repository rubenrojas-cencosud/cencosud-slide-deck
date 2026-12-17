---
type: icon-list
source: Template Corporativo slide 8
min_items: 2
max_items: 10
one_col_max: 4
if_more: "Más de 10 items: divide en dos slides."
status: v1
---
# Lista de íconos

**Usar cuando:** 4–10 features, capacidades o ítems cortos que se leen de un vistazo.

**Contenido por item:** `icon`, `head` (máx. 1 línea si hay `body`, 2 si no), `body` opcional (1–2 líneas, 11pt).

**Opciones:** `intro` {head, body} y `photo` → columna izquierda de 220pt (como el template).

**Variantes por cantidad:** 2–4 en una columna; 5–10 en dos columnas.

```json
{"type": "icon-list", "title": "Marketing features", "items": [
  {"icon": "notificacion", "head": "Push notifications"}, {"icon": "link", "head": "Deep linking"}]}
```

## Iteraciones
- v1.
- v1.2 (2026-11-12): título del item en bold.
