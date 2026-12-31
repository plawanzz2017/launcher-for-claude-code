---
name: spatial-analysis
group: gis-mapping-geospatial
description: "Run vector spatial analysis (buffer, overlay, spatial join, proximity, density) in a suitable metric CRS with validity and unit checks. Use for questions of what is near, inside or overlapping."
keywords_th: ["วิเคราะห์เชิงพื้นที่", "บัฟเฟอร์", "ซ้อนทับชั้นข้อมูล", "spatial join", "ระยะห่าง", "ความหนาแน่น", "พื้นที่ทับซ้อน", "จุดอยู่ในพื้นที่"]
keywords_en: ["buffer", "overlay", "intersect", "spatial join", "proximity", "hotspot", "geopandas", "PostGIS"]
related: ["gis-data-processing", "network-analysis", "land-use-analysis", "spatial-database"]
---
# spatial-analysis

## When to use
- Count or sum features inside polygons, such as facilities per district.
- Find overlap between layers, for example parcels intersecting a flood zone, with areas reported.
- Measure proximity: distance to nearest road, or features within a 500 m buffer.

## When NOT to use
- Costs over road graphs, shortest paths or service areas: use `network-analysis`.
- Raster elevation derivatives such as slope: use `terrain-modeling`.

## Procedure
1. Define the question as a predicate (within, intersects, nearest, within distance) and the unit of analysis.
2. Record the CRS of every layer; reproject to one projected CRS in metres for distance and buffers, or an equal-area CRS for area totals. State the EPSG code.
3. Validate geometry (`ST_IsValid` or `shapely.is_valid`), repair with `make_valid`, and drop empty or null geometries; log how many were affected.
4. Run the operation (`geopandas.overlay`, `sjoin`, `sjoin_nearest`, `ST_DWithin`) and use spatial indexes on large layers.
5. For one-to-many joins, decide the aggregation (count, sum, mean) to avoid double counting.
6. Normalise counts by area or population when comparing zones, and note the modifiable areal unit problem when zone boundaries drive the result.
7. For hotspots, state the method (kernel density, Getis-Ord Gi*) and its bandwidth or neighbour definition.

## Output
Result layer (GeoPackage or GeoJSON) with a field dictionary, plus a summary table and a method note listing CRS, predicates, parameters and dropped features.

## Verify
- Sum of intersection areas does not exceed the area of either input.
- Row counts before and after joins reconcile, with explained duplicates.
- A buffer distance spot-checked with a manual measurement in the same CRS matches.
