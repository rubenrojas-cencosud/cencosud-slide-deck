---
type: chapter
source: Template Corporativo slides 4, 15, 26–34 (11 colores con foto)
variants: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
default_sequence: [1, 2, 8, 9, 11, 10]
photo_variants: [1, 2, 8]
brand_variants: {3: jumbo, 4: santa-isabel, 5: spid, 6: paris, 7: easy}
status: v1
---
# Portada de capítulo

**Usar cuando:** abre cada sección del deck. Numera automáticamente (01, 02…) y reinicia la numeración interior (1.1, 1.2 → 2.1…).

**Contenido**
- `title`: nombre del capítulo, máx. 3 líneas a 44pt (~40 caracteres).
- `variant`: opcional (1–11). Secuencia por defecto neutra: 1, 2, 8, 9, 11, 10 (azul, menta, naranja, celeste, gris, azul).
- **Variantes exclusivas de marca (regla dura):** 3 = Jumbo (verde), 4 = Santa Isabel (rojo), 5 = Spid (rosa), 6 = Paris (azul), 7 = Easy (rojo). Traen personajes y assets de esa marca: **solo** se usan en decks de esa bandera (`brand` jumbo-*, santa-isabel-cl, spid-*, paris-cl, easy-*). En cualquier otro deck (TFM, Prisma, corporativo, otras banderas) el build falla si se piden. En un deck de esa bandera, el primer capítulo usa su portada propia y luego sigue la secuencia neutra.

**Foto de bandera:** si la bandera declara `chapter_photos` en `brands.json` (hoy TFM), el capítulo n toma la n-ésima foto de `assets/brand-assets/<bandera>/` en lugar de la foto corporativa (también se puede forzar con `photo`). Solo en las variantes 1, 2 y 8 (`photo_variants`); en otras se avisa y queda la foto corporativa.

**No:** dos capítulos contiguos del mismo color; texto de cuerpo; cambiar la foto.

```json
{"type": "chapter", "title": "Status The Fresh Market", "variant": 8}
```

## Iteraciones
- v1: clon del template; sello blanco por idioma.
- v1.1 (2026-11-12): el número del capítulo nunca hace wrap (caja ensanchada a 260pt). Motivo: "01" salía en dos líneas en PowerPoint.
- v1.2 (2026-11-12): el filete bajo el número arranca donde arranca el número y mide lo mismo que el número (medido con Montserrat bold).
- v1.3 (2026-11-12): variantes 3–7 bloqueadas por marca (Jumbo, Santa Isabel, Spid, Paris, Easy). Corrige v1, que atribuía la 3 a Santa Isabel.
- v1.4 (2026-11-19): `chapter_photos` por bandera: la portada de capítulo usa fotos de la librería de la bandera (TFM) en las variantes 1, 2 y 8.
