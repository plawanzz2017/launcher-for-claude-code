---
name: ros2-development
group: robotics-iot-embedded-systems
description: "Develop ROS 2 packages: nodes, topics, services, actions, QoS, launch files, tf2, lifecycle and rosbag testing with colcon. Pick for building or debugging ROS 2 software."
keywords_th: ["ROS2", "เขียนโนด ROS 2", "colcon build", "launch file", "ปัญหา QoS", "tf2 transform", "ros2 bag", "สื่อสารระหว่างโนด"]
keywords_en: ["colcon", "rclpy", "rclcpp", "QoS profile", "launch.py", "tf2", "lifecycle node", "ros2 bag"]
related: ["robotics-system-design", "robot-motion-planning", "robotics-simulation", "sensor-integration"]
defers_to: ["tdd", "ports"]
---
# ros2-development

## When to use
- Creating a ROS 2 package with nodes, custom messages, services or actions, in C++ (rclcpp) or Python (rclpy).
- Debugging a node that publishes but no subscriber receives data, or a missing tf frame.
- Writing launch files and parameters to bring up a whole robot stack in simulation or on hardware.

## When NOT to use
- Choosing hardware or safety architecture: use `robotics-system-design`.
- Standalone microcontroller firmware with no ROS 2: use `embedded-cpp`.

## Procedure
1. Confirm the ROS 2 distribution, OS and DDS middleware with the user; APIs and defaults differ between distributions.
2. Create the package (`ament_cmake` or `ament_python`), declare dependencies in `package.xml`, and build with `colcon build --packages-select <pkg>`.
3. Define interfaces (`.msg`, `.srv`, `.action`); use topics for streams, services for short request/reply, actions for long goals with feedback and cancel.
4. Set QoS explicitly: reliability, durability and depth must be compatible between publisher and subscriber; check with `ros2 topic info -v`.
5. Declare parameters with defaults and ranges; use a lifecycle node where ordered startup or shutdown matters.
6. Publish transforms through tf2 with a consistent frame tree; set `use_sim_time` consistently across all nodes.
7. Write launch files with namespaces and remappings; set `ROS_DOMAIN_ID` to avoid cross-talk on a shared network.
8. Test: unit tests plus `launch_testing`, record with `ros2 bag`, and measure latency over at least 4 runs, quoting mean and sd.

## Output
Buildable package with interfaces, nodes, launch files, parameter YAML, tests, and a short run guide with the exact commands.

## Verify
- `colcon build` and `colcon test` finish without errors on a clean workspace.
- `ros2 topic list`, `ros2 node info` and `rqt_graph` show the intended connections, and `ros2 topic hz` matches the expected rate.
- `ros2 run tf2_tools view_frames` shows one connected tree with no duplicate parents.
