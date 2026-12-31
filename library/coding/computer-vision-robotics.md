---
name: computer-vision-robotics
group: robotics-iot-embedded-systems
description: "Design camera-driven robot perception: calibration, hand-eye transforms, marker or object detection feeding motion commands. Pick it when vision must control a robot safely."
keywords_th: ["วิชันหุ่นยนต์", "กล้องแขนกล", "สอบเทียบกล้อง", "visual servoing", "ตรวจจับวัตถุหุ่นยนต์", "หยิบวางด้วยกล้อง", "AprilTag"]
keywords_en: ["visual servoing", "hand-eye calibration", "pick and place vision", "camera intrinsics", "ArUco AprilTag", "reprojection error", "bin picking"]
related: ["computer-vision", "slam-mapping", "robot-motion-planning", "robotics-simulation"]
---
# computer-vision-robotics

## When to use
- A robot arm or mobile base must pick, place or dock using a camera.
- You need camera intrinsics and hand-eye extrinsics calibrated for a specific rig.
- Marker (ArUco/AprilTag) or object detections must be converted into a motion target in the robot base frame.

## When NOT to use
- Image classification or detection with no robot in the loop: `computer-vision`.
- Building a map or localizing a mobile robot: `slam-mapping`.

## Procedure
1. Record hardware: camera model, resolution, frame rate, mounting (eye-in-hand or eye-to-hand), robot payload, speed and force limits, e-stop wiring.
2. Calibrate intrinsics with a checkerboard or ChArUco board; accept only if mean reprojection error is below about 0.5 px on held-out images.
3. Solve hand-eye (AX = XB, for example OpenCV calibrateHandEye) from at least 10 varied robot poses; check the residual against known motion.
4. Build the transform chain T_base_target = T_base_ee * T_ee_cam * T_cam_target and log every frame ID.
5. Budget latency: exposure + capture + inference + transform + command. Cap commanded velocity so travel during that latency stays inside the stop distance.
6. Reject detections on low confidence, depth outside sensor range, or pose jumps beyond a gate; on rejection hold position.
7. Run in simulation or with the arm unpowered, then at reduced speed with a person on the e-stop.
8. Define the failure behavior: lost target, camera dropout, stale frame.

## Output
Perception node or script, calibration files with error figures, a frame-transform diagram, a safety limit table, and a test log.

## Verify
- Moving a known marker by a measured offset gives the same offset in base-frame output within tolerance.
- Unplugging the camera triggers a safe stop within the stated time.
- Calibration repeated on a new image set reproduces parameters within tolerance.
