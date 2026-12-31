---
name: geocoding
group: gis-mapping-geospatial
description: "Convert address lists to coordinates with normalization, match scoring, quality tiers, and a review queue. Use when a table of addresses or place names must be mapped."
keywords_th: ["แปลงที่อยู่เป็นพิกัด", "จีโอโค้ดดิ้ง", "ที่อยู่ไทย ตำบล อำเภอ", "รหัสไปรษณีย์", "จับคู่ที่อยู่", "ค่าความแม่นยำพิกัด"]
keywords_en: ["address geocoding", "address normalization", "match score", "batch geocode", "geocode precision", "gazetteer lookup"]
related: ["reverse-geocoding", "gis-data-processing", "data-cleansing", "geofencing"]
---
# geocoding

## When to use
- A customer list of 20,000 Thai addresses must be plotted for a service-area analysis.
- Branch names and subdistricts must be matched to a gazetteer to obtain coordinates.
- A previous geocode run has suspicious points and needs a quality audit.

## When NOT to use
- Turning coordinates into addresses: use `reverse-geocoding`.
- Generic text or duplicate cleaning without any location output: use `data-cleansing`.

## Procedure
1. Profile the input: blanks, duplicates, mixed Thai/English, abbreviations, missing subdistrict/district/province or postal code.
2. Normalize addresses: trim, unify Thai digits and spelling variants, split components (house no., road, subdistrict, district, province, postal code), and keep the original text in a separate column.
3. Choose the geocoder (local gazetteer, open dataset, or commercial service) and confirm its terms of use on storage, caching, and bulk usage and any rate limits. Keep access keys out of scripts and logs.
4. Test on a sample of 100-200 rows with known coordinates; measure the hit rate and the distance error (median and 95th percentile).
5. Run in batches with retries and caching; record for each row: matched address, score, precision tier (rooftop, street, subdistrict centroid, province), and provider.
6. Validate each point against its stated province/district boundary by point-in-polygon and against the country bounding box; send mismatches and low scores to a review queue.
7. Store lat/lon as WGS84 with explicit axis order.

## Output
A table with original address, normalized address, latitude, longitude, score, precision tier, status, and a summary of hit rate and error on the sample.

## Verify
- Coordinates fall inside the stated province and the country bounds, with no lat/lon swaps.
- Centroid-level matches are labeled and not treated as exact locations.
- The hit rate reported excludes none of the failed rows.
