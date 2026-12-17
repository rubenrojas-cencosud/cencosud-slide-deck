# Formato del spec (`<nombre>.deck.json`)

```json
{
  "lang": "es | en | pt",            // opcional: por defecto el de la bandera
  "brand": "<id de config/brands.json>",
  "slides": [
    {"id": "estable-y-corto", "type": "<tipo>", "title": "…", "notes": "notas del orador (opcional)", "...": "campos del tipo"}
  ]
}
```

Campos comunes de slides interiores: `title` (obligatorio, 1 línea), `subtitle` (caption bajo el título), `number` (forzar numeración), `flag` (bandera de país en el encabezado). Campos propios: ver la ficha `slides/<tipo>.md` de cada tipo. Ejemplos completos: `examples/*.json` (`catalogo.json` trae todos los tipos y variantes).

Construir solo algunas slides: `build_deck.py spec.json out.pptx --only id1,id2` (respeta la numeración del deck completo).
