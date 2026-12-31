---
name: spatial-database
group: gis-mapping-geospatial
description: "Model, load, index and query geospatial data in a spatial DB such as PostGIS: SRIDs, geometry vs geography, GiST indexes, validity and query plans. Pick for spatial SQL work."
keywords_th: ["ฐานข้อมูลเชิงพื้นที่", "PostGIS", "ดัชนีเชิงพื้นที่", "นำเข้า shapefile เข้า database", "คิวรีเชิงพื้นที่", "SRID", "เรขาคณิตผิดพลาด"]
keywords_en: ["PostGIS", "GiST index", "ST_Transform", "ST_MakeValid", "geometry vs geography", "shp2pgsql", "KNN query", "GeoPackage"]
related: ["postgresql-specialist", "database-design", "sql-optimizer", "gis-data-processing"]
defers_to: ["ports"]
---
# spatial-database

## When to use
- Designing tables for points, lines and polygons with the right SRID and geometry type constraints.
- Loading shapefile, GeoJSON or GeoPackage data into PostGIS (or a comparable engine) and fixing invalid geometries.
- Speeding up slow spatial joins or nearest-neighbour queries.

## When NOT to use
- General relational schema or tuning with no spatial columns: use `database-design` or `sql-optimizer`.
- Parsing or reshaping GeoJSON files outside a database: use `geojson-processing`.

## Procedure
1. Confirm the engine and extension version, and the source CRS of each dataset (EPSG code).
2. Choose the column type: `geometry(Type, SRID)` for planar work in a projected CRS, `geography` for global distances in metres on a spheroid.
3. Load with `ogr2ogr` or `shp2pgsql` into a staging table; keep the raw copy unchanged.
4. Check validity: `ST_IsValid`, `ST_IsValidReason`; repair with `ST_MakeValid` and record how many rows changed.
5. Reproject once with `ST_Transform` into the storage SRID; never mix SRIDs in one column.
6. Create GiST (or SP-GiST) indexes, then run `ANALYZE`.
7. Write queries with index-friendly predicates (`ST_DWithin`, `&&`, KNN `<->`) rather than `ST_Distance < x`; inspect with `EXPLAIN (ANALYZE, BUFFERS)`.
8. Never run bulk writes on a production database without explicit instruction; use a DEV copy.

## Output
DDL and load scripts, a validity and row-count report (before and after repair), the index list, and the tuned queries with their plans.

## Verify
- `SELECT DISTINCT ST_SRID(geom)` returns exactly one expected value, and row counts match the source.
- No invalid geometries remain, and a sample of areas or lengths matches values from the source tool.
- `EXPLAIN` shows an index scan for the spatial predicate, and the result set is identical to the unindexed query.
