---
name: cencosud-deck
description: Arma presentaciones PowerPoint (.pptx) con el template corporativo Cencosud 2026 de forma determinística (sello por idioma, número+título, márgenes, paleta y assets fijos). Usar SIEMPRE que Rubén o el equipo pidan "armá la presentación", "hacé un deck", "pasalo a slides", "presentación para el comité", "status en slides", "deck para TFM", o al terminar una tarea cuyo resultado deba presentarse. También para "iterar la slide X", "agregar un tipo de slide al template" o "revisar el template de presentaciones". Soporta es / en / pt y banderas (TFM, Jumbo, Disco, Prezunic…).
---

# cencosud-deck — orquestador

El deck no se diseña: se **especifica** en un `.deck.json` y `scripts/build_deck.py` lo construye con el template maestro y las reglas. Este archivo solo dice qué leer y en qué orden; el detalle vive en la carpeta del skill.

## Mapa

| necesito… | leer / usar |
| --- | --- |
| el paso a paso completo | `docs/workflow.md` |
| elegir el tipo de cada slide y sus assets | `docs/choosing-slides.md` |
| reglas y límites de un tipo | `slides/<tipo>.md` (solo los que uses) |
| escribir el spec | `docs/spec-format.md`, `examples/*.json` |
| reglas fijas de marca | `docs/rules.md` |
| un tipo de slide que no existe | `docs/new-slide-type.md` |
| iterar una slide | `docs/iterate.md` |
| tokens, grilla, colores, textos fijos, banderas, ubicación del kit | `config/` (`tokens`, `grid`, `colors`, `i18n`, `brands`, `settings`) |
| empaquetar, kit, template nuevo | `docs/maintenance.md` |

## Orquestación

1. **Kit:** `python ${CLAUDE_SKILL_DIR}/scripts/deckkit/kit.py`. Si no lo encuentra, pide conectar la carpeta "Slide Deck" (contiene `cencosud-deck-kit/`). No sigas sin kit.
2. **Pedido → modo:**
   - armar un deck → `docs/workflow.md` pasos 2–9;
   - "iteremos la slide X" → `docs/iterate.md`;
   - contenido que no entra en ningún tipo → `docs/new-slide-type.md` (proponer, no agregar sin aprobación);
   - cambio de marca/tokens/template → `docs/maintenance.md`.
3. **Siempre:** construir, corregir el spec hasta que el lint pase, renderizar y revisar antes de entregar. Entregar .pptx + .deck.json.
4. **Nunca:** inventar colores o tipografías fuera de `config/tokens.json`, editar el .pptx a mano como entrega final, ni saltarse `docs/rules.md`.
