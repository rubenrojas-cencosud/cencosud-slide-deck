---
type: cards
source: Template Corporativo slides 6, 7, 10, 11
min_items: 1
max_items: 5
min_card_w: 150
if_more: "Más de 5 ideas: usa 'icon-list' (hasta 10)."
variants: [panel, band]
status: v1
---
# Tarjetas con ícono

**Usar cuando:** 2–5 ideas paralelas del mismo peso (pilares, beneficios, iniciativas), cada una con un título y una explicación.

**Contenido por item:** `icon` (id de assets/icons.json, relevante al contenido), `head` (máx. 2 líneas, ~40 caracteres), `body` (máx. ~220 caracteres con 3 tarjetas; ~140 con 4–5).

**Opciones:** `photo` (id de assets/photos; ocupa la columna derecha y deja espacio para 1–3 tarjetas), `note` (texto corto bajo la foto), `variant: band` (fondo panel + franja azul, tarjetas blancas; slide 11 del template).

**Capacidad:** sin foto 1–5 tarjetas; con foto 1–3 (con 4+ el ancho baja de 150pt y el lint falla).

**No:** tarjetas sin ícono; mezclar longitudes muy distintas; párrafos de más de 6 líneas.

```json
{"type": "cards", "title": "Pilares 2026", "items": [
  {"icon": "estrategia", "head": "Experiencia omnicanal", "body": "…"},
  {"icon": "datos", "head": "Decisiones con datos", "body": "…"},
  {"icon": "equipo", "head": "Equipos autónomos", "body": "…"}]}
```

## Iteraciones
- v1: generado desde átomos (panel radius-xl, disco 62pt blue-500, glifo blanco).
- v1.2 (2026-11-12): título de tarjeta (`head`) en bold.
