---
name: motion-simulation
group: engineering-cad-simulation
description: "Build and check multibody kinematic and dynamic simulations: joints, DOF, drivers, forces, contact and time stepping. Pick it for mechanisms, linkages and cam or gear motion studies."
keywords_th: ["จำลองการเคลื่อนที่กลไก", "วิเคราะห์ linkage", "คำนวณแรงในข้อต่อ", "ตรวจ degree of freedom", "จำลอง cam follower", "ตั้งค่า joint ใน simulation", "ความเร็วและความเร่ง"]
keywords_en: ["multibody dynamics", "kinematic analysis", "joint reaction forces", "degrees of freedom", "mechanism simulation", "constraint drift", "adams motion"]
related: ["robot-dynamics", "mechanical-design", "finite-element-analysis", "robotics-simulation"]
---
# motion-simulation

## When to use
- Checking whether a linkage reaches its positions and how its velocity and acceleration vary.
- Getting joint reaction forces and actuator torque to size motors or bearings.
- Debugging a mechanism model that locks, flips or explodes numerically.

## When NOT to use
- Robot arm kinematics with a defined manipulator model: use `robot-kinematics`.
- Detailed stress inside the parts under those loads: use `stress-analysis`.

## Procedure
1. List bodies with mass, centre of mass and inertia tensor, all in one unit system and in the stated frame.
2. Define the joints (revolute, prismatic, cylindrical, gear, cam) and the ground. Compute DOF by the Grübler–Kutzbach count, M = 6(n−1) − Σ(6−fᵢ) for spatial, and confirm it equals the number of drivers.
3. Add drivers (position or velocity profiles) or applied forces, plus gravity, springs, dampers and friction with stated coefficients.
4. Run an initial assembly check so closure constraints are satisfied at t = 0.
5. Choose the integrator and step size. Watch for constraint drift and for impact or contact stiffness that forces tiny steps.
6. Extract the kinematics, joint forces and driver torque, and check the energy balance (kinetic + potential − work done).
7. Compare with a hand case (single pendulum or four-bar) before trusting the full model.

## Output
- Time-history plots and a peak-values table for the positions, velocities, accelerations and reactions.
- A model sheet with the DOF count and assumptions.

## Verify
- The DOF count matches the intended motion and there are no redundant constraints.
- Energy is conserved in a no-friction, no-driver run.
- The simplified benchmark matches the analytical result.
