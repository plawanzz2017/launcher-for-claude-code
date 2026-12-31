---
name: slam-mapping
group: robotics-iot-embedded-systems
description: "Plan and validate SLAM and mapping pipelines using lidar, camera or IMU: sensor setup, loop closure, map quality metrics. Pick it for localization and map-building work."
keywords_th: ["สแลม", "ทำแผนที่หุ่นยนต์", "ระบุตำแหน่งหุ่นยนต์", "lidar แผนที่", "loop closure", "occupancy grid", "odometry เพี้ยน"]
keywords_en: ["SLAM", "occupancy grid", "loop closure", "pose graph", "visual odometry", "lidar mapping", "ATE RPE"]
related: ["computer-vision-robotics", "robot-motion-planning", "ros2-development", "sensor-integration"]
---
# slam-mapping

## When to use
- A mobile robot needs a map and a pose estimate from lidar, depth camera or stereo plus IMU.
- Odometry drifts or the map shows ghost walls and you must find out why.
- You must choose between filter-based, graph-based or visual-inertial SLAM for given hardware.

## When NOT to use
- Planning paths on an existing map: `robot-motion-planning`.
- Detecting objects in images without localization: `computer-vision`.

## Procedure
1. Record sensors, rates, mounting extrinsics, robot speed, environment (indoor, featureless corridors, glass, outdoor) and compute budget.
2. Verify time synchronization between sensors; clock skew above a few ms corrupts scan matching.
3. Calibrate IMU noise and bias and the lidar or camera to base_link extrinsics; write the TF tree explicitly.
4. Pick the method (for example EKF, particle filter, or pose-graph optimization) and justify it against environment and compute.
5. Tune scan-matching and loop-closure thresholds; log rejected closures to catch false positives.
6. Collect a dataset with a loop and a ground-truth reference if available; compute absolute trajectory error (ATE) and relative pose error (RPE).
7. Test failure modes: kidnapped robot, dynamic obstacles, long corridors, sensor dropout.
8. Run at low speed with a manual stop before autonomous trials.

## Output
Pipeline configuration, TF tree, tuned parameters with rationale, saved map, ATE/RPE results and a failure-mode table.

## Verify
- Driving a closed loop returns the pose to the start within the stated error.
- Map walls are straight and single-thickness, not doubled.
- Metrics repeat across at least 3 runs of the same route.
