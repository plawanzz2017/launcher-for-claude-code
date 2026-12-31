---
name: coordinate-transformation
group: gis-mapping-geospatial
description: "Reproject or datum-shift geospatial data between CRSs (e.g. WGS84 to UTM 47N/48N) with pyproj/GDAL, axis-order checks and round-trip error. Use when coordinates land in the wrong place."
keywords_th: ["แปลงพิกัด", "ระบบพิกัด", "UTM", "เปลี่ยน datum", "พิกัดเพี้ยน", "WGS84", "รีโปรเจกต์", "ตำแหน่งคลาดเคลื่อน"]
keywords_en: ["reproject", "EPSG", "datum shift", "pyproj", "ogr2ogr", "gdalwarp", "axis order", "CRS mismatch"]
related: ["gis-data-processing", "geojson-processing", "dxf-dwg-processing", "spatial-database"]
---
# coordinate-transformation

## When to use
- A shapefile, CSV or CAD export has no .prj or an unknown CRS and must be aligned with other layers.
- Layers drawn from different sources (WGS84 GPS points vs a local Indian 1975 / UTM survey) are offset by tens to hundreds of metres.
- Data must be delivered in a specified CRS (for example EPSG:32647 or EPSG:32648 for Thailand, or EPSG:4326 for web).

## When NOT to use
- Cleaning, joining or format-converting attributes with no CRS change: use `gis-data-processing`.
- Only converting GeoJSON structure or properties: use `geojson-processing`.

## Procedure
1. Identify the source CRS from .prj, GeoTIFF tags or `gdalsrsinfo`; if absent, infer from coordinate magnitude and known extent, and label it an assumption.
2. Check axis order: EPSG:4326 is lat/lon by definition, many tools output lon/lat. Use `always_xy=True` in pyproj.
3. Choose the target CRS and state its EPSG code, units and zone.
4. List candidate pipelines with `pyproj.transformer.TransformerGroup`; confirm which datum-shift parameters or grids apply and their stated accuracy. Confirm the official parameters for Thai local datums with the data owner rather than assuming.
5. Treat vertical datum separately from horizontal; do not mix ellipsoidal and geoid heights.
6. Run the transform (`ogr2ogr -t_srs`, `gdalwarp -t_srs`, or `Transformer.transform`), never by manual offsets.
7. Round-trip back to the source CRS and compute max and RMS residual in metres.
8. If control points exist, compute RMSE against them.

## Output
Transformed dataset in the target CRS plus a short log: source and target EPSG, pipeline used, expected accuracy, round-trip residual, control-point RMSE, and assumptions.

## Verify
- Round-trip residual is below the stated tolerance (for example under 1 cm for a pure projection change).
- A known control point or landmark lands within the expected distance of its true position.
- Output bounding box falls inside the study area, with no lat/lon swap or coordinates near 0,0.
