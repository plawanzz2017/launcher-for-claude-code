---
name: robotics-simulation
group: robotics-iot-embedded-systems
description: "Build and validate robot simulations: URDF models, physics settings, sensor noise, repeatable scenarios and sim-to-real gap checks. Pick it to test control or navigation before real hardware."
keywords_th: ["จำลองหุ่นยนต์", "Gazebo", "URDF", "ทดสอบก่อนใช้งานจริง", "sim to real", "โมเดลหุ่นยนต์", "ฟิสิกส์จำลอง"]
keywords_en: ["Gazebo simulation", "URDF model", "sim-to-real gap", "real-time factor", "physics timestep", "sensor noise model", "hardware-in-the-loop"]
related: ["ros2-development", "robot-dynamics", "robot-kinematics", "slam-mapping"]
---
# robotics-simulation

## When to use
- Testing a controller, navigation stack or vision pipeline before powering real hardware.
- Creating a URDF or simulated world matching a physical robot.
- Results in simulation differ from the real robot and the gap must be explained.

## When NOT to use
- Deriving equations of motion on their own: `robot-dynamics`.
- ROS 2 package structure and launch files: `ros2-development`.

## Procedure
1. Gather the real robot data: link masses, inertia, joint limits, actuator torque and speed limits, sensor specs and mounting poses.
2. Build the URDF or SDF; check that the kinematic tree and inertia tensors are physically valid (positive definite, triangle inequality).
3. Choose the simulator and physics step; keep the step small enough for contact stability and report the real-time factor.
4. Add sensor models with realistic noise, latency and field of view from datasheets, not ideal values.
5. Fix random seeds and scenario definitions so runs are repeatable; script scenarios including obstacles, slippery floors and sensor dropouts.
6. Run each scenario at least 4 times and record pass criteria such as tracking error, collision count and time to goal.
7. Compare to a short real-robot trace and list sim-to-real differences (friction, delay, battery sag).
8. Gate hardware trials on simulation passing, with reduced speed and an e-stop.

## Output
Model files, scenario scripts, results table with mean and spread, and a sim-to-real gap list.

## Verify
- Joint limits and inertia in the model match the datasheet or measurement.
- Identical seeds reproduce identical results.
- Real-robot step response is close to the simulated one within a stated tolerance.
