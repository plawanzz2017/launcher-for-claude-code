---
name: geojson-processing
group: gis-mapping-geospatial
description: "Validate, clean, convert and transform GeoJSON per RFC 7946: lon/lat order, ring winding, antimeridian, precision, simplification. Pick for GeoJSON file fixes and conversions."
keywords_th: ["GeoJSON", "แปลงไฟล์ GeoJSON", "ตรวจ GeoJSON", "ไฟล์แผนที่ json", "พิกัดสลับ lat lon", "รวมไฟล์ GeoJSON", "ลดขนาดไฟล์แผนที่"]
keywords_en: ["RFC 7946", "FeatureCollection", "ogr2ogr", "shapely", "winding order", "antimeridian", "simplify geometry", "geojson validation"]
related: ["gis-data-processing", "coordinate-transformation", "geospatial-visualization", "spatial-database"]
---
# geojson-processing

## When to use
- A GeoJSON file fails to render or load, e.g. features appear in the wrong place or the parser rejects it.
- Converting between GeoJSON, shapefile, GeoPackage or CSV, or merging and splitting FeatureCollections.
- Shrinking a large GeoJSON for web use through coordinate rounding and simplification.

## When NOT to use
- Reprojection between national or projected CRSs as the main task: use `coordinate-transformation`.
- Storing or indexing data in a database: use `spatial-database`.

## Procedure
1. Parse strictly and list the top-level type, feature count and geometry types; reject non-JSON or truncated files.
2. Check coordinate order is [longitude, latitude] and values fall within -180..180 and -90..90; a swap is the most common defect.
3. Check CRS: RFC 7946 assumes WGS 84 and drops the `crs` member. If the source is projected, find the true EPSG code first, then reproject with `ogr2ogr -t_srs EPSG:4326`.
4. Validate geometry: closed rings (first point equals last), at least 4 positions, no self-intersection; repair with shapely `make_valid`.
5. Apply the right-hand rule (exterior counter-clockwise, holes clockwise) and handle antimeridian crossings by splitting.
6. Round coordinates (6 decimals is about 0.1 m) and simplify only with a stated tolerance; record the tolerance.
7. Preserve `properties`; log any dropped or renamed fields and null geometries.
8. Write the output and re-run the same validation on it.

## Output
Cleaned GeoJSON file, plus a change log: counts in and out, repaired features, dropped fields, CRS used, simplification tolerance.

## Verify
- Feature count and property keys match the source, except for the logged changes.
- Bounding box and a few known landmark coordinates fall in the expected place on a basemap.
- Total area or length differs from the original by less than the stated simplification tolerance allows.
