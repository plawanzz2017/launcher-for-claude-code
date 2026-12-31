---
name: machine-design
group: engineering-cad-simulation
description: "Designs machine drive trains and mechanisms: motor and gear sizing, duty cycle, shafts, guarding and safety functions. Use when specifying a machine or an automated station."
keywords_th: ["ออกแบบเครื่องจักร", "เลือกมอเตอร์", "คำนวณแรงบิด", "อัตราทด", "ระบบส่งกำลัง", "การ์ดนิรภัยเครื่องจักร", "สถานีอัตโนมัติ"]
keywords_en: ["drive train sizing", "motor torque RMS", "gear ratio", "inertia ratio", "machine guarding", "ISO 12100", "linear actuator"]
related: ["mechanical-design", "motor-control", "pid-control", "design-for-manufacturing"]
---
# machine-design

## When to use
- A conveyor, press, indexing table or pick-and-place station needs its motor, reducer and transmission chosen.
- A machine concept must be turned into a mechanism layout with motion profile and duty cycle.
- A machine design needs a documented risk assessment and a guarding concept before build.

## When NOT to use
- Sizing a single part or joint: use `mechanical-design`.
- Tuning control loops: use `pid-control`.

## Procedure
1. Define the task: payload, stroke, cycle time, accuracy, environment, and the supply voltage and frequency.
2. Build the motion profile (accelerate, constant, decelerate, dwell) and compute the peak and RMS values of speed and acceleration.
3. Calculate the load torque at the actuator: T = F*r/efficiency plus friction, and inertial torque T = J_total * alpha. Reflect the load inertia through the ratio (J_load / ratio squared).
4. Select the gear ratio and the motor. Check that peak torque is within the limit, that RMS torque is below the continuous rating, that speed fits the rated range, and that the inertia ratio is within the manufacturer's guidance (confirm the value).
5. Check shafts, keys, couplings and bearings against torque, overhung load and critical speed.
6. Run a risk assessment following ISO 12100, and define the safety functions with the required performance level. Confirm the applicable machinery regulation and harmonised standards for the market.
7. Produce the layout with the guarding, the E-stop concept and the maintenance access.
8. Document the assumptions and the manufacturer data sources.

## Output
A machine design package: requirements, motion profile, sizing calculation table, component selection list with margins, guarding and safety-function concept, and an open-items list.

## Verify
- Power balance: motor power is at least torque times speed divided by drive efficiency, with a margin.
- Peak and RMS torque are each checked against the correct rating, not just the average.
- Every identified hazard has a mitigation or an owner, and the safety functions carry a target level.
