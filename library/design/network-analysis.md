---
name: network-analysis
group: gis-mapping-geospatial
description: "Analyse road or utility networks as graphs: topology cleaning, connectivity, shortest paths, service areas and centrality with snapping and impedance checks. Use for accessibility questions."
keywords_th: ["วิเคราะห์โครงข่าย", "โครงข่ายถนน", "เส้นทางสั้นที่สุด", "พื้นที่ให้บริการ", "isochrone", "การเข้าถึง", "ความเชื่อมต่อ", "ศูนย์กลางโครงข่าย"]
keywords_en: ["shortest path", "service area", "isochrone", "centrality", "topology", "networkx", "osmnx", "pgRouting"]
related: ["route-optimization", "routing-optimization", "spatial-analysis", "spatial-database"]
---
# network-analysis

## When to use
- Compute 5, 10 and 15 minute drive-time service areas around hospitals or stores.
- Find the shortest or fastest path between origins and destinations and measure accessibility gaps.
- Check a road or pipe network for disconnected pieces, dead ends and critical links.

## When NOT to use
- Ordering many stops under capacity and time-window constraints: use `route-optimization`.
- Plain buffers and overlays on non-network data: use `spatial-analysis`.

## Procedure
1. Define the network source (OSM extract, agency centreline), its date, and the mode (drive, walk, utility flow).
2. Clean topology: split lines at intersections, remove duplicates and self-loops, and snap endpoints within a stated tolerance in metres in a projected CRS.
3. Set impedance per edge: length, or time = length / speed, using speed attributes with documented defaults for missing values.
4. Encode direction: one-way flags, turn restrictions and barriers; choose a directed or undirected graph deliberately.
5. Count connected components (strongly connected for directed graphs) and keep the main component or document the others.
6. Snap origins and destinations to the nearest edge, record snap distances, and flag any beyond a threshold.
7. Run the analysis (Dijkstra paths, cost-limited service areas, betweenness centrality), choosing weights explicitly and sampling for large graphs.
8. Convert service areas to polygons using a stated method (concave hull or buffered edges).

## Output
Graph or edge/node layers with computed attributes, a path or service-area layer, and a summary table with parameters, snap statistics and component counts.

## Verify
- Edge weights are non-negative and units are consistent.
- Each service area contains its origin and grows monotonically with the cost limit.
- A hand-traced path between two nodes matches the computed route and cost.
