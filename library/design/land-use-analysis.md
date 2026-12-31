---
name: land-use-analysis
group: gis-mapping-geospatial
description: "Analyse land-use and land-cover: classify, compute class areas in ha or rai, build change transition matrices and check zoning conflicts. Use for planning, compliance or change studies."
keywords_th: ["การใช้ประโยชน์ที่ดิน", "การเปลี่ยนแปลงการใช้ที่ดิน", "คำนวณพื้นที่ไร่", "ผังเมือง", "ซ้อนทับโซนนิ่ง", "ตารางการเปลี่ยนแปลง", "พื้นที่เกษตร", "ป่าไม้"]
keywords_en: ["land cover", "LULC", "transition matrix", "zoning overlay", "zonal statistics", "rai conversion", "change analysis", "class area"]
related: ["spatial-analysis", "satellite-imagery-analysis", "map-generation", "gis-data-processing"]
---
# land-use-analysis

## When to use
- Summarise area by land-use class inside a district, parcel set or project boundary.
- Compare two dates and show which classes converted to which, such as paddy to urban.
- Check whether proposed parcels fall within allowed zoning or protected areas.

## When NOT to use
- Producing the classified raster from raw imagery: use `satellite-imagery-analysis`.
- General overlay or proximity work with no land-use classes: use `spatial-analysis`.

## Procedure
1. Fix the classification scheme and its source (for example the national land-use legend of the responsible agency); confirm the version and reconcile class codes between dates.
2. Check that both dates share scale, minimum mapping unit and CRS; harmonise the legends with a crosswalk table and record every merge.
3. Reproject to an equal-area projected CRS and repair invalid geometries before any area calculation.
4. Compute class areas by dissolve or zonal histogram; report hectares and rai (1 rai = 1,600 m2) and state which one is primary.
5. For change, intersect the two layers or cross-tabulate rasters to get a from-to transition matrix, then compute net change and gross gain and loss per class.
6. For zoning checks, intersect with the zoning layer and list area and share per conflict.
7. Flag sliver polygons below the minimum mapping unit rather than treating them as real change.

## Output
Area table per class and per zone, from-to transition matrix, conflict list, a map layer with the class legend, and a method note with sources and crosswalk.

## Verify
- Class areas sum to the total boundary area within a small tolerance.
- Transition matrix row and column totals equal the class areas at each date.
- Unit conversion is correct: hectares x 6.25 equals rai.
