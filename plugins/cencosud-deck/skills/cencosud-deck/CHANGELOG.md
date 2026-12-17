# Changelog — cencosud-deck

## v1.7.1 — 2026-12-17
- brand-assets: uso cross-bandera permitido. Por defecto assets de la bandera del deck; otra bandera con `cross_brands` en el spec (sin declarar: warning, ya no error). Capítulos 3–7 siguen exclusivos.

## v1.7.0 — 2026-12-17
- Kit: `assets/brand-assets/tfm/` con los 333 assets de TFM del DS (más 4 curados para portada), redimensionados a 1400px y clasificados en 12 categorías con `index.json` (categoría, aspecto, recorte, keywords). Antes `brand-photos/` con 4 fotos.
- `find_asset.py --kind photo --brand tfm …` busca en ese índice.
- Regla dura: assets de una bandera solo en decks de esa bandera (lint).

## v1.6.0 — 2026-11-19
- Portadas de capítulo con fotos de la librería de la bandera (`chapter_photos` en `brands.json`; TFM: floral, colaborador-produce, tienda-exterior). Variantes 1, 2 y 8.

## v1.5.1 — 2026-11-19
- Fix: íconos sobre azul Cencosud salían grises en PowerPoint (la clase de tema `MsftOfcThm_Text1_*` del SVG pisaba el relleno blanco). `_recolor` la elimina.
- Regla fija: glifos sobre blue-500/blue-600 siempre blancos (`tokens.icons`, aplicada en `icon_disc`; documentada en `docs/rules.md`).

## v1.5.0 — 2026-11-12
- Refactor: `SKILL.md` es solo orquestador; procesos en `docs/`, configuración en `config/` (ex `rules/` + `brands.json` + `settings.json`).
- Binarios (master, assets, fuentes) movidos a `cencosud-deck-kit/`, fuera del paquete (el .skill pasaba el límite de 32 MB). El skill ubica el kit por `kit.json`.

## v1.4.0 — 2026-11-12
- Portada: título crece hacia arriba (base fija), logos con margen al borde del panel.
- Nueva portada `compose`: estructura de la portada corporativa con 3 fotos de la bandera recortadas con máscaras orgánicas del template. TFM la usa por defecto (`cover_photos`).
- `assets/brand-photos/tfm/` (4 fotos del DS) y `assets/masks/` (5 formas).
- Fix: el master borraba la barra tricolor de la portada.

## v1.3.0 — 2026-11-12
- Bold robusto: pesos 600+ se escriben como Montserrat + negrita (antes "Montserrat SemiBold", que en Mac caía a Regular). Afectaba cifras de KPI y otros textos semibold.
- Título de la caja de conclusión en bold.
- Portadas de capítulo 3–7 bloqueadas por marca (Jumbo, Santa Isabel, Spid, Paris, Easy); `family` en brands.json; un deck de esa bandera abre con su portada propia.
- `examples/catalogo.json` → galería de todos los tipos y variantes.

## v1.2.0 — 2026-11-12
- Capítulos y agenda: el filete bajo el número queda alineado y con el mismo ancho que el número.
- Títulos de tarjetas, items de icon-list y destacado en bold.

## v1.1.0 — 2026-11-12
- Encabezado: número en bold y alineado con el título (misma y, alto y tamaño → misma línea base); número y título sin wrap.
- Portadas de capítulo: el número nunca se parte en dos líneas.
- Números de listas e insights en bold.
- Tablas: reglas duras de ancho (encabezado en 1 línea, palabras enteras, columnas cortas al contenido, párrafos como ajuste).

## v1.0.0 — 2026-11-12
- Template maestro desde 01-Template-Corporativo-Cencosud-2026: portadas (photo, simple), agenda, 11 capítulos, fondo de cierre. Sin slides de assets (los assets viven en `assets/` y en el DS).
- Logos de layouts eliminados: el sello/marca se coloca por idioma (es/en/pt) en cada slide.
- 16 tipos: cover, agenda, chapter, closing, cards, icon-list, numbered, kpis, chart, text-photo, callout, timeline, table, roadmap, two-column (propuesta), custom (sandbox).
- Variantes por cantidad en todos los tipos con items (min/max en la ficha).
- Lint: autofit determinístico con métricas Montserrat, cantidades, íconos, estados.
- Assets extraídos del template: 208 íconos SVG (general, negocio, círculo), 59 logos de unidades, 8 banderas, 6 sellos + 6 marcas, 73 fotos con forma orgánica, logo Prisma.
