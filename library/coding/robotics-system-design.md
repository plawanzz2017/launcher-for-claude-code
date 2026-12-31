---
name: robotics-system-design
group: robotics-iot-embedded-systems
description: "Architect a robot system end to end: requirements, sensors, actuators, power budget, control loops, safety chain and e-stop, with simulation before hardware. Pick for new robot designs."
keywords_th: ["ออกแบบระบบหุ่นยนต์", "สถาปัตยกรรมหุ่นยนต์", "เลือกเซนเซอร์หุ่นยนต์", "งบกำลังไฟ", "ระบบหยุดฉุกเฉิน", "ออกแบบระบบควบคุม", "หุ่นยนต์เคลื่อนที่"]
keywords_en: ["robot architecture", "power budget", "safety chain", "emergency stop", "control loop rate", "sensor selection", "watchdog", "ISO 13849"]
related: ["robot-kinematics", "robot-dynamics", "ros2-development", "robot-motion-planning"]
---
# robotics-system-design

## When to use
- Starting a new robot (mobile base, arm, or custom machine) and needing a justified hardware and software architecture.
- Sizing motors, batteries and sensors against payload, speed and runtime targets.
- Defining the safety chain: e-stop, watchdogs, limit switches, and safe states on power loss or comms loss.

## When NOT to use
- Joint-level equations or IK only: use `robot-kinematics` or `robot-dynamics`.
- Writing ROS 2 nodes and launch files: use `ros2-development`.

## Procedure
1. Write measurable requirements: payload, max speed and acceleration, workspace, runtime, environment, and who may be near the robot.
2. Identify applicable safety standards with the user (for example ISO 10218 for industrial arms, ISO 13849 for safety-related control, or a mobile-robot standard); do not assume which applies.
3. Build a power budget: per-load voltage, peak and continuous current, battery capacity versus runtime, with a margin (confirm the margin the project wants) and brown-out behaviour.
4. Select actuators from required torque and speed (use `robot-dynamics` output), and sensors from range, rate, accuracy and interface.
5. Partition the software: low-level real-time loop on an MCU or real-time task, higher-level planning elsewhere; set loop rates and latency budgets.
6. Design the safety chain independent of main software: hardware e-stop cutting actuator power, heartbeat watchdog, and defined safe state on fault.
7. Simulate first; define bench tests with the robot lifted or speed-limited before free motion.
8. Produce a test plan with pass/fail thresholds.

## Output
Architecture document with block diagram, power budget table, sensor/actuator selection table with margins, safety-chain description, and a staged test plan.

## Verify
- Peak current sum stays within supply and wiring ratings, and runtime matches the requirement.
- Pulling the e-stop, the comms link and the watchdog heartbeat each independently brings actuators to the safe state in test.
- Every requirement maps to at least one test with a numeric threshold.
