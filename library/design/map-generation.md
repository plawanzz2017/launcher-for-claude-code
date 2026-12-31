---
name: map-generation
group: gis-mapping-geospatial
description: "Design and export a finished map: choose projection, classify data, build symbology, legend, scale bar, and attribution. Use when a layer needs presenting as a print or web map."
keywords_th: ["สร้างแผนที่", "ทำแผนที่เฉดสี", "จัดหน้าแผนที่", "สัญลักษณ์แผนที่", "มาตราส่วนแผนที่", "ส่งออกแผนที่ PDF"]
keywords_en: ["choropleth map", "cartographic layout", "map legend", "classification natural breaks", "print map export", "map symbology"]
related: ["geospatial-visualization", "gis-data-processing", "data-visualization", "spatial-analysis"]
---
# map-generation

## When to use
- A province-level indicator must be shown as a choropleth in a report.
- A site map with several layers needs a print layout at fixed paper size.
- An interactive web map needs consistent styling and a legend.

## When NOT to use
- Preparing or repairing the data first: use `gis-data-processing`.
- Standard charts rather than maps: use `data-visualization`.

## Procedure
1. Define the message, audience, and medium (A4 print, slide, web); this fixes scale, fonts, and DPI.
2. Verify data CRS and choose a display projection that suits the extent; use an equal-area projection for choropleths of density.
3. Normalize counts before mapping (rate per population or per area); never map raw counts of unequal polygons as a density.
4. Choose classification (natural breaks, quantiles, equal interval, or manual) and class count (typically 5-7); compare at least two and note the choice.
5. Pick a color scheme suited to data type: sequential, diverging with a meaningful midpoint, or qualitative; check color-blind safety and grayscale legibility.
6. Add layout elements: title, legend with units, scale bar, north arrow where useful, inset if needed, data source, date, and CRS note.
7. Export at 300 DPI for print or as vector PDF/SVG; check Thai fonts embed correctly.

## Output
The map file (PDF/PNG/SVG or web map link-free package), the styled project or style file, and a short note with data sources, classification, and CRS.

## Verify
- Legend classes match the actual data breaks and units.
- Scale bar is correct for the displayed projection and print size.
- Thai labels render without missing glyphs, and source and date are visible.
