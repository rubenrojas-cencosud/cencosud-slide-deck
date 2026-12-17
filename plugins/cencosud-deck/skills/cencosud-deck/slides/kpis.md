---
type: kpis
source: Template Corporativo slide 12; Prisma slides 16, 20
min_items: 1
max_items: 8
if_more: "Más de 8 KPIs: usa 'table'."
status: v1
---
# KPIs

**Usar cuando:** 1–8 métricas clave, opcionalmente con un gráfico y una conclusión.

**Contenido por item:** `value` (entero → se formatea según idioma; porcentajes, monedas y decimales pásalos como string ya formateado: "4,6%", "$ 38.200"), `label` (1 línea), `delta` (p. ej. "+197% vs Abr"; obligatorio por regla de DS: cada KPI con variación), `icon` opcional, `color` opcional (rotación por defecto: slate, azul, teal, menta, navy, violeta).

**Opciones:** `lead` (frase de contexto, 1 línea), `chart` (mismo formato que 'chart'; ocupa la derecha y deja 2–3 columnas de tiles), `conclusion` {head, body, icon} (caja azul bajo los tiles).

**No:** cifras sin variación; más de 5 colores; decimales inconsistentes.

```json
{"type": "kpis", "title": "Métricas", "items": [{"value": 11111, "label": "Sesiones", "delta": "+197% vs Abr", "icon": "datos"}],
 "chart": {"type": "donut", "categories": ["iOS", "Android"], "series": [{"name": "Share", "values": [0.42, 0.58]}]}}
```

## Iteraciones
- v1.
- v1.3 (2026-11-12): cifras en bold real (Montserrat + negrita) y título de conclusión en bold.
