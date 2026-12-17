# Iterar una slide (de a una)

1. Lee `slides/<tipo>.md`. Toma sus slides de `examples/catalogo.json` (o arma un spec con 2–3 cantidades, p. ej. 2, 3 y 5 items) y constrúyelo con `--only` si hace falta; renderiza.
2. Cambia **primero la ficha** (límites del frontmatter, reglas del cuerpo). Toca `config/*.json` si el cambio es de token/grilla, y `scripts/deckkit/layouts.py` solo si es geometría o estilo propio del tipo.
3. Re-renderiza, muestra antes/después, agrega una línea en "## Iteraciones" de la ficha (fecha, qué, por qué) y en `CHANGELOG.md`.
4. Regenera `examples/` en la carpeta del proyecto y re-empaqueta (`docs/maintenance.md`).
