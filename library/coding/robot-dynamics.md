---
name: robot-dynamics
group: robotics-iot-embedded-systems
description: "Build and validate robot dynamic models, M(q)q'' + C q' + g = tau, for torque sizing, gravity compensation, simulation and computed-torque control. Pick for force, torque and inertia analysis."
keywords_th: ["พลศาสตร์หุ่นยนต์", "แรงบิดมอเตอร์", "ชดเชยแรงโน้มถ่วง", "โมเมนต์ความเฉื่อย", "สมการ Lagrange", "computed torque", "เลือกมอเตอร์ข้อต่อ", "น้ำหนักบรรทุก"]
keywords_en: ["Euler-Lagrange", "Newton-Euler", "inertia matrix", "gravity compensation", "joint torque", "payload", "friction model", "computed torque"]
related: ["robot-kinematics", "robotics-system-design", "motor-control", "pid-control"]
---
# robot-dynamics

## When to use
- Sizing joint motors and gearboxes from payload, speed and acceleration requirements.
- Implementing gravity compensation, feedforward or computed-torque control.
- Building a simulation model whose torques and motion should match the real robot.

## When NOT to use
- Pure geometry (poses, IK, Jacobian only): use `robot-kinematics`.
- Tuning a single-loop controller on a motor: use `pid-control`.

## Procedure
1. Take the kinematic model from `robot-kinematics` and list mass, centre of mass and inertia tensor per link; confirm values from CAD or identification, not guesses.
2. Derive the model: Euler-Lagrange M(q) q_ddot + C(q, q_dot) q_dot + g(q) = tau, or use recursive Newton-Euler for numeric inverse dynamics.
3. Add joint friction (viscous plus Coulomb) and actuator limits: peak and continuous torque, rated speed, gear ratio and reflected rotor inertia.
4. Check structure: M is symmetric positive definite, and M_dot - 2C is skew-symmetric under the standard C factorization.
5. Evaluate worst-case torque along representative trajectories (full payload, max acceleration, extended arm) and compare the RMS torque with the continuous rating.
6. Design the controller layer: gravity compensation tau = g(q), or computed torque tau = M(q)(q_dd_des + Kd e_dot + Kp e) + C q_dot + g.
7. Simulate with a stiff-aware integrator and a step small enough to be stable; check energy drift with zero friction and no input.
8. If the model is fitted from data, identify parameters with a regressor form and keep a held-out trajectory for testing.

## Output
Model equations and code, parameter table with sources, torque-versus-limit table per joint, controller configuration, and a simulation report.

## Verify
- Static case: the commanded torque equals g(q) and the simulated robot holds position.
- Zero-friction, zero-input simulation conserves energy within tolerance.
- Predicted torque matches measured torque on a held-out trajectory within a stated error.
