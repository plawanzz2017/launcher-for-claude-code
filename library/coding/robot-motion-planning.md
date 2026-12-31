---
name: robot-motion-planning
group: robotics-iot-embedded-systems
description: "Plan collision-free robot paths and time-parameterized trajectories under speed, acceleration, jerk and workspace limits using A*, RRT/PRM and spline profiles. Pick for path and trajectory design."
keywords_th: ["วางเส้นทางหุ่นยนต์", "หลบสิ่งกีดขวาง", "วางแผนการเคลื่อนที่", "trajectory หุ่นยนต์แขน", "ตรวจการชน", "เส้นทางที่ราบรื่น", "จำกัดความเร็ว"]
keywords_en: ["path planning", "RRT", "A* search", "configuration space", "trajectory generation", "collision checking", "jerk limit", "costmap"]
related: ["robot-kinematics", "robot-dynamics", "ros2-development", "slam-mapping"]
---
# robot-motion-planning

## When to use
- A mobile robot or arm must reach a goal around obstacles, and a path with a speed profile is required.
- Choosing between grid search (A*, Dijkstra) and sampling planners (RRT, RRT*, PRM) for a given space.
- Converting a geometric path into a trajectory that respects velocity, acceleration and jerk limits.

## When NOT to use
- Fleet or delivery routing over a road network: use `route-optimization`.
- Computing joint solutions or torques: use `robot-kinematics` or `robot-dynamics`.

## Procedure
1. Define the planning space: 2D/3D workspace for a mobile base, or joint-space configuration space for an arm, with joint limits.
2. Build the obstacle model and inflate it by the robot radius or swept volume plus a safety margin (state the margin).
3. Select the planner: A* on a grid or costmap when the space is low-dimensional, RRT*/PRM for high-dimensional arms. Record the heuristic and check it is admissible.
4. Run collision checking on the full path, not only waypoints, at a resolution finer than the smallest obstacle gap.
5. Smooth the path (shortcutting, splines) and re-check collisions after smoothing.
6. Time-parameterize with trapezoidal or S-curve profiles under limits from `robot-dynamics`; confirm limits from the hardware datasheet.
7. Define stop conditions: replan trigger, timeout, no-path result, and a controlled stop distance v^2 / (2 * a_max).
8. Test in simulation across at least 4 random seeds and report success rate and planning time with spread.

## Output
Planner configuration, the path as waypoints with frame and units, the trajectory table (t, q, qdot, qddot), and the simulation report.

## Verify
- Minimum clearance along the whole trajectory is at least the stated margin.
- Peak velocity, acceleration and jerk in the trajectory stay under the configured limits.
- Start and goal states match the requested ones, and the no-path case ends in a safe stop.
