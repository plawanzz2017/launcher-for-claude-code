---
name: geospatial-visualization
group: gis-mapping-geospatial
description: "Design and export maps (choropleth, proportional symbols, heatmaps, web maps) with correct projection, classification, legend and attribution. Use when spatial results must be presented clearly."
keywords_th: ["ทำแผนที่", "แผนที่สี", "choropleth", "แผนที่ความร้อน", "ใส่ legend", "แผนที่เว็บ", "ส่งออกแผนที่", "สัญลักษณ์แผนที่"]
keywords_en: ["choropleth", "heatmap", "folium", "leaflet", "QGIS layout", "classification", "cartography", "web map"]
related: ["map-generation", "data-visualization", "chart-generator", "dashboard-builder"]
---
# geospatial-visualization

## When to use
- Turn a joined polygon layer into a choropleth for a report or slide.
- Publish an interactive web map (Leaflet or MapLibre) with popups and layer toggles.
- Produce a print-ready map with scale bar, north arrow and legend at a fixed paper size.

## When NOT to use
- Non-spatial charts and dashboards: use `data-visualization`.
- Creating the base map data itself from raw sources: use `map-generation`.

## Procedure
1. Confirm the message of the map and its audience; choose the map type to match the data (rates for choropleth, counts for proportional symbols, point density for heatmap).
2. Normalise the variable (per capita, per km2) before choropleth shading; never shade raw counts across unequal areas.
3. Choose the display CRS: Web Mercator (EPSG:3857) for web tiles, an equal-area or local projected CRS for print area comparisons. State it.
4. Pick the classification (quantile, natural breaks, equal interval, manual) and 4 to 7 classes; check the histogram and outliers.
5. Use a colour-blind-safe ColorBrewer palette, sequential for ordered data and diverging only around a meaningful midpoint.
6. Add title, legend with units, scale bar, north arrow where relevant, data source, date and basemap attribution.
7. Export at the target size and resolution (for example 300 dpi for print, or a self-contained HTML for web) and keep the style file.

## Output
Map file (PNG, PDF or HTML) plus the style or script that regenerates it and a caption stating CRS, data source and classification method.

## Verify
- Legend breaks and colours match the data values on a spot check of three features.
- Features are not distorted or misplaced, so the CRS is correct and the extent covers the area of interest.
- Text is legible at the final output size and all required attributions appear.
