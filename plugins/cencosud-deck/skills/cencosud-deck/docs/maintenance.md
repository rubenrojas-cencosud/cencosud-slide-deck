# Mantenimiento

**Dos carpetas** en `OneDrive/…/01_Plugins y procesos/Slide Deck/`:

| carpeta | qué | se empaqueta |
| --- | --- | --- |
| `cencosud-deck/` | el skill: `SKILL.md` (orquestador), `docs/`, `config/`, `slides/`, `scripts/`, `examples/` (solo .json) | **sí** → `cencosud-deck.skill` (< 1 MB) |
| `cencosud-deck-kit/` | librería binaria: `master/master.pptx`, `assets/` (íconos + `icons.json`, fotos, brand-assets (por bandera, con index.json), masks, sellos, logos, unidades, banderas), `fonts/` | no (≈ 100 MB; el límite de subida de skills es 32 MB) |

- El skill encuentra el kit por `kit.json` (`scripts/deckkit/kit.py`; rutas en `config/settings.json`). En Cowork la carpeta "Slide Deck" tiene que estar conectada.
- **Re-empaquetar** (zip en /tmp y copiar; OneDrive no deja reescribir el zip en el lugar):
  `cd "Slide Deck" && zip -qr /tmp/cencosud-deck.skill cencosud-deck -x "*__pycache__*" && cp /tmp/cencosud-deck.skill .` y reinstalar con "Save skill".
- **Template corporativo nuevo:** `python scripts/build_master.py <nuevo.pptx> <kit>/master/master.pptx` y revisar `cover`, `agenda`, `chapter`, `closing`.
- **Assets nuevos:** al kit. Íconos → `assets/icons/` + entrada en `assets/icons.json` (id, file, label, keywords). Assets de bandera → `assets/brand-assets/<bandera>/<categoría>/` + entrada en su `index.json` + `"assets": "<bandera>"` y `cover_photos` en `config/brands.json`.
- **DS** (claude.ai "App White Label") es la referencia de marca; `config/tokens.json` copia sus valores. Si cambia un token, actualizar y anotar en `CHANGELOG.md`.
- Requisitos: python-pptx, Pillow, cairosvg, PyYAML (el build avisa cuál falta); LibreOffice solo para `render.py`.
