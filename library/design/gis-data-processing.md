---
name: gis-data-processing
group: gis-mapping-geospatial
description: "Clean and process vector or raster GIS layers: CRS check, reprojection, geometry repair, clip, join, dissolve, export. Use when spatial data must be prepared before analysis or mapping."
keywords_th: ["ประมวลผลข้อมูล GIS", "แปลงระบบพิกัด", "ซ่อมรูปทรงเรขาคณิต", "ตัดชั้นข้อมูล", "รวมชั้นข้อมูลเชิงพื้นที่", "shapefile"]
keywords_en: ["reproject layer", "geometry validity", "ogr2ogr", "geopandas", "clip and dissolve", "spatial join", "shapefile to geopackage"]
related: ["spatial-analysis", "coordinate-transformation", "geojson-processing", "spatial-database"]
---
# gis-data-processing

## When to use
- Layers arrive in different CRSs or with a missing .prj and must be aligned.
- A province boundary must be clipped, dissolved, and joined to a statistics table.
- A shapefile must be converted to GeoPackage or GeoJSON with cleaned attributes.

## When NOT to use
- Running the analysis itself (buffers, suitability, hotspots): use `spatial-analysis`.
- Only converting coordinate pairs between systems: use `coordinate-transformation`.

## Procedure
1. Inventory each layer: format, feature count, geometry type, CRS (EPSG code), extent, attribute schema, and source/date. Treat a missing CRS as unknown; confirm it with the provider before assigning one.
2. Confirm the datum, since legacy Thai data may not be WGS84. Check whether a transformation grid or method is required, and note the accuracy.
3. Validate geometry (e.g. `ST_IsValid` or shapely `is_valid`); repair self-intersections and remove empty or duplicate features, logging counts.
4. Reproject to a working CRS suited to the task: a projected CRS for distance/area, not EPSG:4326 degrees.
5. Run the operations (clip, join, dissolve) and join on keys with a documented type match; count unmatched rows on both sides.
6. Check attribute integrity: encoding for Thai text (UTF-8), null handling, field name length limits for shapefile.
7. Export with explicit CRS and write metadata (source, date, processing steps, accuracy).

## Output
A processed layer file (GeoPackage preferred) plus a processing log and metadata sheet listing inputs, CRS, operations, and feature counts before and after.

## Verify
- Output CRS matches the stated EPSG and the extent falls in the expected region.
- Area or length totals fall within a tolerance of source values, computed in an appropriate CRS.
- Join unmatched counts are reported and no geometry is invalid or empty.
