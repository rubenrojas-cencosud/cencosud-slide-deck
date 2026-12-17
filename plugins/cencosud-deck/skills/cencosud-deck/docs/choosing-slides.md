# Elegir el tipo de slide

| el contenido es… | tipo |
| --- | --- |
| 2–5 ideas paralelas con explicación | `cards` (con foto: 1–3) |
| 4–10 features / ítems cortos | `icon-list` |
| pasos, próximos pasos, conclusiones ordenadas (2–5) | `numbered` |
| 1–8 métricas (+ gráfico / conclusión opcional) | `kpis` |
| una serie de datos con 1–4 lecturas | `chart` |
| narrativa / contexto | `text-photo` |
| una sola idea fuerte, objetivo, insight | `callout` |
| hitos en el tiempo (3–7) | `timeline` |
| iniciativas con fechas y estado | `roadmap` |
| registros comparables (riesgos, issues, OKRs) ≤ 12 filas | `table` |
| comparación A vs B | `two-column` |
| nada de lo anterior | ver `docs/new-slide-type.md` |

Fijas: `cover`, `agenda`, `chapter`, `closing`. Si la cantidad excede el máximo de la ficha, **divide** o usa el tipo de su `if_more`; nunca recortes contenido en silencio.

## Assets

- Íconos: `python scripts/find_asset.py <palabras es/en/pt>` → usa el id. Cada ícono representa el contenido de su tarjeta; no repetir ícono en un slide.
- Fotos: `find_asset.py --kind photo <categoría>` (apps, clientes, colaboradores, tiendas, mall, hub, ecommerce, equipos, tfm-*). No repetir foto en el deck. Fotos de una bandera: `find_asset.py --kind photo --brand tfm <palabras o categoría>` (categorías: stores, people, produce-floral, meat-seafood, bakery-deli-sweets, drinks, dishes, product, magazines, digital, brand-misc, cover). **Solo en decks de esa bandera** (el build falla si no). En decks de TFM usar fotos de TFM antes que las corporativas; `brand-misc`, `magazines` y `digital` solo si el contenido habla de eso.
- Unidades: `find_asset.py --kind unit <marca>`.

**Assets por defecto:** si la bandera del deck tiene `brand-assets`, buscar primero ahí (`find_asset.py --kind photo --brand <bandera>`) y caer a `assets/photos` solo si no hay match. Deck cross: agregar `cross_brands` al spec y buscar con `--brand` de la otra bandera.
