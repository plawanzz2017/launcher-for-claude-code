---
name: geofencing
group: gis-mapping-geospatial
description: "Design and test geofences (polygon or radius) that fire enter/exit/dwell events from GPS tracks, with CRS-correct buffers and jitter handling. Pick for boundary-trigger logic."
keywords_th: ["geofence", "รั้วเสมือน", "พื้นที่เสมือน", "แจ้งเตือนเข้าออกพื้นที่", "ตรวจจุดในพื้นที่", "ติดตามรถ GPS", "รัศมีรอบจุด"]
keywords_en: ["virtual fence", "point in polygon", "enter exit events", "dwell time", "GPS jitter", "H3 cells", "ST_DWithin", "buffer radius"]
related: ["spatial-analysis", "geocoding", "geojson-processing", "spatial-database"]
---
# geofencing

## When to use
- Building a virtual boundary (polygon or radius) that fires enter/exit/dwell events from GPS tracks, e.g. vehicles at a depot or a site perimeter.
- Choosing between point-in-polygon, buffered radius, or grid cells (H3/S2) for a given fence count and update rate.
- Reducing false alerts caused by GPS jitter near a boundary.

## When NOT to use
- Only validating or converting file formats: use `geojson-processing`.
- Overlay or proximity analysis with no event triggering: use `spatial-analysis`.

## Procedure
1. Confirm the EPSG code of fences and of incoming points; GPS is normally EPSG:4326, but confirm with the data source.
2. Validate fence geometry: closed rings, no self-intersection (`ST_IsValid` or shapely `is_valid`), repair with make_valid, and check antimeridian or pole crossings.
3. Pick the test: point-in-polygon (`ST_Contains`) for polygons; for radius fences buffer in a local projected CRS (e.g. the UTM zone) or use geography distance (haversine). Never buffer in degrees.
4. Compare fence size with the device's reported horizontal accuracy; fences smaller than about 2x that accuracy are unreliable. Confirm the device spec.
5. Add hysteresis: separate enter and exit radii, a minimum dwell time, and N consecutive fixes before firing.
6. Index fences (GiST or R-tree) and prefilter by bounding box before the exact test.
7. Replay a labelled track with known crossings and compute precision and recall of events.
8. Export fences with metadata: CRS, source, date, buffer values, version.

## Output
Fence layer (GeoJSON or GeoPackage), a rules table (enter/exit radius, dwell seconds, accuracy margin), a replay test report, and a metadata file.

## Verify
- Fence area and perimeter computed in a projected CRS match the expected values within tolerance.
- Replaying known inside/outside points gives no misclassification away from the boundary, and a jitter test produces no enter/exit flapping.
- Axis order and CRS in the output match the declared metadata; a swapped lon/lat puts the fence in the wrong place.
