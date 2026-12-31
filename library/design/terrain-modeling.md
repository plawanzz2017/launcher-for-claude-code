---
name: terrain-modeling
group: gis-mapping-geospatial
description: "Build and analyse DEMs: fill sinks, slope, aspect, hillshade, contours, watershed and volume with vertical datum and unit checks. Use for elevation, drainage or cut-and-fill questions."
keywords_th: ["แบบจำลองภูมิประเทศ", "DEM", "ความลาดชัน", "เส้นชั้นความสูง", "ลุ่มน้ำ", "ปริมาตรดินขุดถม", "ระดับความสูง", "hillshade"]
keywords_en: ["DEM", "slope", "aspect", "hillshade", "contours", "watershed", "TIN", "cut and fill"]
related: ["spatial-analysis", "satellite-imagery-analysis", "map-generation", "gis-data-processing"]
---
# terrain-modeling

## When to use
- Derive slope, aspect, hillshade or contours from a DEM for site screening.
- Delineate watersheds and flow paths for drainage or flood studies.
- Estimate cut-and-fill volume between an existing surface and a design level.

## When NOT to use
- Vector overlay and proximity questions with no elevation input: use `spatial-analysis`.
- Spectral indices from imagery: use `satellite-imagery-analysis`.

## Procedure
1. Identify the DEM source, resolution, acquisition date and vertical datum (for example SRTM vs Copernicus GLO-30); confirm the geoid model from metadata and never mix datums.
2. Check the CRS: reproject to a projected CRS in metres so horizontal and vertical units match; set nodata explicitly.
3. Clip to the area plus a buffer so edge cells in slope and flow calculations are valid.
4. Fill sinks or breach depressions before flow direction; note that this alters elevations.
5. Compute slope and aspect with a stated algorithm (Horn 3x3 is the common default, e.g. `gdaldem slope`); report slope in degrees or percent consistently.
6. Derive flow direction, accumulation and watershed with a stated method (D8 or D-infinity) and a stream-initiation threshold.
7. For volumes, sum (surface - reference) x cell area over the polygon, separating positive and negative cells.
8. For hillshade or contours, record azimuth, altitude, vertical exaggeration and contour interval.

## Output
DEM-derived rasters or vectors (slope, aspect, contours, watershed polygons), a volume table when relevant, and a note on source, datum, algorithms and parameters.

## Verify
- Slope stays within 0 to 90 degrees with no spikes at nodata edges.
- Spot elevations match known benchmarks within the DEM's stated vertical accuracy.
- Delineated streams follow mapped rivers and flow converges downhill.
