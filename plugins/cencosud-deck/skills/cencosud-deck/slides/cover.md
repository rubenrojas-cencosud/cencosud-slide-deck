---
type: cover
source: Template Corporativo slides 1 (photo) y 2 (simple); compose = estructura de la slide 1 con fotos de la bandera
variants: [photo, simple, compose]
status: v1.4
---
# Portada

**Usar cuando:** primer slide de todo deck. Siempre uno, siempre primero.

**Variantes**
- `photo`: la portada corporativa con su collage fijo (comités, decks corporativos o de producto Prisma).
- `simple`: panel blanco con marca Cencosud (documentos internos, status rápidos).
- `compose`: misma estructura que `photo` (panel a la izquierda, 3 fotos a la derecha: grande arriba, chica arriba a la derecha, abajo a la derecha a sangre) pero con **fotos de la bandera o del proyecto**. Cada foto rectangular se recorta con una forma orgánica de la marca (máscaras sacadas de las propias fotos del template, `assets/masks/`). Es la variante por defecto cuando la bandera tiene `cover_photos` en `brands.json` (hoy: TFM).

**Contenido**
- `title`: sustantivos, sin punto final. **Crece hacia arriba**: la última línea queda siempre a la misma altura, así fecha y logos no se mueven. Hasta 5 líneas a 40pt (baja hasta 30pt si hace falta).
- `date`: fecha en el idioma del deck o subtítulo corto.
- `photos` (solo `compose`): 3 ids de foto en orden [grande, chica, abajo]. Sale de `assets/brand-assets/<bandera>/` o `assets/photos/`. Si no se pasa, usa `cover_photos` de la bandera. Elegir: 1 producto/ambiente, 1 persona, 1 tienda o fachada.

**Lo pone el sistema:** sello del idioma; logo de producto (Prisma) y/o logo de la unidad bajo la fecha, con margen fijo al borde del panel; barra tricolor.

**Reglas:** fotos por defecto de la propia bandera (otra bandera solo en decks cross, declarando `cross_brands` en el spec); nunca texto sobre las fotos; no más de dos logos; las fotos con forma orgánica ya recortada (`assets/photos`) se colocan tal cual, sin máscara, y no llenan el hueco: para `compose` preferir fotos rectangulares (`assets/brand-assets/`). Para sumar una bandera: copiar 3+ fotos a `assets/brand-assets/<bandera>/` y declararlas en `cover_photos`.

```json
{"type": "cover", "title": "Status The Fresh Market", "date": "November 2026"}
{"type": "cover", "variant": "compose", "title": "Roadmap TFM", "photos": ["tfm-produce", "tfm-colaborador-produce", "tfm-tienda-exterior"]}
```

## Iteraciones
- v1 (2026-11-12): clon de las slides 1–2 del corporativo; sello por idioma.
- v1.4 (2026-11-12): título ancla abajo y crece hacia arriba; logo Prisma/unidad con margen al borde inferior del panel (antes pegado). Nueva variante `compose` con fotos de bandera y máscaras orgánicas. Se recupera la barra tricolor de la portada (se borraba en el master).
