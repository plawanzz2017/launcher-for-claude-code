---
name: reverse-geocoding
group: gis-mapping-geospatial
description: "Convert coordinates to addresses or administrative areas using point-in-polygon, nearest-feature search, or a service, with precision handling. Use when GPS points need place names."
keywords_th: ["แปลงพิกัดเป็นที่อยู่", "ย้อนกลับจีโอโค้ด", "หาตำบลจากพิกัด", "จุดอยู่ในพื้นที่ไหน", "พิกัด GPS เป็นชื่อสถานที่", "ถนนใกล้สุด"]
keywords_en: ["reverse geocode", "point in polygon", "nearest road lookup", "lat lon to address", "admin boundary lookup", "gps to place name"]
related: ["geocoding", "spatial-analysis", "geojson-processing", "coordinate-transformation"]
---
# reverse-geocoding

## When to use
- Delivery GPS logs need the subdistrict, district, and province of each stop.
- Field survey points must be labeled with the nearest road or landmark.
- Incident coordinates must be reported only at an area level for privacy.

## When NOT to use
- Starting from address text: use `geocoding`.
- Buffering, density, or proximity modeling beyond labeling: use `spatial-analysis`.

## Procedure
1. Validate input coordinates: numeric, latitude within -90..90, longitude within -180..180, and inside the expected country extent. Detect swapped lat/lon and (0,0) null-island points.
2. Confirm the CRS and datum of the points; transform to the CRS of the boundary or road layer before any spatial operation.
3. For administrative lookup, use point-in-polygon against an authoritative boundary layer (confirm its version/date). Points on a border or in no polygon go to an exceptions list.
4. For street or address labels, use nearest-feature search with a maximum distance threshold in a projected CRS; return the distance with each match.
5. If using an external service, check its terms for caching and bulk use, handle rate limits, and keep access keys out of code and logs.
6. Account for GPS accuracy: attach the horizontal accuracy field where available and flag matches whose distance is within that accuracy of a boundary.
7. Decide privacy handling: coordinates linked to people are personal data, so round, aggregate, or restrict access as the policy requires.

## Output
The original table plus matched area codes/names, nearest-feature name, match distance in meters, method, and an exceptions list.

## Verify
- Spot-check 20+ points against a map; results agree with visible location.
- Unmatched and border-case points are counted and listed, not silently dropped.
- Distances are computed in a projected CRS, not in degrees.
