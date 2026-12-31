---
name: route-optimization
group: gis-mapping-geospatial
description: "Plan optimal stop sequences and vehicle routes over a road network with cost matrices, capacity and time-window constraints (TSP/VRP). Use for delivery, inspection or field-visit routing."
keywords_th: ["เส้นทางที่ดีที่สุด", "จัดเส้นทางรถ", "ลำดับจุดส่งของ", "VRP", "ประหยัดระยะทาง", "ช่วงเวลารับส่ง", "เส้นทางตรวจงาน", "ต้นทุนการเดินทาง"]
keywords_en: ["TSP", "VRP", "OR-Tools", "time windows", "cost matrix", "OSRM", "pgRouting", "last mile"]
related: ["routing-optimization", "network-analysis", "logistics-planning", "geocoding"]
---
# route-optimization

## When to use
- A driver or team must visit 20 to 500 stops in the cheapest order from one or more depots.
- Vehicles have capacity, shift length or customer time windows to respect.
- A current route must be compared with an optimised one to estimate savings.

## When NOT to use
- Pure graph questions such as reachability, centrality or service areas: use `network-analysis`.
- Non-spatial scheduling or fleet cost planning: use `logistics-planning`.

## Procedure
1. Collect stops, depot(s), vehicle count, capacities, demands, service times and time windows; geocode addresses and flag low-confidence matches.
2. Choose the cost metric (travel time or distance) and the road network source; confirm its licence and date.
3. Snap stops to the network and build an N x N cost matrix from a routing engine; check it for asymmetry (one-way streets) and unreachable pairs.
4. Formulate the problem: TSP for one vehicle, CVRP or VRPTW for several. Define the objective, for example minimise total time plus a fixed vehicle cost.
5. Solve with a metaheuristic solver (for example OR-Tools routing with guided local search) under a fixed time limit and random seed.
6. Compute a baseline (nearest-neighbour or current route) and report percentage improvement.
7. Reconstruct road geometry for each route and re-sum its cost independently of the solver.

## Output
Per-vehicle ordered stop list with arrival times and loads, route geometries (GeoJSON), a summary of total distance, time and vehicles, and a record of assumptions and unserved stops.

## Verify
- Every stop appears exactly once, or is listed as unserved with a reason.
- No route exceeds capacity or violates a time window when recomputed.
- Re-summed leg costs match the solver objective and beat the baseline.
