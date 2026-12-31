---
name: pid-control
group: robotics-iot-embedded-systems
description: "Design, implement and tune discrete PID loops for speed, position or temperature on embedded targets, with anti-windup and step-response checks. Pick it when a controlled variable oscillates or lags."
keywords_th: ["จูน PID", "ควบคุม PID", "ค่า Kp Ki Kd", "วงรอบควบคุม", "ระบบแกว่ง overshoot", "anti-windup", "ควบคุมอุณหภูมิ", "ควบคุมความเร็วมอเตอร์"]
keywords_en: ["PID tuning", "anti-windup", "derivative on measurement", "Ziegler-Nichols", "step response overshoot", "settling time", "FOPDT model", "fixed sample time"]
related: ["motor-control", "sensor-integration", "robot-dynamics", "microcontroller-programming"]
---
# pid-control

## When to use
- Implementing a PID loop in firmware for motor speed, position, heater temperature or balance.
- A loop overshoots, oscillates, saturates or has steady-state error and needs tuning.
- Choosing sample time and checking that a loop is stable before connecting real hardware.

## When NOT to use
- Driving the motor hardware itself (H-bridge, encoder decoding) belongs in `motor-control`.
- Noisy or uncalibrated measurements should be fixed first in `sensor-integration`.

## Procedure
1. Define the plant: controlled variable, actuator, units, output limits, and the required overshoot, settling time and steady-state error.
2. Run a fixed-period loop from a hardware timer; choose sample time roughly 10-20x faster than the dominant response time and keep dt constant.
3. Implement the discrete form u = Kp e + Ki sum(e dt) + Kd d(measurement)/dt; take the derivative on the measurement to avoid kick on setpoint changes, and low-pass filter it.
4. Add anti-windup: clamp the integral or use back-calculation when the output saturates; clamp output to actuator limits.
5. Identify the plant with an open-loop step test (fit gain, dead time, time constant, i.e. a first-order-plus-dead-time model); derive starting gains with Ziegler-Nichols or a similar rule, then refine by hand, changing one gain at a time.
6. Simulate the model first when possible, then test on hardware with conservative limits and a fast cutoff.
7. Record step responses and compute overshoot, rise time, 2% settling time and steady-state error.
8. Add failsafes: sensor-fault detection, output cutoff on out-of-range error, and bumpless transfer between manual and auto.

## Output
PID source code with parameters, a tuning table (gains, sample time, limits), step-response plots or logs, and the measured performance figures.

## Verify
- Actuator sign is correct: a positive error drives the output toward reducing it.
- Performance metrics from repeated runs meet the stated targets with a known spread.
- Forcing saturation and then releasing it recovers without large windup overshoot.
