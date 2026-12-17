---
type: roadmap
source: Prisma slides 11, 12, 13, 14 (roadmaps y gantt)
min_items: 1
max_items: 8
if_more: "Más de 8 filas: divide por país o por equipo."
status: v1
---
# Roadmap / Gantt

**Usar cuando:** iniciativas en el tiempo con estado.

**Contenido:** `periods` (etiquetas: meses en el idioma del deck, Q1–Q4 o semanas), `rows` [{`label`, `color`?, `bars`: [{`start`, `end`, `label`, `status`}]}]. `start`/`end` en unidades de período (0 = inicio del primero; 2.5 = mitad del tercero). `today` opcional (misma unidad) dibuja la línea "Hoy". La leyenda de estados se arma sola con los estados usados.

**Reglas:** cada barra con estado (color + palabra en la leyenda); etiqueta de barra ≤ 18 caracteres o se avisa; máx. 3 barras por fila.

## Iteraciones
- v1.
