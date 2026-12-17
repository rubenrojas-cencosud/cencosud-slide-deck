# Reglas fijas (no negociables)

- Encabezado interior: número `capítulo.slide` en bold blue-600, filete y título 25pt en la misma línea base; **marca del idioma** arriba a la derecha (la pone el sistema). Portada y cierre: sello completo con lema del idioma.
- Paleta y tipografía solo de `config/tokens.json` (Montserrat). Bold = Montserrat con negrita (no la familia "Montserrat SemiBold").
- Variación por bandera = idioma, logo de unidad, bandera de país, fotos y portada. **Nunca color.**
- Portadas de capítulo 3–7 exclusivas de marca (3 Jumbo, 4 Santa Isabel, 5 Spid, 6 Paris, 7 Easy): solo en decks de esa bandera.
- Estados siempre con palabra (`config/i18n.json`): todo, in_progress, done, late, discovery.
- Cada KPI con variación vs período anterior. Máx. 5 series por gráfico.
- Tablas: encabezados en 1 línea, palabras sin cortar, columnas cortas al contenido, párrafos como ajuste.
- No texto sobre fotos; no recolorear logos; no dos capítulos contiguos del mismo color.
- Números: es/pt `11.111,5` · en `11,111.5`; meses de `config/i18n.json`.
- Pares texto/fondo: `config/colors.json`.
- Íconos sobre el azul Cencosud (blue-500 / blue-600): siempre blancos. Lo fuerza `icon_disc` según `tokens.icons`; el recolor quita la clase de tema de Office (`MsftOfcThm_Text1_*`), que en PowerPoint pintaba el glifo de gris aunque el SVG fuera blanco.

- Assets de bandera (`assets/brand-assets/<bandera>/`): por defecto se usan los de la bandera del deck (`brand`). Un deck cross puede usar los de otra bandera declarando `"cross_brands": ["tfm"]` en el spec; sin declararlo el build avisa (warning) pero no falla. Las portadas de capítulo 3–7 siguen siendo exclusivas de su marca.
