---
name: satellite-imagery-analysis
group: gis-mapping-geospatial
description: "Process Sentinel-2 or Landsat imagery: cloud masking, reflectance scaling, indices like NDVI/NDWI, classification and change detection with accuracy assessment. Use for remote-sensing questions."
keywords_th: ["ภาพถ่ายดาวเทียม", "ดัชนีพืชพรรณ", "NDVI", "Sentinel-2", "Landsat", "ตรวจจับการเปลี่ยนแปลง", "มาสก์เมฆ", "จำแนกภาพ"]
keywords_en: ["Sentinel-2", "Landsat", "NDVI", "cloud mask", "rasterio", "change detection", "land cover classification", "composite"]
related: ["land-use-analysis", "spatial-analysis", "terrain-modeling", "image-understanding"]
---
# satellite-imagery-analysis

## When to use
- Compute vegetation, water or burn indices for a field, forest or reservoir over time.
- Classify land cover from multispectral imagery and report accuracy.
- Detect change between two dates, such as flood extent or deforestation.

## When NOT to use
- Classifying existing vector land-use polygons and zoning overlays: use `land-use-analysis`.
- Interpreting a single photo or screenshot: use `image-understanding`.

## Procedure
1. Define the area of interest, date range and product level (surface reflectance, for example Sentinel-2 L2A or Landsat Collection 2 Level-2); note tile or path/row IDs.
2. Filter scenes by cloud cover, then apply the product's own quality mask (for example the Sentinel-2 SCL band) to remove cloud, shadow and snow.
3. Apply the documented scale factor and offset for the product; confirm the offset for the processing baseline in the product metadata instead of assuming one.
4. Reproject and resample all bands to a common CRS and pixel grid; keep the resampling method (nearest for classes, bilinear for reflectance).
5. Compute indices, e.g. NDVI = (NIR - Red) / (NIR + Red) and NDWI = (Green - NIR) / (Green + NIR), guarding against division by zero.
6. For classification, split training and validation samples spatially, then build a confusion matrix with overall accuracy, per-class producer's and user's accuracy, and kappa.
7. For change detection, use scenes from the same season and sensor, and threshold the difference with a stated rule.

## Output
GeoTIFF rasters (index or class map) with CRS and nodata set, scene list, accuracy table and a method note.

## Verify
- NDVI values lie within -1 to 1 and water and vegetation pixels fall in expected ranges.
- Masked cloud pixels are nodata rather than zero.
- Validation samples are independent of training samples and the class totals add up.
