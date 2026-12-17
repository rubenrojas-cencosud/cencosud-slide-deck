# cencosud-slide-deck (plugin cencosud-deck)

Plugin de Claude (Cowork / Claude Code) para armar presentaciones PowerPoint con el template corporativo Cencosud 2026.
Incluye el skill `cencosud-deck` y el kit de assets (master, íconos, fotos, assets por bandera, fuentes Montserrat) en `plugins/cencosud-deck/kit/`.

## Instalación (equipo)

En Claude Code:

```
/plugin marketplace add rubenrojas-cencosud/cencosud-slide-deck
/plugin install cencosud-deck@cencosud-deck-marketplace
```

En Cowork: Plugins → Agregar marketplace → URL del repo → instalar `cencosud-deck`.
Si el repo es privado, hace falta tener acceso al repo (y `gh auth login` o credenciales de Git configuradas).

## Uso

Pedir en el chat: "armá la presentación", "hacé un deck para TFM", "pasalo a slides". El skill elige el tipo de slide, construye el deck, revisa lint y renderiza.

Requisitos: python-pptx, Pillow, cairosvg, PyYAML (el build avisa cuál falta). LibreOffice solo para previsualizar.

## Estructura

```
.claude-plugin/marketplace.json
plugins/cencosud-deck/
  .claude-plugin/plugin.json
  skills/cencosud-deck/   orquestador (SKILL.md), docs/, config/, slides/ (un .md por slide), scripts/
  kit/                    master.pptx, assets/, fonts/, kit.json
```

El skill encuentra el kit solo (`kit/` junto a `skills/`). Para forzar otra ruta: `CENCOSUD_DECK_KIT=/ruta/al/kit`.

## Actualizar

1. Editar el skill o el kit.
2. Subir `version` en `plugins/cencosud-deck/.claude-plugin/plugin.json` y en `kit/kit.json`; anotar en `skills/cencosud-deck/CHANGELOG.md`.
3. `git commit` + `git push`. El equipo recibe la actualización con `/plugin marketplace update`.

Reglas: assets de bandera por defecto de la propia bandera del deck (otra bandera: `cross_brands` en el spec); portadas de capítulo 3–7 exclusivas de su marca.
