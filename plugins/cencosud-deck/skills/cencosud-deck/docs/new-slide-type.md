# Cuando ningún tipo sirve: proponer uno nuevo

1. Intenta reformular el contenido para un tipo existente.
2. Si no: prototipa con `type: "custom"` (átomos `text`, `panel`, `icon`, `photo`, `chip`, `chart`, `kpi`, cada uno con `box` en pt dentro de x 48–912, y 86–490; ver `slides/custom.md`), solo con tokens y pares de `config/colors.json`.
3. Entrega y di: "Propuesta de tipo nuevo `<nombre>` para <forma de dato>. Si la aprobás, la agrego." **No** lo agregues sin aprobación.
4. Aprobada: `slides/<nombre>.md` (frontmatter con límites + reglas + ejemplo + "## Iteraciones"), función en `scripts/deckkit/layouts.py` registrada en `REGISTRY` (y en `INTERIOR` si lleva encabezado), slide de ejemplo en `examples/catalogo.json`, línea en `CHANGELOG.md`. Re-empaqueta (`docs/maintenance.md`).
