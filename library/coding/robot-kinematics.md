---
name: robot-kinematics
group: robotics-iot-embedded-systems
description: "Derive and verify robot forward and inverse kinematics, DH or POE models, Jacobians, singularities and workspace limits. Pick for arm geometry, pose and joint-solution problems."
keywords_th: ["ไคเนแมติกส์หุ่นยนต์", "forward kinematics", "inverse kinematics", "DH parameter", "แขนกลหุ่นยนต์", "จุดเอกฐาน", "Jacobian", "ขอบเขตการทำงาน"]
keywords_en: ["DH parameters", "forward kinematics", "inverse kinematics", "Jacobian", "singularity", "workspace", "quaternion", "damped least squares"]
related: ["robot-dynamics", "robot-motion-planning", "robotics-system-design", "robotics-simulation"]
---
# robot-kinematics

## When to use
- Computing end-effector pose from joint angles, or joint angles that reach a target pose, for an arm or legged limb.
- Building the Jacobian for velocity control, singularity checks, or manipulability analysis.
- Mapping a robot's reachable workspace and joint-limit margins before choosing a layout.

## When NOT to use
- Torques, inertia or payload effects: use `robot-dynamics`.
- Obstacle-free path generation: use `robot-motion-planning`.

## Procedure
1. Fix conventions first: base and tool frames, axis directions, units (rad, m), and whether the model is standard DH, modified DH or product of exponentials. Confirm link lengths and offsets from the CAD or datasheet.
2. Tabulate parameters (a, alpha, d, theta) per joint and build each transform; chain them as T = T1 * T2 * ... * Tn.
3. Check each rotation block: R^T R = I and det(R) = 1 within numeric tolerance.
4. Solve IK analytically where the structure allows (e.g. spherical wrist), listing all branches (elbow up/down, wrist flip); otherwise use damped least squares, dq = J^T (J J^T + lambda^2 I)^-1 e, with joint-limit clamping.
5. Compute the Jacobian (geometric or numerical) and evaluate det(J J^T) or the smallest singular value to flag singularities.
6. Select the solution branch by joint limits and nearest-to-current configuration.
7. Sample joint space to plot the workspace and mark unreachable targets.
8. Document orientation representation (Euler convention or quaternion) to avoid gimbal-lock surprises.

## Output
Frame diagram, parameter table, FK/IK code with unit tests, Jacobian routine, singularity list, and a workspace plot.

## Verify
- Round trip: FK(IK(pose)) reproduces the pose within a stated tolerance for many random reachable poses.
- Numerical Jacobian from finite differences agrees with the analytic one.
- Home configuration gives the pose measured on, or documented for, the real robot or CAD model.
