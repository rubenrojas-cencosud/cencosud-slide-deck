---
type: numbered
source: Template Corporativo slide 17; Prisma slide 23 (próximos pasos)
min_items: 2
max_items: 5
if_more: "Más de 5 pasos: usa 'table' o divide."
max_item_h: 96
status: v1
---
# Lista numerada

**Usar cuando:** pasos, próximos pasos, conclusiones ordenadas, decisiones a tomar.

**Contenido por item:** string, o {`head`, `text`, `status`}. `head` sale en negrita al inicio. `status` agrega chip (todo, in_progress, done, late, discovery).

**Opciones:** `pill` (subtítulo en pestaña menta, p. ej. "Próximos pasos" desde i18n), `photo` (columna derecha).

**No:** más de ~200 caracteres por item; numerar a mano.

```json
{"type": "numbered", "title": "Próximos pasos", "pill": "Next steps", "photo": "colaboradores-03",
 "items": [{"head": "Wallet:", "text": "desarrollo de…", "status": "in_progress"}]}
```

## Iteraciones
- v1.
- v1.1 (2026-11-12): números de la lista en bold (list-num 700), sin wrap.
