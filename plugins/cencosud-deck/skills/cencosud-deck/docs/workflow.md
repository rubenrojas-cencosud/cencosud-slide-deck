# Flujo: de la tarea al .pptx

1. **Kit.** `python ${CLAUDE_SKILL_DIR}/scripts/deckkit/kit.py` debe imprimir una ruta. Si dice `NOT FOUND`, pide al usuario conectar la carpeta que contiene `cencosud-deck-kit/` (en Cowork: solicitar acceso a la carpeta "Slide Deck" de OneDrive) o exporta `CENCOSUD_DECK_KIT`. Sin kit no hay deck.
2. **Contexto.** `brand` (ver `config/brands.json`; sin pista → `default_brand` de `config/settings.json`; producto App WL → `prisma`) y `lang` (si no se dice, el de la bandera: TFM `en`, Brasil `pt`, resto `es`). Un deck = un idioma.
3. **Guion.** `cover` → `agenda` (si hay ≥ 2 capítulos) → por capítulo `chapter` + 1–5 slides de contenido → `closing`. Una idea por slide; títulos en sustantivos, cortos, sin punto.
4. **Tipos.** Elige el tipo de cada slide con `docs/choosing-slides.md`. Lee **solo** las fichas `slides/<tipo>.md` de los tipos que vas a usar.
5. **Assets.** Íconos y fotos con `scripts/find_asset.py` (ver `docs/choosing-slides.md` → Assets).
6. **Spec.** Escribe `<nombre>.deck.json` en la carpeta de trabajo con el formato de `docs/spec-format.md`. Es el archivo de iteración: se entrega junto al .pptx.
7. **Build.** `python ${CLAUDE_SKILL_DIR}/scripts/build_deck.py <spec> <out.pptx>`. Exit 2 = errores de lint: corrige el **spec** (acortar, dividir, cambiar tipo) y vuelve a construir. `--force` solo si el usuario lo acepta.
8. **Revisión visual.** `python ${CLAUDE_SKILL_DIR}/scripts/render.py <out.pptx> <dir>` → mira `contact-sheet.png` y, si dudas, slides sueltas. Checklist: nada se superpone, sin huecos grandes, íconos coherentes con el texto, sello del idioma correcto, numeración 1.1/1.2, ningún texto sobre foto.
9. **Entrega.** .pptx + .deck.json. Resume en 2–3 líneas: slides, warnings de autofit y cualquier **propuesta de tipo nuevo** (`docs/new-slide-type.md`).

Los cambios que pida el usuario se hacen en el `.deck.json` y se vuelve a construir; ediciones manuales en el .pptx se pierden al regenerar.
